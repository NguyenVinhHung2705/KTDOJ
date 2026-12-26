from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User


class Submission(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    problem = models.ForeignKey("problems.Problem", on_delete=models.PROTECT)
    entry = models.ForeignKey("contests.Entry", null=True, on_delete=models.PROTECT)
    token = models.UUIDField()
    created = models.DateTimeField(db_index=True)
    source = models.TextField()
    language = models.CharField(max_length=12)
    filename = models.CharField(max_length=160, blank=True)
    preview = models.BooleanField(default=False)
    stdin = models.TextField(blank=True)
    shared = models.BooleanField(default=False)
    manifest = models.JSONField()
    current = models.ForeignKey("Run", null=True, related_name="+", on_delete=models.PROTECT)

    class Meta:
        unique_together = ("user", "token")
        permissions = [("read_code", "Xem mã nguồn được phân quyền"), ("rejudge", "Chấm lại bài")]


class Run(models.Model):
    submission = models.ForeignKey(Submission, on_delete=models.PROTECT, related_name="runs")
    created = models.DateTimeField(auto_now_add=True)
    state = models.CharField(max_length=4, default="QU", db_index=True)
    started = models.DateTimeField(null=True)
    worker = models.UUIDField(null=True)
    expires = models.DateTimeField(null=True)
    retries = models.PositiveSmallIntegerField(default=0)
    verdict = models.CharField(max_length=10, blank=True)
    points = models.FloatField(null=True)
    seconds = models.FloatField(null=True)
    memory = models.PositiveIntegerField(null=True)
    output = models.TextField(blank=True)
    cases = models.JSONField(default=list)
    finished = models.DateTimeField(null=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["submission"], condition=models.Q(state__in=["QU","P","G"]),
                                                name="single_live_run")]


class Station(models.Model):
    name = models.CharField(max_length=50, unique=True)
    last_seen = models.DateTimeField()
    enabled = models.BooleanField(default=True)

    cpp17 = models.BooleanField(default=True, verbose_name="C++17 (GCC 12)")
    python3 = models.BooleanField(default=True, verbose_name="Python 3.12")
    per_minute = models.PositiveSmallIntegerField(
        default=20, validators=[MinValueValidator(1), MaxValueValidator(20)],
        verbose_name="Số lượt gửi mỗi người trong một phút",
    )

    def clean(self):
        if self.enabled and not (self.cpp17 or self.python3):
            raise ValidationError("Máy đang bật cần ít nhất một ngôn ngữ.")

    def __str__(self):
        return self.name
