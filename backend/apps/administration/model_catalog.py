"""Read public model metadata in the importer. Never forward credentials to a configured proxy."""
import json
import os
import re
from datetime import timedelta

import httpx
from django.db import transaction
from django.utils import timezone

from .import_ai import valid_id
from .models import ImportAIConfig

BASE = "https://generativelanguage.googleapis.com/v1beta"
# ListModels often omits output modalities. Only include known text families in that case.
TEXT = re.compile(r"gemini-(?:[\d.]+-)?(?:flash|pro|hydrogen|helium|argon|neon|carbon)(?:-(?:lite|preview|latest|exp|\d+))*|gemma-[\w-]+-it")


def text_models(items):
    for item in items:
        name = item["name"].removeprefix("models/")
        if not valid_id(name) or "generateContent" not in item.get("supportedGenerationMethods", []):
            continue
        modes = item.get("outputModalities")
        if not (modes == ["TEXT"] if modes else TEXT.fullmatch(name)):
            continue
        tokens = item.get("outputTokenLimit")
        yield name, tokens if type(tokens) is int and tokens > 0 else None


class CatalogError(Exception):
    pass


def discover():
    key = os.getenv("IMPORT_AI_KEY", "").strip()
    if os.getenv("IMPORT_AI_URL", "").strip().rstrip("/") != BASE + "/openai/chat/completions" or not key:
        raise CatalogError("Đồng bộ cần cấu hình Gemini Chat Completions trực tiếp trên importer.")
    params = {"pageSize": 1000}
    result = {}
    for _ in range(5):
        with httpx.stream("GET", BASE + "/models", headers={"x-goog-api-key": key}, params=params,
                          follow_redirects=False, trust_env=False, timeout=12) as response:
            if response.status_code != 200:
                raise CatalogError(f"Google trả HTTP {response.status_code} khi lấy danh sách model.")
            raw = bytearray()
            for chunk in response.iter_bytes():
                raw.extend(chunk)
                if len(raw) > 2_000_000:
                    raise CatalogError("Danh sách model quá lớn.")
        page = json.loads(raw)
        result.update(text_models(page["models"]))
        token = page.get("nextPageToken")
        if not token:
            if not result:
                raise CatalogError("Chưa tìm thấy model sinh văn bản.")
            return result
        if not isinstance(token, str) or len(token) > 2048:
            break
        params["pageToken"] = token
    raise CatalogError("Không lấy được đầy đủ danh sách model.")


def sync_pending():
    now = timezone.now()
    lease = now + timedelta(minutes=3)
    # Atomic claim. A crashed worker leaves a retryable timestamp.
    if not ImportAIConfig.objects.filter(pk=1, sync_due__lte=now).update(sync_due=lease):
        return
    try:
        changes = {"models": discover(), "checked": timezone.now().isoformat(), "error": ""}
    except CatalogError as exc:
        changes = {"error": str(exc)}
    except (httpx.HTTPError, ValueError, TypeError, AttributeError, KeyError, RecursionError):
        changes = {"error": "Không đọc được danh sách model. Kiểm tra kết nối của importer."}
    with transaction.atomic():
        config = ImportAIConfig.objects.select_for_update().filter(pk=1, sync_due=lease).first()
        if config:
            config.catalog.update(changes)
            config.sync_due = None
            config.save(update_fields=["catalog", "sync_due"])
