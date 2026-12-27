"""Bounded PostgreSQL queue. Notifications are wakeups, never the source of truth."""
from datetime import timedelta

from django.db import connection, transaction
from django.utils import timezone

from common.api import fail
from .models import JudgeWorker, Run

LIVE = ("QU", "P", "G")
CAPACITY = 60
HEARTBEAT_TTL = timedelta(seconds=180)


def workers():
    return JudgeWorker.objects.filter(last_seen__gt=timezone.now() - HEARTBEAT_TTL)


@transaction.atomic
def enqueue(submission, *, retries=0):
    with connection.cursor() as cursor:
        if not retries:
            # Count and reserve capacity in the same transaction across all web processes.
            # A retry replaces an unfinished job and already owns its slot.
            cursor.execute("SELECT pg_advisory_xact_lock(64673013)")
            if Run.objects.filter(state__in=LIVE).count() >= CAPACITY:
                fail("Hàng đợi đang đầy. Vui lòng thử lại sau.", 503)
        run = Run.objects.create(submission=submission, retries=retries)
        cursor.execute("NOTIFY ktdoj_queue")
    return run
