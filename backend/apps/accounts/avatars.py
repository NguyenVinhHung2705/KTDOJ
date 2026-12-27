from io import BytesIO

from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_safe
from PIL import Image

from common.api import fail
from .models import Avatar


def encode_avatar(upload):
    """The browser sends only the square PNG crop. Store a single metadata-free WebP."""
    if upload.size > 512 * 1024:
        fail("Ảnh sau khi cắt vượt quá 512 KB.")
    try:
        with Image.open(upload, formats=["PNG"]) as source:
            if source.size != (256, 256) or source.is_animated:
                fail("Ảnh đại diện cần là ảnh tĩnh 256 × 256 px.")
            pixels = source.convert("RGBA")
    except (Image.DecompressionBombError, OSError, SyntaxError, ValueError, OverflowError):
        fail("Không đọc được ảnh. Hãy chọn ảnh khác.")
    pixels.info.clear()
    output = BytesIO()
    pixels.save(output, format="WEBP", quality=85, method=4)
    return output.getvalue()


@require_safe
@cache_control(public=True, max_age=86400, immutable=True)
def avatar(request, version):
    photo = get_object_or_404(Avatar, version=version, user__is_active=True)
    return HttpResponse(bytes(photo.image), content_type="image/webp")
