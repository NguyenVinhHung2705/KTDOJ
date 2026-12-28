"""Pilot: only active superusers administer login identities and grants."""
from django import forms
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin, UserAdmin
from django.contrib.auth.forms import AdminPasswordChangeForm, AdminUserCreationForm, UserChangeForm
from django.contrib.auth.models import Group, User
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.db.models import Q
from django.utils.crypto import salted_hmac

from .models import PendingRegistration
from .policy import identity_available

ACCESS_FIELDS = {"is_active", "is_staff", "is_superuser", "groups", "user_permissions"}
ACTIVE_ADMIN = Q(is_active=True, is_staff=True, is_superuser=True)
LAST_ADMIN = "Phải giữ ít nhất một quản trị viên hoạt động có thể đăng nhập."


def _last_admin(user):
    return (
        user.is_active and user.is_staff and user.is_superuser and user.has_usable_password()
        and not any(
            other.has_usable_password()
            for other in User.objects.filter(ACTIVE_ADMIN).exclude(pk=user.pk).only("password")
        )
    )


def _revision(user):
    values = (
        user.pk, user.username, user.email, user.first_name, user.last_name,
        user.is_active, user.is_staff, user.is_superuser,
        sorted(user.groups.values_list("pk", flat=True)),
        sorted(user.user_permissions.values_list("pk", flat=True)),
    )
    return salted_hmac("accounts.admin.revision", repr(values), algorithm="sha256").hexdigest()


class AccountChangeForm(UserChangeForm):
    reason = forms.CharField(
        label="Lý do thay đổi", max_length=200, required=False,
        help_text="Bắt buộc khi khóa, mở khóa hoặc đổi quyền. Không nhập thông tin bí mật.",
    )
    revision = forms.CharField(widget=forms.HiddenInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.initial["revision"] = _revision(self.instance)

    def clean(self):
        data = super().clean()
        if data.get("revision") != self.initial.get("revision"):
            raise forms.ValidationError("Tài khoản đã thay đổi. Hãy tải lại trang để kiểm tra.")
        if PendingRegistration.objects.filter(user=self.instance).exists() and (
            data.get("is_active") or "email" in self.changed_data
        ):
            raise forms.ValidationError("Tài khoản đang chờ xác thực. Hãy hủy yêu cầu trước khi đổi email hoặc mở khóa.")
        if ACCESS_FIELDS.intersection(self.changed_data) and not data.get("reason"):
            self.add_error("reason", "Vui lòng ghi lý do thay đổi trạng thái hoặc quyền.")
        if not all(data.get(key) for key in ("is_active", "is_staff", "is_superuser")):
            if _last_admin(self.instance):
                raise forms.ValidationError(LAST_ADMIN)
        for field in ("username", "email"):
            if field in self.changed_data and not identity_available(
                field, data.get(field), exclude=self.instance.pk
            ):
                self.add_error(field, "Thông tin này đã được sử dụng.")
        return data


class AccountCreationForm(AdminUserCreationForm):
    def clean(self):
        data = super().clean()
        if data.get("is_superuser") and not data.get("is_staff"):
            self.add_error("is_superuser", "Cần chọn vai trò Admin trước khi cấp toàn quyền.")
        return data

    def clean_username(self):
        username = super().clean_username()
        if not identity_available("username", username):
            raise forms.ValidationError("Tên đăng nhập đã được sử dụng.")
        return username


class AccountPasswordForm(AdminPasswordChangeForm):
    def clean(self):
        data = super().clean()
        if not data["set_usable_password"] and _last_admin(self.user):
            raise forms.ValidationError(LAST_ADMIN)
        return data


class SuperuserOnly:
    def has_module_permission(self, request):
        return request.user.is_active and request.user.is_staff and request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_change_permission(self, request, obj=None):
        return self.has_module_permission(request)

    def has_add_permission(self, request):
        return self.has_module_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.unregister([User, Group])


@admin.register(Group)
class GrantAdmin(SuperuserOnly, GroupAdmin):
    """Group grants must not provide a second path to elevate staff."""


@admin.register(User)
class AccountAdmin(SuperuserOnly, UserAdmin):
    actions = ["cancel_activation"]
    add_fieldsets = (
        ("Thông tin tài khoản", {"fields": ("username", "usable_password", "password1", "password2")}),
        ("Quyền truy cập", {"fields": ("is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    list_select_related = ("pendingregistration",)

    @admin.display(boolean=True, description="Chờ xác thực email")
    def awaiting_email(self, user):
        return hasattr(user, "pendingregistration")

    @admin.action(description="Khóa tài khoản đang chờ và hủy liên kết xác thực")
    @transaction.atomic
    def cancel_activation(self, request, queryset):
        users = list(queryset.select_related(None).filter(is_active=False)
                     .order_by("pk").select_for_update(of=("self",)))
        pending = PendingRegistration.objects.filter(user_id__in=[user.pk for user in users])
        ids = set(pending.values_list("user_id", flat=True))
        count, _ = pending.delete()
        for user in users:
            if user.pk in ids:
                self.log_change(request, user, "Đã khóa tài khoản và hủy liên kết xác thực.")
        self.message_user(request, f"Đã hủy {count} yêu cầu xác thực.")

    form = AccountChangeForm
    add_form = AccountCreationForm
    change_password_form = AccountPasswordForm
    readonly_fields = ("last_login", "date_joined")
    list_display = ("username", "email", "awaiting_email", "is_active", "is_staff", "is_superuser", "last_login")
    fieldsets = UserAdmin.fieldsets + (("Nhật ký", {"fields": ("reason", "revision")}),)

    def get_object(self, request, object_id, from_field=None):
        user = super().get_object(request, object_id, from_field)
        if request.method != "POST" or not user:
            return user
        if not self.has_change_permission(request):
            raise PermissionDenied
        # Both POST paths are atomic. Lock administrators in the same order
        # before checking the last one, then use the freshly read target.
        rows = User.objects.select_for_update().filter(ACTIVE_ADMIN | Q(pk=user.pk)).order_by("pk")
        locked = {row.pk: row for row in rows}
        actor = locked.get(request.user.pk)
        if not actor or not (actor.is_active and actor.is_staff and actor.is_superuser):
            raise PermissionDenied
        return locked.get(user.pk)

    @transaction.atomic
    def user_change_password(self, request, id, form_url=""):
        return super().user_change_password(request, id, form_url)

    def construct_change_message(self, request, form, formsets, add=False):
        message = super().construct_change_message(request, form, formsets, add)
        if reason := form.cleaned_data.get("reason"):
            message.append({"changed": {"fields": [f"Lý do — {reason}"]}})
        return message
