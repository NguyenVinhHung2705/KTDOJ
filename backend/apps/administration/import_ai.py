"""Import model selection and a shared daily HTTP request limit."""
import os
import re
from datetime import timedelta, timezone as datetime_timezone
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

from django.db import transaction
from django.utils import timezone

from common.api import endpoint, fail, text
from .models import Audit, ImportAIConfig, ImportAIUsage

PACIFIC = ZoneInfo("America/Los_Angeles")


class ServiceBusy(ValueError):
    def __init__(self, until, *, sent=False):
        self.until, self.sent = until, sent
        super().__init__("HTTP 503. Dịch vụ AI tạm thời không sẵn sàng.")


def valid_id(name):
    return (bool(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._:+-]*(?:/[a-zA-Z0-9][a-zA-Z0-9._:+-]*)*", name))
            and len(name) <= 120 and ".." not in name and not name.startswith(("AIza", "AQ.", "sk-")))


def model_id(value):
    """Accept Gemini display names already used in local configurations."""
    value = value.strip()
    if re.fullmatch(r"gemini +[0-9]+(?:\.[0-9]+)?(?: +[a-z0-9-]+)+", value, re.ASCII | re.I):
        return "-".join(value.lower().split())
    return value


def default_model():
    value = model_id(os.getenv("IMPORT_AI_MODEL", ""))
    return value if valid_id(value) else ""


def allowed_models():
    value = os.getenv("IMPORT_AI_ALLOWED_MODELS", "").strip()
    if not value:
        return None
    return list(dict.fromkeys(s for s in re.split(r"[\s,]+", value) if valid_id(s)))


def check_model(name):
    allowed = allowed_models()
    if not valid_id(name):
        return "Cần ID model hợp lệ, không bao gồm URL hay khóa API."
    if allowed is not None and name not in allowed:
        return "Model nằm ngoài danh sách cho phép của máy chủ."
    return ""


def provider_ready():
    return os.getenv("IMPORT_AI_CONFIGURED") == "1" or bool(
        os.getenv("IMPORT_AI_URL", "").strip() and os.getenv("IMPORT_AI_KEY", "").strip())


def usage(config, today=None):
    return config.used if config.day == (today or timezone.localdate()) else 0


def remaining(config):
    return None if config.daily_limit is None else max(0, config.daily_limit - usage(config))


def automatic_notice(config):
    if remaining(config) == 1:
        return "Chỉ còn 1 lượt AI. Mở bài chờ duyệt và chọn Gửi đề cho AI để lấy lời giải và test cùng lúc. Chế độ tự động cần ít nhất 2 lượt."
    return ""


def quota_error(config, today=None):
    if config.daily_limit == 0:
        return "Quản trị viên đang tạm dừng các yêu cầu AI."
    if config.daily_limit is not None and usage(config, today) >= config.daily_limit:
        return (f"Đã hết lượt AI trong ngày của KTDOJ ({usage(config, today)}/{config.daily_limit}). "
                "Hạn mức đặt lại lúc 00:00 giờ Việt Nam. Bạn vẫn có thể nhập JSON thủ công.")
    return ""


def current():
    return ImportAIConfig.objects.filter(pk=1).first() or ImportAIConfig(pk=1)


def unavailable(config):
    if not provider_ready():
        return "Cần cấu hình URL và khóa API cho importer trên máy chủ."
    return check_model(config.model or default_model()) or quota_error(config)


def choose(*, automatic=False):
    config = current()
    if error := unavailable(config):
        fail(error)
    if automatic and (error := automatic_notice(config)):
        fail(error)
    return config.model or default_model()


def provider_day():
    return timezone.now().astimezone(PACIFIC).date()


def catalog_panel(config):
    cached = config.catalog.get("models", {})
    names = dict.fromkeys([config.model or default_model(), *config.recent, *sorted(cached, reverse=True)])
    names = [name for name in names if not check_model(name)]
    meters = ImportAIUsage.objects.in_bulk(names)
    today = provider_day()
    rows = []
    for name in names:
        meter = meters.get(name) or ImportAIUsage(model=name)
        attempts = meter.attempts if meter.day == today else 0
        external = meter.external if meter.day == today else 0
        estimate = None if meter.rpd is None else max(0, meter.rpd - attempts - external)
        rows.append(dict(id=name, listed=name in cached, tokens=cached.get(name),
                         attempts=attempts, external=external, rpd=meter.rpd, estimate=estimate,
                         result=meter.result, checked=meter.checked, retry_at=meter.retry_at))
    return dict(rows=rows, pending=config.sync_due is not None, day=today,
                checked=config.catalog.get("checked"), error=config.catalog.get("error", ""))


def panel(config):
    return dict(model=config.model, default=default_model(), allowed=allowed_models(),
                recent=config.recent, revision=config.revision, daily_limit=config.daily_limit,
                used=usage(config), remaining=remaining(config), notice=unavailable(config),
                catalog=catalog_panel(config))


def locked_config():
    return ImportAIConfig.objects.select_for_update().get_or_create(pk=1)[0]


@transaction.atomic
def reserve(model, on_reserve=None):
    """Count each HTTP attempt atomically and report whether it is today's last one."""
    config = locked_config()
    today = timezone.localdate()
    if error := check_model(model) or quota_error(config, today):
        raise ValueError(error)
    meter = locked_meter(model)
    if meter.retry_at and meter.retry_at > timezone.now():
        if meter.result == "503":
            raise ServiceBusy(meter.retry_at)
        raise ValueError("Model đang bị giới hạn. Hãy đợi đến " +
                         timezone.localtime(meter.retry_at).strftime("%H:%M:%S ngày %d/%m") + " giờ Việt Nam.")
    if on_reserve:
        on_reserve()
    meter.attempts += 1
    meter.save()
    config.used = usage(config, today) + 1
    config.day = today
    config.save(update_fields=["day", "used"])
    return config.used == config.daily_limit


def locked_meter(model):
    meter = ImportAIUsage.objects.select_for_update().get_or_create(model=model)[0]
    today = provider_day()
    if meter.day != today:
        meter.day, meter.attempts, meter.external = today, 0, 0
    return meter


def retry_time(value, now):
    if not value:
        return None
    if re.fullmatch(r"[0-9]{1,8}", value):
        return now + timedelta(seconds=int(value))
    try:
        when = parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=datetime_timezone.utc)
        return when if when > now else None
    except (ValueError, TypeError, OverflowError):
        return None


def record_result(model, result, retry="", *, backoff=0):
    now = timezone.now()
    until = retry_time(retry, now)
    if backoff:
        until = max(until or now, now + timedelta(seconds=backoff))
    ImportAIUsage.objects.filter(model=model).update(
        result=result, checked=now, retry_at=until)
    return until


@endpoint(["POST"])
def models_action(request):
    actor, data = request.user, request.data
    if not (actor.is_staff and actor.is_superuser):
        fail("Chỉ quản trị viên cấp cao được quản lý model.", 403)
    config = locked_config()
    if data == {"action": "refresh"}:
        now = timezone.now()
        if config.sync_due is None:
            if config.catalog.get("requested", 0) > now.timestamp() - 60:
                fail("Vui lòng đợi một phút giữa hai lần đồng bộ.", 429)
            config.catalog["requested"] = now.timestamp()
            config.sync_due = now
            config.save(update_fields=["sync_due", "catalog"])
    elif set(data) == {"model", "rpd", "external", "revision", "day"}:
        name = text(data, "model", 120)
        if error := check_model(name):
            fail(error)
        if name not in config.catalog.get("models", {}) and name != (config.model or default_model()) and name not in config.recent:
            fail("Model chưa có trong danh sách.")
        rpd, external = data["rpd"], data["external"]
        if any(type(n) is not int or not 0 <= n <= 1000000000 for n in [external, 0 if rpd is None else rpd]):
            fail("Số lượt phải là số nguyên từ 0 đến 1 tỷ.")
        meter = locked_meter(name)
        if type(data["revision"]) is not int or data["revision"] != config.revision or data["day"] != meter.day.isoformat():
            fail("Cấu hình hoặc ngày tính lượt đã đổi. Hãy mở lại trước khi lưu.", 409)
        meter.rpd, meter.external = rpd, external
        meter.save()
        config.revision += 1
        config.save(update_fields=["revision"])
        Audit.objects.create(actor=actor, action="Cập nhật ước tính lượt AI", target=name)
    else:
        fail("Yêu cầu quản lý model không hợp lệ.")
    return catalog_panel(config)


@endpoint(["POST"])
def configure(request):
    actor, data = request.user, request.data
    if not (actor.is_staff and actor.is_superuser):
        fail("Chỉ quản trị viên cấp cao được đổi cấu hình AI.", 403)
    if set(data) != {"model", "daily_limit", "revision"}:
        fail("Chỉ cho phép đổi model và giới hạn lượt gọi AI.")
    name = model_id(text(data, "model", 120, required=False))
    if name and (error := check_model(name)):
        fail(error)
    limit = data["daily_limit"]
    if limit is not None and (type(limit) is not int or not 0 <= limit <= 1000000):
        fail("Giới hạn lượt gọi phải là số nguyên từ 0 đến 1.000.000 hoặc để trống.")
    config = locked_config()
    if type(data["revision"]) is not int or data["revision"] != config.revision:
        fail("Cấu hình AI đã thay đổi. Hãy mở lại trước khi lưu.", 409)
    if (config.model, config.daily_limit) != (name, limit):
        config.model = name
        config.daily_limit = limit
        config.revision += 1
        if name:
            config.recent = [name] + [m for m in config.recent if m != name][:5]
        config.save()
        bound = limit if limit is not None else "không giới hạn"
        Audit.objects.create(actor=actor, action="Đổi cấu hình AI nhập đề",
                             target=f"{name or '.env'} · {bound} lượt/ngày")
    return panel(config)
