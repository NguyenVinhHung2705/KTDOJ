from django.contrib import admin, messages
from django.contrib.admin.models import LogEntry
from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.problems.models import Problem, ProblemRevision, Proposal, Topic
from apps.discussions.models import Comment
from apps.submissions.models import Submission, Run, Station
from apps.submissions.views import queue_again
from common.api import RequestError
from .models import Audit

admin.site.site_header = "KTDOJ · Quản trị"
admin.site.site_title = "KTDOJ"
admin.site.index_title = "Quản lý hệ thống"


class ReadOnly(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ("code","title","topic","difficulty","points","status","version")
    list_filter = ("status","difficulty","topic")
    search_fields = ("code","title")
    readonly_fields = ("version","updated")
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
class ProposalAdmin(admin.ModelAdmin):
    list_display = ("subject","author","state","updated")
    list_filter = ("state",)
    readonly_fields = ("author","subject","body")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("problem","author","text","hidden","created")
    readonly_fields = ("problem","author","text")
    list_filter = ("hidden",)


@admin.register(Submission)
class SubmissionAdmin(ReadOnly):
    list_display = ("id","problem","user","created","language","preview","current_id")
    list_filter = ("language","preview")
    fields = list_display[:-1]
    actions = ["rejudge"]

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
    list_display = ("id","submission_id","state","created","finished","retries")
    list_filter = ("state",)
    fields = ("submission","state","worker","created","started","finished","retries","expires")


@admin.register(Station)
class StationAdmin(admin.ModelAdmin):
    list_display = ("name","last_seen","enabled")
    readonly_fields = ("name","last_seen")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Audit)
class AuditAdmin(ReadOnly):
    list_display = ("created","actor","action","target")


@admin.register(LogEntry)
class LogAdmin(ReadOnly):
    list_display = ("action_time","user","object_repr","action_flag")


admin.site.register(Topic)
