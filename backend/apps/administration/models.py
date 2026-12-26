from django.db import models
from django.contrib.auth.models import User


class Audit(models.Model):
    actor = models.ForeignKey(User, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=80)
    target = models.CharField(max_length=180)
    created = models.DateTimeField(auto_now_add=True)


class ImportItem(models.Model):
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
