from django.db import models, transaction
from django.contrib.auth.models import User

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify

from .casefiles import problem_tests, validate_problem_tests


class Topic(models.Model):
    name = models.CharField(max_length=70, unique=True)
    description = models.TextField(blank=True)
    prerequisite = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT)

    def clean(self):
        seen = {self.pk}
        item = self.prerequisite
        while item:
            if item.pk in seen:
                raise ValidationError("Điều kiện tiên quyết tạo thành vòng lặp.")
            seen.add(item.pk)
            item = item.prerequisite

    def __str__(self):
        return self.name


class Problem(models.Model):
    code = models.SlugField(unique=True)
    title = models.CharField(max_length=180)
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT)
    difficulty = models.CharField(max_length=20, choices=[(s,s) for s in ("Dễ","Trung bình","Khó")])
    points = models.PositiveIntegerField(default=100, validators=[MinValueValidator(1), MaxValueValidator(10000)])
    statement = models.TextField()
    input_format = models.TextField()
    output_format = models.TextField()
    source = models.CharField(max_length=240)
    hint = models.TextField(blank=True)
    solution = models.TextField(blank=True)
    tests = models.JSONField(default=list, help_text='Danh sách các test gồm input, output, weight, sample.')
    partial = models.BooleanField(default=True)
    subtasks = models.BooleanField(default=False, verbose_name="Chấm theo subtask",
        help_text="Mỗi test ẩn cần batch (tên nhóm) và weight (điểm nhóm). Tổng điểm các nhóm phải bằng điểm bài. Ví dụ không tính điểm.")
    seconds = models.FloatField(default=1, validators=[MinValueValidator(0.1), MaxValueValidator(10)])
    memory = models.PositiveSmallIntegerField(default=256, validators=[MinValueValidator(32), MaxValueValidator(1024)])
    status = models.CharField(max_length=12, choices=[("draft","Bản nháp"),("public","Công khai"),("archived","Lưu trữ")], default="draft")
    version = models.PositiveIntegerField(default=1, editable=False)
    updated = models.DateTimeField(auto_now=True)
    author = models.ForeignKey(User, null=True, blank=True, on_delete=models.PROTECT)

    def __str__(self):
        return f"{self.code} · {self.title}"

    def subtask_points(self):
        if not self.subtasks:
            return {}
        groups = {}
        for test in self.tests:
            if test.get("sample"):
                continue
            name = test.get("batch", "")
            if not name.strip() or name != name.strip():
                raise ValidationError("Mỗi test ẩn phải thuộc một subtask có tên hợp lệ.")
            groups[name] = test["weight"]
        if not self.partial or not groups or sum(groups.values()) != self.points:
            raise ValidationError("Cần bật điểm thành phần và chia đủ điểm bài cho các subtask.")
        return groups

    def clean(self):
        if self.code != slugify(self.code):
            raise ValidationError("Mã bài cần viết thường, không dấu.")
        validate_problem_tests(self.tests)
        self.subtask_points()
        if self.status == "public" and not any(t.get("sample") for t in self.tests):
            raise ValidationError("Cần ít nhất một test ví dụ.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        if self.pk:
            old = Problem.objects.select_for_update().get(pk=self.pk)
            if self.version != old.version:
                raise ValidationError("Bài đã thay đổi, vui lòng tải lại.")
            self.version += 1
            if kwargs.get("update_fields"):
                kwargs["update_fields"] = set(kwargs["update_fields"]) | {"version", "updated"}
        # Compact before JSONField validation serializes the entire set.
        self.tests = problem_tests(self.tests)
        self.full_clean()
        super().save(*args, **kwargs)
        self.refresh_from_db()
        ProblemRevision.objects.create(
            problem=self, version=self.version,
            content={f.attname: getattr(self, f.attname) for f in self._meta.fields if f.name != "updated"},
        )


class ProblemPresence(models.Model):
    """One short-lived lease per account, problem and practice/contest room."""
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    room = models.CharField(max_length=32)
    expires = models.DateTimeField(db_index=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["problem", "room", "user"], name="unique_problem_presence"),
        ]


class ProblemRevision(models.Model):
    problem = models.ForeignKey(Problem, on_delete=models.PROTECT)
    version = models.PositiveIntegerField()
    content = models.JSONField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("problem", "version")


class Collection(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    label = models.CharField(max_length=60)

    class Meta:
        unique_together = ("user", "label")


class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE)
    label = models.CharField(max_length=60, default="Đã lưu")

    class Meta:
        unique_together = ("user", "problem", "label")


class Proposal(models.Model):
    author = models.ForeignKey(User, on_delete=models.PROTECT)
    subject = models.CharField(max_length=160)
    body = models.TextField()
    state = models.CharField(max_length=20, default="pending", choices=[
        ("pending","Chờ duyệt"), ("revise","Cần bổ sung"), ("accepted","Đã duyệt"), ("rejected","Từ chối")])
    feedback = models.TextField(blank=True)
    updated = models.DateTimeField(auto_now=True)

    def clean(self):
        if self.state in ("revise", "rejected") and not self.feedback.strip():
            raise ValidationError("Hãy ghi rõ lý do để người gửi có thể chỉnh sửa.")
