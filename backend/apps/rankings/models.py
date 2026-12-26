"""Internal pilot configuration and append-only snapshots. No public write API."""

from django.core.exceptions import ValidationError
from django.db import models


class RatingPolicy(models.Model):
    contest = models.OneToOneField("contests.Contest", on_delete=models.CASCADE, related_name="rating_policy")
    rate_all = models.BooleanField(default=False)
    rate_disqualified = models.BooleanField(default=False)
    rating_floor = models.PositiveIntegerField(blank=True, null=True)
    rating_ceiling = models.PositiveIntegerField(blank=True, null=True)
    excluded = models.JSONField(default=list, blank=True, help_text="ID người dùng bị loại khỏi Rating.")
    disqualified = models.JSONField(default=list, blank=True, help_text="ID người dùng bị truất quyền thi.")

    def clean(self):
        for ids in (self.excluded, self.disqualified):
            if not isinstance(ids, list) or any(type(i) is not int or i <= 0 for i in ids):
                raise ValidationError("Danh sách phải chứa mã người dùng nguyên dương.")
        if (self.rating_floor is not None and self.rating_ceiling is not None
                and self.rating_floor > self.rating_ceiling):
            raise ValidationError("Khoảng Rating không hợp lệ.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class RatingBatch(models.Model):
    """An entire chain is published in one insert. Earlier batches remain auditable."""

    created = models.DateTimeField(auto_now_add=True)
    model_version = models.CharField(max_length=64)
    inputs = models.JSONField()
    results = models.JSONField()
