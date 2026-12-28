"""Batched VNOJ discovery. Only the importer makes outbound requests."""
from datetime import timedelta
import logging

from django.db import transaction
from django.db.models import Count, Q
from django.db.models.functions import Coalesce
from django.utils import timezone

from common.api import endpoint, fail
from . import sources
from .imports import ACTIVE, enqueue, workspace
from .models import Audit, AutoSource, CrawlJob, ImportItem
from .import_ai import choose

LOG = logging.getLogger("ktdoj")
DISCOVERING = ("queued", "scanning")


def require_admin(user):
    workspace(user)
    if not user.is_superuser:
        fail("Cần tài khoản quản trị cấp cao để thu thập hàng loạt.", 403)


def recent():
    jobs = list(CrawlJob.objects.order_by("-created")[:20])
    counts = {}
    for row in ImportItem.objects.annotate(run=Coalesce("auto_job_id", "batch")).filter(
            run__in=[j.pk for j in jobs]).values("run", "state").annotate(n=Count("id")):
        counts.setdefault(row["run"], {})[row["state"]] = row["n"]
    results = []
    for job in jobs:
        states = counts.get(job.pk, {})
        results.append(dict(id=job.pk, start=job.start, pages=job.pages, limit=job.limit,
            scanned=job.scanned, skipped=job.skipped, ai=job.ai, editorials=job.editorials,
            automatic=job.automatic, mode=job.mode,
            state=job.state, created=job.created, error=job.error, counts=states,
            total=sum(states.values()), active=sum(states.get(s, 0) for s in ACTIVE)))
    return results


def selected_job(user, data, ai_model):
    by_url = "urls" in data
    values = data.get("urls" if by_url else "ids")
    if not isinstance(values, list) or not 1 <= len(values) <= 50:
        fail("Chọn từ 1 đến 50 bài.")
    job = CrawlJob.objects.create(owner=user, start=1, pages=1, limit=len(values), automatic=True,
                                  mode="urls" if by_url else "selected", state="listed", ai=True, ai_model=ai_model)
    if by_url:
        rows = enqueue(user, values, True, batch=job.pk, automatic=job, ai_model=ai_model)["results"]
        count = sum(row["state"] == "queued" for row in rows)
    else:
        if any(type(pk) is not int or not 0 < pk < 2**63 for pk in values):
            fail("Mã bản nhập không hợp lệ.")
        rows, count = [], 0
        grants = {g.provider: g for g in AutoSource.objects.filter(enabled=True)}
        for item in ImportItem.objects.select_for_update().filter(pk__in=values).order_by("pk"):
            grant = grants.get(item.provider)
            if (item.problem_id or item.kind != "problem" or item.state != "review" or not item.payload
                    or item.original.get("edited") or item.original.get("unsupported")
                    or any(t.get("origin") == "manual" for t in item.tests)
                    or not grant or not grant.allows(item.external_id)):
                continue
            item.auto_job, item.ai, item.attempt = job, True, 0
            item.ai_model = ai_model
            item.automation = {"stage": "prepare", "calls": 0}
            item.ai_progress, item.ai_retry_at = {}, None
            item.state, item.error, item.verification = "auto_pending", "", {}
            item.save()
            count += 1
    if not count:
        fail("Không có bài mới hợp lệ. Kiểm tra quyền nguồn, URL trùng và trạng thái biên tập.")
    job.skipped = len(values) - count
    job.save()
    Audit.objects.create(actor=user, action="Nhập bài tự động", target=str(job.pk))
    return {"id": job.pk, "results": rows, "skipped": job.skipped}


@endpoint(["GET", "POST"])
def crawls(request):
    require_admin(request.user)
    if request.method == "GET":
        return {"jobs": recent()}
    data = request.data
    automatic = data.get("automatic", False)
    if type(automatic) is not bool:
        fail("Chế độ không hợp lệ.")
    ai_model = choose(automatic=automatic) if automatic or data.get("ai") is True else ""
    if automatic:
        if "ids" in data or "urls" in data:
            return selected_job(request.user, data, ai_model)
        if not AutoSource.objects.filter(provider="vnoj", enabled=True).exists():
            fail("Chưa cho phép nhập tự động từ VNOJ.")
    for field, maximum in (("start", 10000), ("pages", 20), ("limit", 250)):
        if type(data.get(field)) is not int or not 1 <= data[field] <= maximum:
            fail(f"{field} cần là số nguyên từ 1 đến {maximum}.")
    if type(data.get("editorials", True)) is not bool or type(data.get("ai", False)) is not bool:
        fail("Tùy chọn không hợp lệ.")
    job = CrawlJob.objects.create(owner=request.user, start=data["start"], pages=data["pages"],
        limit=data["limit"], ai=automatic or data.get("ai", False), automatic=automatic, ai_model=ai_model,
        editorials=data.get("editorials", True))
    Audit.objects.create(actor=request.user, action="Thu thập VNOJ", target=str(job.pk))
    return {"id": job.pk}


@endpoint(["POST"])
def control(request, pk):
    require_admin(request.user)
    job = CrawlJob.objects.select_for_update().filter(pk=pk).first()
    if not job:
        fail("Không tìm thấy đợt nhập.", 404)
    items = ImportItem.objects.filter(problem=None)
    items = items.filter(auto_job=job) if job.automatic else items.filter(batch=job.pk, auto_job=None)
    if request.data.get("action") == "cancel":
        job.state = "cancelled"
        job.save()
        count = items.filter(state__in=ACTIVE).update(state="cancelled", updated=timezone.now(), verification={}, ai_retry_at=None)
        label = "Dừng thu thập"
    elif request.data.get("action") == "ai" and not job.automatic:
        ai_model = choose()
        # Batch requests only fill unprocessed drafts. Edited or previously sent items require individual review.
        if job.state in DISCOVERING or items.filter(state__in=ACTIVE).exists():
            fail("Đợi đợt nhập hoàn tất trước khi gửi AI.", 409)
        count = items.filter(state="review", ai=False, verification={}).exclude(
            original__has_key="edited").exclude(original__contains={"unsupported": True}).update(
            state="ai_pending", ai=True, ai_model=ai_model, attempt=0, updated=timezone.now())
        label = "Gửi đợt nhập cho AI"
    else:
        fail("Thao tác không hợp lệ.")
    Audit.objects.create(actor=request.user, action=label, target=str(pk))
    return {"count": count}


@transaction.atomic
def claim_page():
    job = CrawlJob.objects.select_for_update(skip_locked=True).filter(
        Q(state="queued") | Q(state="scanning", updated__lt=timezone.now()-timedelta(minutes=5))
    ).order_by("created").first()
    if job:
        job.state = "scanning"
        job.save()
    return job


def scan(job):
    lease = CrawlJob.objects.filter(pk=job.pk, state="scanning", updated=job.updated)
    try:
        require_admin(job.owner)
        if job.automatic and not AutoSource.objects.filter(provider="vnoj", enabled=True).exists():
            raise ValueError("Đã thu hồi quyền nhập VNOJ.")
        page = job.start + job.scanned
        result = sources.vnoj_page(page, job.editorials)
        with transaction.atomic():
            if not lease.select_for_update().first():
                return
            remaining = job.limit - ImportItem.objects.filter(batch=job.pk).count()
            links = result["links"]
            offset = 0
            while remaining and offset < len(links):
                chunk = links[offset:offset+min(remaining, 50)]
                rows = enqueue(job.owner, chunk, job.ai, batch=job.pk, ai_model=job.ai_model,
                               automatic=job if job.automatic else None)["results"]
                added = sum(r["state"] == "queued" for r in rows)
                remaining -= added
                job.skipped += len(chunk)-added
                offset += len(chunk)
            job.scanned += 1
            job.state = "queued" if remaining and job.scanned < job.pages and result["more"] else "listed"
            job.save()
    except Exception as exc:
        LOG.warning("Crawl %s: %s", job.pk, type(exc).__name__)
        error = str(exc)[:300] if isinstance(exc, ValueError) else "Không thể lấy danh sách VNOJ."
        lease.update(state="failed", error=error, updated=timezone.now())
