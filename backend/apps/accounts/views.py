"""Session-scoped browser endpoints for KTDOJ."""
import logging
from uuid import uuid4

from django.conf import settings
from django.contrib import auth
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.debug import sensitive_variables

from common.api import endpoint, fail

from .avatars import encode_avatar
from .models import Avatar, Profile
from .verification import limit_registration, start_verification
from .policy import (
    clean_text,
    contact_email,
    fields,
    identity_available,
    password_field,
    registration_name,
    set_password,
    throttle,
)

logger = logging.getLogger(__name__)
LOGIN_ERROR = "Tên đăng nhập hoặc mật khẩu không đúng."
INVALID_LINK = "Liên kết không hợp lệ hoặc đã hết hạn. Hãy yêu cầu liên kết mới."
RECOVERY_NOTICE = (
    "Nếu email thuộc tài khoản có thể khôi phục, bạn sẽ nhận được liên kết đặt lại mật khẩu."
)


def get_user(user: User) -> dict:
    """Private representation. Only return this to the account's owner."""
    bio, version = User.objects.values_list("profile__bio", "avatar__version").get(pk=user.pk)
    return {
        "id": user.pk,
        "username": user.username,
        "name": user.get_full_name(),
        "email": user.email,
        "bio": bio or "",
        "avatar_url": Avatar.url_for(version),
        "staff": user.is_staff,
        "admin": user.is_superuser,
        "permissions": sorted(user.get_all_permissions()),
    }


@never_cache
@ensure_csrf_cookie
@endpoint(["GET"], public=True)
def session(request):
    if request.user.is_authenticated:
        return {"user": get_user(request.user)}
    if auth.SESSION_KEY in request.session:
        request.session.flush()
    return {"user": None}


@never_cache
@endpoint(["POST"])
def presence(request):
    # Django has already rejected expired sessions. Do not accept client timestamps
    # or let a stale page renew a different account's session.
    owner = request.data.get("user")
    if type(owner) is not int or owner != request.user.pk:
        fail("Tài khoản đã thay đổi.", 409)
    request.session.modified = True
    return {"ok": True}


def _start_session(request, user):
    auth.login(request._request, user)
    # Persist the owner while the transaction still holds the user row lock,
    # so a simultaneous deactivation can find this session before committing.
    request.session.save()
    return {"user": get_user(user)}


def _guest_only(request):
    if request.user.is_authenticated:
        fail("Bạn đã đăng nhập. Hãy đăng xuất trước khi chuyển tài khoản.", 409)


@endpoint(["POST"], public=True, before_atomic=limit_registration)
@sensitive_variables()
def register(request):
    _guest_only(request)
    data = request.data
    fields(data, "username", "email", "name", "password", "confirm")
    username = registration_name(data)
    email = contact_email(data)
    name = clean_text(data, "name", 150, required=False)
    if not identity_available("username", username):
        fail("Tên đăng nhập đã được sử dụng.", 409)
    if not identity_available("email", email):
        fail("Email đã được sử dụng.", 409)

    user = User(username=username, email=email, first_name=name, is_active=False)
    set_password(user, data)
    Profile.objects.create(user=user)
    return start_verification(user)


@endpoint(["POST"], public=True)
@sensitive_variables()
def login(request):
    _guest_only(request)
    fields(request.data, "username", "password")
    throttle("login-ip", request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR"), 60)
    username = User.normalize_username(clean_text(request.data, "username", 150))
    key = throttle("login", username.casefold(), 5)
    # Preserve the saved spelling. The default Django backend checks the
    # password (including its dummy check for an unknown username) and status.
    matches = User.objects.select_for_update().filter(username__iexact=username)
    spelling = matches.values_list("username", flat=True).first()
    user = auth.authenticate(
        request._request,
        username=spelling or username,
        password=password_field(request.data, "password"),
    )
    if user is None or not user.is_active:
        fail(LOGIN_ERROR, 401)
    cache.delete(key)
    return _start_session(request, user)


@endpoint(["POST"], public=True)
def logout(request):
    auth.logout(request._request)
    return {"user": None}


def _locked_owner(request):
    owner = User.objects.select_for_update().filter(pk=request.user.pk, is_active=True).first()
    if not owner or owner.password != request.user.password:
        fail("Phiên đã hết hạn. Vui lòng đăng nhập lại.", 403)
    return owner


@endpoint(["POST"])
def profile(request):
    data = request.data
    fields(data, "name", "bio")
    if not data:
        fail("Vui lòng nhập thông tin cần cập nhật.")
    user = _locked_owner(request)
    if "name" in data:
        name = clean_text(data, "name", 150, required=False)
        if name != user.get_full_name():
            user.first_name, user.last_name = name, ""
            user.save(update_fields=["first_name", "last_name"])
    if "bio" in data:
        bio = clean_text(data, "bio", 350, required=False)
        Profile.objects.update_or_create(user=user, defaults={"bio": bio})
    return {"user": get_user(user)}


@endpoint(["POST"])
def change_avatar(request):
    data = request.data
    fields(data, "user", "image", "remove")
    if str(data.get("user")) != str(request.user.pk):
        fail("Tài khoản đã thay đổi. Hãy tải lại trang.", 409)
    throttle("avatar", request.user.pk, 20)
    if data.get("remove") is True and "image" not in data:
        Avatar.objects.filter(user=_locked_owner(request)).delete()
        return {"avatar_url": None}
    if "remove" in data or len(request.FILES.getlist("image")) != 1:
        fail("Vui lòng chọn một ảnh đại diện.")
    image = encode_avatar(request.FILES["image"])
    user = _locked_owner(request)
    avatar, _ = Avatar.objects.defer("image").update_or_create(
        user=user, defaults={"version": uuid4(), "image": image},
    )
    return {"avatar_url": Avatar.url_for(avatar.version)}


@endpoint(["POST"])
@sensitive_variables()
def change_password(request):
    fields(request.data, "current_password", "password", "confirm")
    key = throttle("change", request.user.pk, 5)
    user = _locked_owner(request)
    if not user.check_password(password_field(request.data, "current_password")):
        fail("Mật khẩu hiện tại không đúng.")
    cache.delete(key)
    set_password(user, request.data)
    # Django's session auth hash also rejects every other session on next use.
    auth.logout(request._request)
    return {"user": None}


def _check_recovery():
    backend = settings.EMAIL_BACKEND
    if (
        not backend or not settings.DEFAULT_FROM_EMAIL or settings.PASSWORD_RESET_TIMEOUT <= 0
        or (backend.endswith("filebased.EmailBackend") and not getattr(settings, "EMAIL_FILE_PATH", ""))
        or backend.endswith(("dummy.EmailBackend", "console.EmailBackend"))
    ):
        fail("Chưa cấu hình kênh khôi phục mật khẩu.", 503)


@sensitive_variables()
def _send_recovery(user):
    uid = urlsafe_base64_encode(str(user.pk).encode())
    token = default_token_generator.make_token(user)
    link = f"{settings.PUBLIC_URL}/#/reset/{uid}/{token}"
    minutes = settings.PASSWORD_RESET_TIMEOUT // 60
    try:
        sent = send_mail(
            "Đặt lại mật khẩu KTDOJ",
            f"Để đặt lại mật khẩu, hãy mở liên kết này trong vòng {minutes} phút.\n\n"
            f"{link}\n\nLiên kết chỉ dùng được một lần. Nếu bạn không yêu cầu, hãy bỏ qua thư này.",
            settings.DEFAULT_FROM_EMAIL,
            [user.email],
        )
    except Exception:
        # Mail backend exceptions may contain the recipient or entire message.
        sent = 0
    if sent != 1:
        logger.warning("Recovery email delivery failed for account id=%s", user.pk)


@endpoint(["POST"], public=True)
def forgot_password(request):
    _check_recovery()
    fields(request.data, "email")
    throttle("forgot-ip", request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR"), 30)
    email = contact_email(request.data)
    throttle("forgot", email, 3, seconds=900)
    # Use Django's eligibility and Unicode checks. Never choose between
    # multiple accounts from an imported database with duplicate addresses.
    users = list(PasswordResetForm().get_users(email))
    if len(users) == 1:
        _send_recovery(users[0])
    return {"detail": RECOVERY_NOTICE}


@endpoint(["POST"], public=True)
@sensitive_variables()
def reset_password(request):
    _check_recovery()
    fields(request.data, "uid", "token", "password", "confirm")
    throttle("reset-ip", request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR"), 30)
    uid = clean_text(request.data, "uid", 32)
    token = clean_text(request.data, "token", 128)
    try:
        value = urlsafe_base64_decode(uid).decode("ascii")
    except (ValueError, UnicodeError):
        fail(INVALID_LINK)
    if not value.isdecimal() or len(value) > 10 or int(value) > 2147483647:
        fail(INVALID_LINK)
    throttle("reset", int(value), 8)
    # Validate only after acquiring the lock. A concurrent second attempt
    # must see the changed password hash, invalidating the previously used link.
    user = User.objects.select_for_update().filter(pk=int(value), is_active=True).first()
    if not user or not user.has_usable_password() or not default_token_generator.check_token(user, token):
        fail(INVALID_LINK)
    set_password(user, request.data)
    if request.user.pk == user.pk:
        auth.logout(request._request)
    return {"detail": "Đã đặt lại mật khẩu. Vui lòng đăng nhập lại."}
