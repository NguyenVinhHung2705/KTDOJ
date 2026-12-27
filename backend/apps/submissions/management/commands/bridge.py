"""PostgreSQL-backed local dispatcher. Claims expire and are retried once."""
import logging
import os
from contextlib import closing, contextmanager
import socket
import time
import uuid
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import connection, transaction
from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from apps.submissions.grading import PROFILE, digest, score
from apps.submissions.models import JudgeWorker, Run, Station, Submission
from apps.submissions.queueing import enqueue, workers
from apps.submissions.languages import LEGACY, REGISTRY
from judge_bridge.attempt import Attempt
from judge_bridge.cases import MAX_FIELD, grading_seconds
from judge_bridge.protocol import send_packet, receive_packet

LOG = logging.getLogger("ktdoj")
SOCKET = "/exchange/judge.sock"
STATION = "ktdoj-local"
MACHINE = os.getenv("KTDOJ_MACHINE", "judge")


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
        enqueue(sub, retries=run.retries + 1)
    elif not sub.current_id or (run.state in ("D", "CE") and
                                not any(case.get("verdict") == "SC" for case in run.cases)):
        sub.current = run
        sub.save(update_fields=["current"])


@transaction.atomic
def claim(runtimes=None, *, accept_jobs=True, machine=MACHINE, heartbeat=True):
    now = timezone.now()
    stale = Run.objects.select_for_update(skip_locked=True).filter(
        state__in=["P", "G"], expires__lte=now).order_by("expires").first()
    if stale:
        finish(stale.pk, stale.worker, {"state": "IE", "verdict": "IE"})
    supported = [code for code in REGISTRY if code in (LEGACY if runtimes is None else runtimes)]
    if heartbeat:
        JudgeWorker.objects.update_or_create(name=machine, defaults={"last_seen": now, "runtimes": supported})
        station, _ = Station.objects.select_for_update().get_or_create(name=STATION, defaults={"last_seen": now})
        ready = {code for worker in workers() for code in worker.runtimes}
        station.runtimes = [code for code in REGISTRY if code in ready]
        station.last_seen = now
        station.save(update_fields=["last_seen", "runtimes"])
        enabled = station.enabled
    else:
        enabled = Station.objects.filter(name=STATION, enabled=True).exists()
    if not enabled or not accept_jobs:
        return
    # Prefer users without a running job, but never demote an old request.
    active = Run.objects.filter(state__in=["P", "G"], submission__user_id=OuterRef("submission__user_id"))
    run = (Run.objects.select_for_update(skip_locked=True, of=("self",))
           .select_related("submission").filter(state="QU", submission__language__in=supported)
           .alias(deferred=Q(created__gt=now - timedelta(seconds=30)) & Exists(active))
           .order_by("deferred", "id").first())
    if run:
        run.started = now
        run.worker = uuid.uuid4()
        run.machine = machine
        try:
            budget = grading_seconds(run.submission.manifest)
        except (KeyError, TypeError, ValueError):
            # Claim malformed jobs too so the normal IE/retry policy retires them.
            budget = 125
        run.expires = now + timedelta(seconds=budget + 90)
        run.state = "P"
        run.save()
    return run


def serial_grading():
    return os.getenv("KTDOJ_SERIAL_GRADING", "1") != "0"


@contextmanager
def grading_slot(*, student=False):
    """Student judges can run together. Review jobs require exclusive access on small hosts."""
    if not serial_grading():
        yield True
        return
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_try_advisory_lock_shared(64673012)" if student else
                       "SELECT pg_try_advisory_lock(64673012)")
        acquired = cursor.fetchone()[0]
        try:
            yield acquired
        finally:
            if acquired:
                cursor.execute("SELECT pg_advisory_unlock_shared(64673012)" if student else
                               "SELECT pg_advisory_unlock(64673012)")


def execute(conn, run, *, track=True, capture=False):
    sub = run.submission
    data = sub.manifest
    if data["profile"] != PROFILE or data["checksum"] != digest(data):
        raise ValueError("Unsupported manifest")
    budget = grading_seconds(data)
    job = Attempt(run.pk, tuple(t["weight"] for t in data["tests"]))
    if capture and (track or sub.preview or len(data["tests"]) != 1):
        raise ValueError("Invalid output capture request")
    chunks, size = [], 0
    send_packet(conn, {"name": "judge", "id": run.pk, "manifest": data, "capture": capture,
                       "source": sub.source, "language": sub.language, "preview": sub.preview})
    output = ""
    deadline = time.monotonic() + budget + 60
    heartbeat = time.monotonic() + 60
    while not job.finished:
        event = receive_packet(conn, deadline)
        if capture and event["name"] == "review-output":
            size += len(event["chunk"].encode())
            if event.get("submission-id") != run.pk or size > MAX_FIELD:
                raise ValueError("Invalid review output")
            chunks.append(event["chunk"])
            continue
        job.accept(event)
        if track and time.monotonic() >= heartbeat:
            Station.objects.filter(name=STATION).update(last_seen=timezone.now())
            JudgeWorker.objects.filter(name=run.machine).update(last_seen=timezone.now())
            heartbeat = time.monotonic() + 60
        if track and event["name"] == "grading-begin":
            Run.objects.filter(pk=run.pk, worker=run.worker, state="P").update(
                state="G", completed_cases=0, total_cases=len(job.maxima),
            )
        if track and event["name"] == "test-case-status" and not sub.preview:
            # Only publish the count of validated results, never partial test data.
            Run.objects.filter(pk=run.pk, worker=run.worker, state="G").update(completed_cases=len(job.results))
        if event["name"] == "compile-error":
            output = event.get("log", "")[:4096]
        if event["name"] == "test-case-status" and sub.preview:
            output = event["cases"][0].get("output", "")[:16384]
    return {**score(job, data, sub.preview), "output": "".join(chunks) if chunks else output}


class Command(BaseCommand):
    help = "Send queued attempts to the offline judge"

    def handle(self, **options):
        listener = None
        next_report = 0
        previous = None
        while True:
            run = None
            try:
                # LISTEN before checking the queue, so no arrival is missed between claim and wait.
                connection.ensure_connection()
                if listener is not connection.connection:
                    with connection.cursor() as cursor:
                        cursor.execute("LISTEN ktdoj_queue")
                    listener = connection.connection
                    next_report = 0
                with socket.socket(socket.AF_UNIX) as conn:
                    conn.settimeout(5)
                    conn.connect(SOCKET)
                    send_packet(conn, {"name": "ping"})
                    hello = receive_packet(conn, time.monotonic() + 3)
                    if hello.get("name") != "ready" or not isinstance(hello.get("languages", LEGACY), list):
                        raise ConnectionError("Worker not ready")
                # Do not keep the worker waiting during PostgreSQL startup or lock waits.
                languages = hello.get("languages", LEGACY)
                report = time.monotonic() >= next_report or previous != languages
                with grading_slot(student=True) as available:
                    run = claim(languages, accept_jobs=available, heartbeat=report)
                    if report:
                        previous = languages
                        next_report = time.monotonic() + 15
                    if run:
                        with socket.socket(socket.AF_UNIX) as conn:
                            conn.settimeout(5)
                            conn.connect(SOCKET)
                            outcome = execute(conn, run)
                        finish(run.pk, run.worker, outcome)
                if not run:
                    # Fall back to periodic checks for stale leases and review lock release.
                    with closing(listener.notifies(timeout=2 if available else 0.5, stop_after=1)) as events:
                        next(events, None)
            except Exception as exc:
                LOG.warning("Bridge error %s", type(exc).__name__)
                if run:
                    try:
                        finish(run.pk, run.worker, {"state": "IE", "verdict": "IE"})
                    except Exception:
                        LOG.exception("Cannot finish attempt %s, lease recovery will retry it", run.pk)
                connection.close()
                time.sleep(2)
