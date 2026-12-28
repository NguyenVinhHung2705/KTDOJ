from django.contrib import admin, messages
from django.contrib.admin.models import LogEntry
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone
from django.utils.html import format_html

from apps.problems.models import Problem, ProblemRevision, Proposal, Topic
from apps.discussions.models import Comment
from apps.submissions.models import Submission, Run, Station
from apps.submissions.views import queue_again
from common.api import RequestError
from .models import Audit, AutoSource
from .display import ManagedAdmin

admin.site.site_header = "KTDOJ · Quản trị"
admin.site.site_title = "KTDOJ"
admin.site.index_title = "Quản lý hệ thống"


@admin.register(AutoSource)
class AutoSourceAdmin(ManagedAdmin):
    list_display = ("provider", "enabled", "codes")

    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_staff and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    has_change_permission = has_add_permission = has_delete_permission = has_view_permission


class ReadOnly(ManagedAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Problem)
class ProblemAdmin(ManagedAdmin):
    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "memory":
            from judge_bridge.cases import MAX_MEMORY
            kwargs.update(max_value=MAX_MEMORY, initial=min(256, MAX_MEMORY))
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    list_display = ("code","title","topic","difficulty","points","status","version")
    list_filter = ("status","difficulty","topic")
    search_fields = ("code","title")
    readonly_fields = ("version","updated")
    list_display_links = ("code", "title")
    ordering = ("-updated",)
    fieldsets = (
        ("Thông tin bài tập", {"fields": ("title", "code", "topic", "difficulty", "author", "source")}),
        ("Nội dung đề", {"fields": ("statement", "input_format", "output_format")}),
        ("Giới hạn và bộ test", {"fields": ("seconds", "memory", "points", "partial", "subtasks", "tests")}),
        ("Hướng dẫn giải", {"fields": ("hint", "solution")}),
        ("Xuất bản", {"fields": ("status", "version", "updated")}),
    )

    def get_prepopulated_fields(self, request, obj=None):
        return {} if obj else {"code": ("title",)}

    def has_delete_permission(self, request, obj=None):
        return False

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(author=request.user)

    def get_readonly_fields(self, request, obj=None):
        return self.readonly_fields + (("author",) if not request.user.is_superuser else ()) + (("code",) if obj else ())

    def save_model(self, request, obj, form, change):
        if not change and not obj.author_id:
            obj.author = request.user
        if not request.user.is_superuser and obj.author != request.user:
            raise PermissionDenied()
        super().save_model(request, obj, form, change)


@admin.register(ProblemRevision)
class ProblemRevisionAdmin(ReadOnly):
    list_display = ("problem", "version", "created")
    search_fields = ("problem__code",)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs if request.user.is_superuser else qs.filter(problem__author=request.user)


@admin.register(Proposal)
class ProposalAdmin(ManagedAdmin):
    search_fields = ("subject", "author__username")
    list_display = ("subject","author","state","updated")
    list_filter = ("state",)
    readonly_fields = ("author","subject","body")


@admin.register(Comment)
class CommentAdmin(ManagedAdmin):
    search_fields = ("problem__code", "author__username", "text")
    list_display = ("problem","author","text","hidden","created")
    readonly_fields = ("problem","author","text")
    list_filter = ("hidden",)


@admin.register(Submission)
class SubmissionAdmin(ReadOnly):
    search_fields = ("=id", "problem__code", "user__username")
    ordering = ("-id",)
    list_display = ("id", "problem", "user", "submitted_at", "language", "preview", "current_id")
    list_filter = ("language","preview")
    fields = ("id", "problem", "user", "created", "language", "preview")
    actions = ["rejudge"]

    @admin.display(description="Ngày nộp", ordering="created")
    def submitted_at(self, obj):
        local = timezone.localtime(obj.created)
        return format_html(
            '<time class="nowrap" datetime="{}" title="{}">{}</time>',
            local.isoformat(), local.strftime("%d/%m/%Y %H:%M:%S %Z"), local.strftime("%d/%m/%y %H:%M"),
        )

    def get_actions(self, request):
        return super().get_actions(request) if request.user.has_perm("submissions.rejudge") else {}

    @admin.action(description="Chấm lại theo phiên bản đã nộp")
    @transaction.atomic
    def rejudge(self, request, queryset):
        if not request.user.has_perm("submissions.rejudge"):
            raise PermissionDenied()
        for submission in queryset.select_for_update():
            try:
                queue_again(submission,request.user)
            except RequestError as exc:
                self.message_user(request, str(exc), messages.WARNING)


@admin.register(Run)
class RunAdmin(ReadOnly):
    search_fields = ("=id", "=submission__id", "submission__user__username")
    ordering = ("-id",)
    list_display = ("id","submission_id","machine","state","created","finished","retries")
    list_filter = ("state",)
    fields = ("submission","state","machine","worker","created","started","finished","retries","expires")


@admin.register(Station)
class StationAdmin(ManagedAdmin):
    list_display = ("name","last_seen","enabled")
    readonly_fields = ("name","last_seen","runtimes")
    fieldsets = (
        ("Trạng thái máy chấm", {"fields": ("name", "enabled", "last_seen", "per_minute")}),
        ("Ngôn ngữ cho phép", {"fields": ("cpp17", "python3", "c11", "java", "rust", "pascal", "runtimes")}),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        if db_field.name == "cpp17":
            kwargs["label"] = "C++ (tất cả các chuẩn, GCC 12)"
        return super().formfield_for_dbfield(db_field, request, **kwargs)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Audit)
class AuditAdmin(ReadOnly):
    search_fields = ("actor__username", "action", "target")
    list_display = ("created","actor","action","target")


@admin.register(LogEntry)
class LogAdmin(ReadOnly):
    search_fields = ("user__username", "object_repr")
    list_display = ("action_time","user","object_repr","action_flag")


@admin.register(Topic)
class TopicAdmin(ManagedAdmin):
    search_fields = ("name",)
    list_display = ("name", "prerequisite")
