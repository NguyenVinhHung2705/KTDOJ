"""Activation of accounts created by public registration."""
from datetime import timedelta
import hashlib
import logging
import re
import secrets

from django.conf import settings
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.views.decorators.debug import sensitive_variables

from common.api import endpoint, fail
from .models import PendingRegistration, RegistrationWindow
from .policy import clean_text, contact_email, fields

logger = logging.getLogger(__name__)
LIFETIME = timedelta(minutes=5)
COOLDOWN = timedelta(seconds=60)
INVALID = "Liên kết không hợp lệ, đã dùng hoặc đã hết hạn. Hãy yêu cầu liên kết mới."
NOTICE = "Nếu tài khoản đang chờ xác thực và đủ điều kiện gửi lại, bạn sẽ nhận được email mới."


def reserve(request, scope, limit):
    # Nginx overwrites X-Real-IP on every request. Commit even if form validation fails.
    ip = request.META.get("HTTP_X_REAL_IP") or request.META.get("REMOTE_ADDR")
    key = salted_hmac(scope, str(ip), algorithm="sha256").hexdigest()
    now = timezone.now()
    with transaction.atomic():
        bucket, created = RegistrationWindow.objects.select_for_update().get_or_create(
            key=key, defaults={"started": now})
        if bucket.started <= now - timedelta(minutes=5):
            bucket.started, bucket.attempts = now, 0
        if bucket.attempts >= limit:
            fail("Quá nhiều yêu cầu. Vui lòng thử lại sau ít phút.", 429)
        bucket.attempts += 1
        bucket.save()
    if created:
        RegistrationWindow.objects.filter(started__lt=now - timedelta(days=1)).delete()


def limit_registration(request):
    reserve(request, "register", 15)


def limit_resend(request):
    reserve(request, "resend", 30)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


@sensitive_variables()
def issue(pending, now, response=None):
    token = secrets.token_urlsafe(32)
    pending.digest = digest(token)
    pending.issued = now
    pending.save()

    @sensitive_variables()
    def deliver():
        link = f"{settings.PUBLIC_URL}/#/verify/{token}"
        try:
            sent = send_mail(
                "Xác thực tài khoản KTDOJ",
                f"Bạn vừa đăng ký tài khoản {pending.user.username} trên KTDOJ.\n\n"
                f"Mở liên kết sau và bấm Xác nhận trong vòng 5 phút kể từ lúc cấp liên kết.\n\n"
                f"{link}\n\nLiên kết chỉ sử dụng được một lần. Nếu bạn không đăng ký, hãy bỏ qua email này.",
                settings.DEFAULT_FROM_EMAIL, [pending.email],
            )
        except Exception:
            sent = 0
        if sent != 1:
            logger.warning("Activation email delivery failed for account id=%s", pending.user_id)
            if response is not None:
                response["detail"] = "Gửi email thất bại. Tài khoản vẫn chờ xác thực. Hãy thử gửi lại sau 60 giây."

    transaction.on_commit(deliver)


def start_verification(user):
    response = {"pending": True, "email": user.email}
    if settings.EMAIL_BACKEND.endswith("filebased.EmailBackend"):
        response["detail"] = "Máy chủ đang ở chế độ thử nghiệm. Thư được lưu cục bộ."
    issue(PendingRegistration(user=user, email=user.email), timezone.now(), response)
    return response


@endpoint(["POST"], public=True, before_atomic=limit_resend)
def resend(request):
    fields(request.data, "email")
    email = contact_email(request.data)
    notice = {"detail": NOTICE}
    user = User.objects.select_for_update().filter(email__iexact=email, is_active=False).first()
    if not user:
        return notice
    pending = PendingRegistration.objects.select_for_update().filter(user=user, email=email).first()
    now = timezone.now()
    if not pending or now < pending.issued + COOLDOWN:
        return notice
    recent = [stamp for stamp in pending.resends if stamp > now.timestamp() - 900]
    if len(recent) < 3:
        pending.resends = [*recent, now.timestamp()]
        issue(pending, now)
    return notice


@endpoint(["POST"], public=True)
@sensitive_variables()
def verify(request):
    fields(request.data, "token")
    token = clean_text(request.data, "token", 128)
    if not re.fullmatch(r"[a-zA-Z0-9_-]{43}", token):
        fail(INVALID)
    # Lock in the same order as resend and the account admin. Recheck the
    # token after locking so a rotated or consumed link cannot activate.
    key = digest(token)
    user_id = PendingRegistration.objects.filter(digest=key).values_list("user_id", flat=True).first()
    user = User.objects.select_for_update().filter(pk=user_id, is_active=False).first()
    if not user:
        fail(INVALID)
    pending = PendingRegistration.objects.select_for_update().filter(
        user=user, email=user.email, digest=key).first()
    if not pending or timezone.now() >= pending.issued + LIFETIME:
        fail(INVALID)
    pending.delete()
    user.is_active = True
    user.save(update_fields=["is_active"])
    return {"detail": "Đã xác thực email. Bạn có thể đăng nhập."}
