from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class Contest(models.Model):
    # Only link-only rooms have an owner. Existing official contests stay ownerless.
    owner = models.ForeignKey(User, null=True, editable=False, related_name="private_contests", on_delete=models.PROTECT)
    invite_code = models.CharField(max_length=64, null=True, unique=True, editable=False)
    problem_order = models.JSONField(default=list, editable=False)
    title = models.CharField(max_length=180)
    rules = models.TextField()
    format = models.CharField(max_length=8, choices=[(s, s) for s in ("ICPC", "VNOJ", "IOI")])
    team_mode = models.BooleanField(default=False)
    start = models.DateTimeField()
    end = models.DateTimeField()
    freeze = models.DateTimeField(blank=True, null=True)
    registration_close = models.DateTimeField(
        blank=True, null=True, help_text="Mặc định lúc bắt đầu nếu thi đội hoặc cần duyệt, còn lại đến hết giờ."
    )
    published = models.BooleanField(default=False)
    problems = models.ManyToManyField("problems.Problem", related_name="contests")
    auto_accept = models.BooleanField(default=True)
    rated = models.BooleanField(default=False)
    allow_virtual = models.BooleanField(default=True)
    submission_limit = models.PositiveSmallIntegerField(default=0, help_text="Số lượt mỗi bài, 0 là không giới hạn.")
    penalty_minutes = models.PositiveSmallIntegerField(null=True, blank=True, help_text="ICPC 20, VNOJ 5 nếu để trống.")
    lso = models.BooleanField(default=False, help_text="VNOJ dùng mốc đạt điểm cuối thay tổng thời gian.")
    ioi_time = models.BooleanField(default=False, help_text="IOI xét thêm tổng thời gian khi bằng điểm.")
    problem_points = models.PositiveIntegerField(
        null=True, blank=True, validators=[MinValueValidator(1), MaxValueValidator(10000)],
        help_text="Điểm tối đa mỗi bài VNOJ/IOI. Để trống để dùng thang từng bài."
    )
    partial = models.BooleanField(default=True, help_text="Cho điểm phần nếu bài cho phép (VNOJ/IOI).")
    finalized = models.BooleanField(default=False, editable=False)
    finalized_at = models.DateTimeField(null=True, editable=False)
    cancellation_reason = models.TextField(blank=True)
    cancellation_request = models.TextField(blank=True, editable=False)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(owner__isnull=True) | models.Q(rated=False, team_mode=False, allow_virtual=False),
                name="private_contest_individual_unrated",
            )
        ]
        permissions = [
            ("export_results", "Xuất bảng điểm cuộc thi"),
            ("export_submissions", "Xuất gói bài nộp cuộc thi"),
        ]

    @property
    def closes(self):
        return self.registration_close or (self.start if self.team_mode or not self.auto_accept else self.end)

    @property
    def penalty(self):
        if self.format == "IOI":
            return 0
        if self.penalty_minutes is not None:
            return self.penalty_minutes
        return 20 if self.format == "ICPC" else 5

    def maximum(self, problem):
        return 1 if self.format == "ICPC" else self.problem_points or problem.points

    def ordered_problems(self):
        if not self.problem_order:
            return self.problems.order_by("pk")
        position = models.Case(*(models.When(pk=pk, then=i) for i, pk in enumerate(self.problem_order)),
                               default=len(self.problem_order), output_field=models.IntegerField())
        return self.problems.order_by(position, "pk")

    def clean(self):
        if self.start and self.end:
            if self.end <= self.start or (self.freeze and not self.start < self.freeze < self.end):
                raise ValidationError("Kiểm tra giờ bắt đầu, đóng băng và kết thúc.")
            if self.closes > (self.start if self.team_mode or not self.auto_accept else self.end):
                raise ValidationError("Hạn đăng ký vượt quá thời gian cho phép.")
        if self.rated and self.team_mode:
            raise ValidationError("Chỉ tính Rating cho thi cá nhân.")
        if (self.lso and self.format != "VNOJ") or (self.ioi_time and self.format != "IOI"):
            raise ValidationError("Tùy chọn phá hòa không đúng thể thức.")

    def __str__(self):
        return self.title

    def frozen(self, now=None):
        return bool(self.freeze and self.freeze <= (now or timezone.now()) < self.end)


class Entry(models.Model):
    contest = models.ForeignKey(Contest, on_delete=models.PROTECT, related_name="entries")
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    team = models.ForeignKey("teams.Team", blank=True, null=True, on_delete=models.PROTECT)
    participants = models.ManyToManyField(User, related_name="entries")
    name = models.CharField(max_length=150)
    accepted = models.BooleanField(default=False)
    rejected = models.BooleanField(default=False)
    decision_reason = models.CharField(max_length=500, blank=True)
    virtual = models.BooleanField(default=False)
    started = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = (("contest", "user", "virtual"), ("contest", "team", "virtual"))
        constraints = [
            models.CheckConstraint(condition=~models.Q(accepted=True, rejected=True), name="entry_one_decision"),
            models.CheckConstraint(
                condition=models.Q(virtual=False) | models.Q(started__isnull=False, team__isnull=True),
                name="personal_virtual_clock",
            ),
        ]

    @property
    def begins(self):
        return self.started if self.virtual else self.contest.start

    @property
    def deadline(self):
        return self.started + (self.contest.end - self.contest.start) if self.virtual else self.contest.end

    def __str__(self):
        return self.name


class Announcement(models.Model):
    contest = models.ForeignKey(Contest, related_name="announcements", on_delete=models.CASCADE)
    title = models.CharField(max_length=160, default="Thông báo")
    text = models.TextField()
    problem = models.ForeignKey("problems.Problem", null=True, blank=True, on_delete=models.PROTECT)
    participants_only = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    revisions = models.JSONField(default=list, editable=False)

    def clean(self):
        if self.problem_id and self.contest_id and not self.contest.problems.filter(pk=self.problem_id).exists():
            raise ValidationError("Bài được đính chính phải thuộc cuộc thi.")

    def __str__(self):
        return self.title
