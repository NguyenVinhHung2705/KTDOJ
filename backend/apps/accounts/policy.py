"""C-09 pilot settings for the local demo. See README.md for scope and limits."""
import re
import unicodedata

from django.contrib.auth import password_validation
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import connection
from django.utils.crypto import salted_hmac
from django.views.decorators.debug import sensitive_variables

from common.api import fail, text


def fields(data, *allowed):
    if set(data) - set(allowed):
        fail("Yêu cầu chứa trường không được phép chỉnh sửa.")


def clean_text(data, key, maximum, *, required=True):
    value = text(data, key, maximum, required=required)
    if any(
        unicodedata.category(c) in ("Cc", "Cs") and not (key == "bio" and c in "\n\r\t")
        for c in value
    ):
        fail("Vui lòng bỏ ký tự điều khiển trong dữ liệu.")
    return unicodedata.normalize("NFC", value)


def registration_name(data):
    name = User.normalize_username(clean_text(data, "username", 32))
    if not re.fullmatch(r"[\w][\w.-]{2,31}", name):
        fail("Tên đăng nhập cần 3–32 ký tự chữ, số, gạch dưới, gạch ngang hoặc dấu chấm. "
             "Ký tự đầu phải là chữ, số hoặc gạch dưới.")
    return name


def contact_email(data):
    email = clean_text(data, "email", 254).lower()
    try:
        validate_email(email)
    except ValidationError:
        fail("Vui lòng nhập địa chỉ email hợp lệ.")
    return email


def identity_available(field, value, *, exclude=None):
    """Called within the API/admin transaction, before inserting or updating User."""
    if not value:
        return True
    if connection.vendor == "postgresql":
        # auth_user.email isn't unique. Serialize even when there is no row to lock.
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT pg_advisory_xact_lock(hashtextextended(upper(%s), 0))",
                [f"accounts:{field}:{value}"],
            )
    return not User.objects.exclude(pk=exclude).filter(**{f"{field}__iexact": value}).exists()


@sensitive_variables()
def password_field(data, key):
    value = data.get(key)
    if (
        not isinstance(value, str)
        or len(value) > 256
        or not value.strip()
        or "\x00" in value
        or any(unicodedata.category(c) == "Cs" for c in value)
    ):
        fail("Vui lòng nhập mật khẩu hợp lệ, tối đa 256 ký tự.")
    return value


@sensitive_variables()
def set_password(user, data):
    password = password_field(data, "password")
    if password != data.get("confirm"):
        fail("Mật khẩu xác nhận không khớp.")
    password_validation.validate_password(password, user=user)
    if user.pk and user.check_password(password):
        fail("Mật khẩu mới phải khác mật khẩu hiện tại.")
    user.set_password(password)
    user.save(update_fields=["password"] if user.pk else None)


def throttle(scope, identity, limit, seconds=300):
    """Reserve an attempt before doing expensive work. Never cache identifiers in clear."""
    digest = salted_hmac("accounts.throttle", str(identity), algorithm="sha256").hexdigest()
    key = f"accounts:{scope}:{digest}"
    if not cache.add(key, 1, timeout=seconds):
        try:
            count = cache.incr(key)
        except ValueError:  # The window expired between add() and incr().
            cache.add(key, 1, timeout=seconds)
        else:
            if count > limit:
                fail(f"Quá nhiều lần thử. Vui lòng thử lại sau {seconds // 60} phút.", 429)
    return key
