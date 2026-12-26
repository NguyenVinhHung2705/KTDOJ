"""PostgreSQL-backed local dispatcher. Claims expire and are retried once."""
import logging
import socket
import time
import uuid
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import close_old_connections, transaction
from django.utils import timezone

from apps.submissions.grading import PROFILE, digest, score
from apps.submissions.models import Run, Station, Submission
from judge_bridge.attempt import Attempt
from judge_bridge.cases import grading_seconds
from judge_bridge.protocol import send_packet, receive_packet

LOG = logging.getLogger("ktdoj")
SOCKET = "/exchange/judge.sock"
STATION = "ktdoj-local"


@transaction.atomic
def finish(pk, owner, outcome):
    run = Run.objects.select_for_update().get(pk=pk)
    if run.worker != owner or run.state not in ("P", "G"):
        return
    now = timezone.now()
    if run.expires <= now or not Station.objects.select_for_update().filter(name=STATION, enabled=True).exists():
        outcome = {"state": "IE", "verdict": "IE"}
    for key, value in outcome.items():
        setattr(run, key, value)
    run.finished = now
    run.save()
    sub = Submission.objects.select_for_update().get(pk=run.submission_id)
    if run.state == "IE" and run.retries < 1:
        Run.objects.create(submission=sub, retries=run.retries + 1)
    elif not sub.current_id or (run.state in ("D", "CE") and
                                not any(case.get("verdict") == "SC" for case in run.cases)):
        sub.current = run
        sub.save(update_fields=["current"])


@transaction.atomic
def claim():
    now = timezone.now()
    stale = Run.objects.filter(state__in=["P", "G"], expires__lte=now).first()
    if stale:
        finish(stale.pk, stale.worker, {"state": "IE", "verdict": "IE"})
    station, _ = Station.objects.update_or_create(name=STATION, defaults={"last_seen": now})
    if not station.enabled:
        return
    run = Run.objects.select_for_update(skip_locked=True).filter(state="QU").order_by("id").first()
    if run:
        run.started = now
        run.worker = uuid.uuid4()
        try:
            budget = grading_seconds(run.submission.manifest)
        except (KeyError, TypeError, ValueError):
            # Claim malformed jobs too so the normal IE/retry policy retires them.
            budget = 125
        run.expires = now + timedelta(seconds=budget + 90)
        run.state = "P"
        run.save()
    return run


def execute(conn, run, *, track=True):
    sub = run.submission
    data = sub.manifest
    if data["profile"] != PROFILE or data["checksum"] != digest(data):
        raise ValueError("Unsupported manifest")
    budget = grading_seconds(data)
    job = Attempt(run.pk, tuple(t["weight"] for t in data["tests"]))
    send_packet(conn, {"name": "judge", "id": run.pk, "manifest": data,
                       "source": sub.source, "language": sub.language, "preview": sub.preview})
    output = ""
    deadline = time.monotonic() + budget + 60
    heartbeat = time.monotonic() + 60
    while not job.finished:
        event = receive_packet(conn, deadline)
        job.accept(event)
        if track and time.monotonic() >= heartbeat:
            Station.objects.filter(name=STATION).update(last_seen=timezone.now())
            heartbeat = time.monotonic() + 60
        if track and event["name"] == "grading-begin":
            Run.objects.filter(pk=run.pk, worker=run.worker, state="P").update(state="G")
        if event["name"] == "compile-error":
            output = event.get("log", "")[:4096]
        if event["name"] == "test-case-status" and sub.preview:
            output = event["cases"][0].get("output", "")[:16384]
    return {**score(job, data, sub.preview), "output": output}


class Command(BaseCommand):
    help = "Send queued attempts to the offline judge"

    def handle(self, **options):
        while True:
            run = None
            try:
                close_old_connections()
                with socket.socket(socket.AF_UNIX) as conn:
                    conn.settimeout(5)
                    conn.connect(SOCKET)
                    send_packet(conn, {"name": "ping"})
                    if receive_packet(conn, time.monotonic() + 3).get("name") != "ready":
                        raise ConnectionError("Worker not ready")
                # Do not keep the worker waiting during PostgreSQL startup or lock waits.
                run = claim()
                if run:
                    with socket.socket(socket.AF_UNIX) as conn:
                        conn.settimeout(5)
                        conn.connect(SOCKET)
                        outcome = execute(conn, run)
                    finish(run.pk, run.worker, outcome)
            except Exception as exc:
                LOG.warning("Bridge error %s", type(exc).__name__)
                if run:
                    finish(run.pk, run.worker, {"state": "IE", "verdict": "IE"})
                time.sleep(2)
            if not run:
                time.sleep(0.8)
