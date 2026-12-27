from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from .catalog import ALGORITHM, catalog, validate_units


class KnowledgePost(models.Model):
    author = models.ForeignKey(User, on_delete=models.PROTECT)
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    filename = models.CharField(max_length=200, blank=True)
    attachment = models.BinaryField(default=bytes, blank=True)
    created = models.DateTimeField(auto_now_add=True)


class Curriculum(models.Model):
    """A published edition freezes the assessment, lessons and criteria together."""

    version = models.SlugField(max_length=24, unique=True, verbose_name="Phiên bản bộ học")
    algorithm = models.CharField(max_length=24, choices=[(ALGORITHM, ALGORITHM)], default=ALGORITHM)
    units = models.JSONField(verbose_name="Chủ đề, bài học và tiêu chí")
    published = models.BooleanField(default=False, verbose_name="Đang công bố")
    published_at = models.DateTimeField(null=True, editable=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["published"], condition=models.Q(published=True),
                                    name="learning_one_published_curriculum")
        ]
        verbose_name = "Bộ học thử nghiệm"
        verbose_name_plural = "Các bộ học thử nghiệm"

    def __str__(self):
        return self.version

    def clean(self):
        super().clean()
        if self.pk:
            original = Curriculum.objects.filter(pk=self.pk).first()
            if original and original.published_at and (
                original.version != self.version or original.algorithm != self.algorithm
                or original.units != self.units
            ):
                raise ValidationError("Bộ đã công bố chỉ được lưu trữ. Hãy tạo phiên bản mới.")
        if self.published:
            validate_units(self.units, *catalog())

    def save(self, *args, **kwargs):
        self.full_clean()
        if self.published and not self.published_at:
            self.published_at = timezone.now()
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = {*kwargs["update_fields"], "published_at"}
        super().save(*args, **kwargs)


class Assessment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    curriculum = models.ForeignKey(Curriculum, on_delete=models.PROTECT)
    started = models.DateTimeField(auto_now_add=True)
    finished = models.DateTimeField(null=True)
    result = models.JSONField(default=dict)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "curriculum"], name="learning_one_assessment")
        ]
        verbose_name = "Phiên đánh giá"
        verbose_name_plural = "Các phiên đánh giá"


class Plan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic_ids = models.JSONField()
    assessment = models.JSONField(default=dict)
    version = models.CharField(max_length=24, default="pilot-1")
    created = models.DateTimeField(auto_now_add=True)
