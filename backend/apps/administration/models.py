import uuid

from django.db import models
from django.contrib.auth.models import User


class Audit(models.Model):
    actor = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=80)
    target = models.CharField(max_length=180)
    created = models.DateTimeField(auto_now_add=True)


class ImportAIConfig(models.Model):
    """Application-wide selection. The provider key lives only in importer."""
    model = models.CharField(max_length=120, blank=True)
    recent = models.JSONField(default=list)
    daily_limit = models.PositiveIntegerField(null=True)
    day = models.DateField(null=True)
    used = models.PositiveIntegerField(default=0)
    revision = models.PositiveIntegerField(default=0)
    catalog = models.JSONField(default=dict)
    sync_due = models.DateTimeField(null=True)


class ImportAIUsage(models.Model):
    model = models.CharField(max_length=120, primary_key=True)
    day = models.DateField(null=True)
    attempts = models.PositiveIntegerField(default=0)
    rpd = models.PositiveIntegerField(null=True)
    external = models.PositiveIntegerField(default=0)
    result = models.CharField(max_length=16, blank=True)
    checked = models.DateTimeField(null=True)
    retry_at = models.DateTimeField(null=True)


class AutoSource(models.Model):
    PROVIDERS = {
        "vnoj": "VNOJ", "cf": "Codeforces", "cses": "CSES",
        "yosupo": "Library Checker", "icpc": "ICPC Nhật Bản",
    }
    provider = models.CharField("Nguồn", max_length=24, unique=True, choices=PROVIDERS)
    codes = models.TextField("Mã bài được phép", help_text=(
        "Các mã gốc cách nhau bằng khoảng trắng, ví dụ vsteps qbmax hoặc 4A. "
        "Nhập * chỉ khi có quyền với toàn bộ nguồn."))
    enabled = models.BooleanField("Cho phép thu thập, gửi AI và công khai trên KTDOJ", default=False)

    def allows(self, code):
        return self.enabled and (self.codes.strip() == "*" or code in self.codes.split())

    def __str__(self):
        return self.get_provider_display()


class CrawlJob(models.Model):
    """One bounded scan. Its primary key is also the batch id of each new problem."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(User, on_delete=models.PROTECT)
    start = models.PositiveIntegerField()
    pages = models.PositiveSmallIntegerField()
    limit = models.PositiveSmallIntegerField()
    editorials = models.BooleanField(default=True)
    automatic = models.BooleanField(default=False)
    mode = models.CharField(max_length=12, default="scan")
    ai = models.BooleanField(default=False)
    ai_model = models.CharField(max_length=120, blank=True)
    scanned = models.PositiveSmallIntegerField(default=0)
    skipped = models.PositiveIntegerField(default=0)
    state = models.CharField(max_length=16, default="queued", db_index=True)
    error = models.TextField(blank=True)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)


class ImportItem(models.Model):
    ai_model = models.CharField(max_length=120, blank=True)
    ai_progress = models.JSONField(default=dict)
    ai_retry_at = models.DateTimeField(null=True)
    auto_job = models.ForeignKey(CrawlJob, null=True, on_delete=models.PROTECT)
    automation = models.JSONField(default=dict)
    owner = models.ForeignKey(User, on_delete=models.PROTECT)
    batch = models.UUIDField(db_index=True)
    url = models.URLField(max_length=500, unique=True)
    provider = models.CharField(max_length=24)
    external_id = models.CharField(max_length=160)
    kind = models.CharField(max_length=12)
    state = models.CharField(max_length=24, default="queued", db_index=True)
    ai = models.BooleanField(default=False)
    attempt = models.PositiveSmallIntegerField(default=0)
    updated = models.DateTimeField(auto_now=True)
    error = models.TextField(blank=True)
    payload = models.JSONField(default=dict)
    original = models.JSONField(default=dict)
    tests = models.JSONField(default=list)
    verification = models.JSONField(default=dict)
    fingerprint = models.CharField(max_length=64, blank=True, db_index=True)
    problem = models.OneToOneField("problems.Problem", null=True, on_delete=models.PROTECT)

    class Meta:
        constraints = [models.UniqueConstraint(
            fields=["provider", "external_id"], condition=models.Q(kind="problem"),
            name="unique_external_problem",
        )]
