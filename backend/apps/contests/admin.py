from datetime import timedelta

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.administration.models import Audit
from apps.administration.display import ManagedAdmin
from apps.problems.models import Problem

from .models import Announcement, Contest, Entry
from .scoring import validate_problems
from .services import finalize_contest


class PreserveHistoryAdmin(ManagedAdmin):
    def has_delete_permission(self, request, obj=None):
        return False


class ContestForm(forms.ModelForm):
    class Meta:
        model = Contest
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["problems"].queryset = Problem.objects.filter(status="public")
        self.fields["problems"].required = False

    def clean(self):
        data = super().clean()
        if self.instance.pk:
            previous = Contest.objects.select_for_update().get(pk=self.instance.pk)
            locked = previous.published and (previous.start <= timezone.now() or previous.entries.exists())
            if locked and set(self.changed_data) - {"cancellation_reason"}:
                raise ValidationError("Đã có đăng ký hoặc đã bắt đầu. Hãy giữ nguyên điều lệ và bộ đề.")
            if previous.cancellation_reason and self.changed_data:
                raise ValidationError("Kỳ thi đã hủy. Hãy tạo bản sao nếu muốn tổ chức lại.")
        if data.get("published") and not data.get("cancellation_reason"):
            validate_problems(list(data.get("problems") or ()))
            if not self.instance.published and data.get("start") and data["start"] <= timezone.now():
                raise ValidationError("Cần công bố trước giờ bắt đầu.")
        return data


@admin.register(Contest)
class ContestAdmin(PreserveHistoryAdmin):
    form = ContestForm

    def get_queryset(self, request):
        return super().get_queryset(request).filter(owner__isnull=True)

    list_display = ("title", "format", "start", "end", "team_mode", "published", "rated", "finalized")
    list_filter = ("format", "published", "team_mode", "rated", "finalized")
    search_fields = ("title",)
    filter_horizontal = ("problems",)
    readonly_fields = ("finalized", "finalized_at", "cancellation_request")
    actions = ("finalize", "duplicate")
    fieldsets = (
        ("Thông tin cuộc thi", {"fields": ("title", "format", "rules", "team_mode")}),
        ("Lịch thi và đăng ký", {"fields": ("start", "end", "registration_close", "freeze", "auto_accept", "allow_virtual")}),
        ("Danh sách bài thi", {"fields": ("problems",)}),
        ("Luật tính điểm", {"fields": ("submission_limit", "penalty_minutes", "problem_points", "partial", "lso", "ioi_time", "rated")}),
        ("Công bố và chốt kết quả", {"fields": ("published", "finalized", "finalized_at")}),
        ("Hủy cuộc thi", {"classes": ("collapse",), "fields": ("cancellation_reason", "cancellation_request")}),
    )

    def save_model(self, request, obj, form, change):
        action = "contest.update" if change else "contest.create"
        if obj.cancellation_reason:
            if obj.finalized and obj.rated:
                obj.cancellation_request = obj.cancellation_reason
                obj.cancellation_reason = ""
                action = "contest.cancel_requested"
                self.message_user(request, "Đã lưu yêu cầu hủy kỳ có Rating để xem xét.", messages.WARNING)
            else:
                action = "contest.cancel"
                obj.finalized, obj.finalized_at = False, None
        super().save_model(request, obj, form, change)
        Audit.objects.create(actor=request.user, action=action, target=f"contest:{obj.pk}")

    @admin.action(description="Chốt kết quả các kỳ đã kết thúc", permissions=["change"])
    def finalize(self, request, queryset):
        for contest in queryset:
            try:
                changed = finalize_contest(contest.pk, request.user)
            except ValidationError as exc:
                self.message_user(request, f"{contest.title} · {' '.join(exc.messages)}", messages.ERROR)
            else:
                self.message_user(request, f"{contest.title} · {'Đã chốt' if changed else 'Đã chốt trước đó'}")

    @admin.action(description="Sao chép bộ đề và điều lệ vào bản nháp", permissions=["add"])
    @transaction.atomic
    def duplicate(self, request, queryset):
        for source in queryset:
            problems = list(source.problems.all())
            source.pk = None
            source.title = f"Bản sao · {source.title}"[:180]
            offset = timezone.now() + timedelta(days=7) - source.start
            for field in ("start", "end", "freeze", "registration_close"):
                if getattr(source, field):
                    setattr(source, field, getattr(source, field) + offset)
            source.published = source.finalized = False
            source.finalized_at = None
            source.cancellation_reason = source.cancellation_request = ""
            source.save(force_insert=True)
            source.problems.set(problems)
            self.log_addition(request, source, "Sao chép kỳ thi vào bản nháp.")


class DecisionForm(forms.ModelForm):
    decision = forms.ChoiceField(label="Xử lý", choices=[("accept", "Chấp nhận"), ("reject", "Từ chối / Loại")])
    previous = forms.CharField(widget=forms.HiddenInput)

    class Meta:
        model = Entry
        fields = ("decision", "decision_reason", "previous")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.initial["previous"] = self.status(self.instance)
        self.initial["decision"] = "reject" if self.instance.rejected else "accept"

    @staticmethod
    def status(entry):
        return f"{entry.accepted}-{entry.rejected}"

    def clean(self):
        data = super().clean()
        contest = Contest.objects.select_for_update().get(pk=self.instance.contest_id)
        current = Entry.objects.select_for_update().get(pk=self.instance.pk)
        if self.status(current) != data.get("previous"):
            raise ValidationError("Đăng ký vừa thay đổi. Hãy tải lại trang.")
        if current.virtual or contest.finalized or contest.cancellation_reason or current.rejected:
            raise ValidationError("Không thể sửa đăng ký này.")
        if not data.get("decision_reason"):
            raise ValidationError("Vui lòng ghi lý do xử lý.")
        approve = data.get("decision") == "accept"
        if approve and (current.accepted or timezone.now() >= contest.start):
            raise ValidationError("Chỉ duyệt đăng ký đang chờ trước giờ thi.")
        if approve and current.participants.filter(is_active=False).exists():
            raise ValidationError("Có thành viên không hoạt động.")
        self.instance.accepted = approve
        self.instance.rejected = not approve
        return data


class OfficialContestRelatedAdmin(PreserveHistoryAdmin):
    def get_queryset(self, request):
        return super().get_queryset(request).filter(contest__owner__isnull=True)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "contest":
            kwargs["queryset"] = Contest.objects.filter(owner__isnull=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(Entry)
class EntryAdmin(OfficialContestRelatedAdmin):
    form = DecisionForm
    list_display = ("name", "contest", "accepted", "rejected", "virtual", "started")
    list_filter = ("accepted", "rejected", "virtual", ("contest", admin.RelatedOnlyFieldListFilter))
    search_fields = ("name", "user__username")
    readonly_fields = ("contest", "user", "team", "participants", "name", "accepted", "rejected", "virtual", "started")

    def has_add_permission(self, request):
        return False

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        Audit.objects.create(actor=request.user, action="contest.approve" if obj.accepted else "contest.reject",
                             target=f"entry:{obj.pk}/{obj.decision_reason}"[:180])


@admin.register(Announcement)
class AnnouncementAdmin(OfficialContestRelatedAdmin):
    list_display = ("title", "contest", "participants_only", "updated")
    list_filter = ("participants_only", ("contest", admin.RelatedOnlyFieldListFilter))
    readonly_fields = ("created", "updated", "revisions")
    search_fields = ("title", "text")

    def get_readonly_fields(self, request, obj=None):
        return self.readonly_fields + (("contest",) if obj else ())

    def save_model(self, request, obj, form, change):
        if change:
            old = Announcement.objects.select_for_update().get(pk=obj.pk)
            obj.revisions = [*old.revisions, {
                "title": old.title, "text": old.text, "participants_only": old.participants_only,
                "problem": old.problem_id, "updated": old.updated.isoformat(), "revised_by": request.user.pk,
            }]
        super().save_model(request, obj, form, change)
        Audit.objects.create(actor=request.user, action="contest.announcement", target=f"announcement:{obj.pk}")
