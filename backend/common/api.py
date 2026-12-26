"""Small DRF adapters shared by the KTDOJ browser endpoints."""
from functools import wraps

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import HttpResponseBase
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response


class BrowserSession(SessionAuthentication):
    def authenticate(self, request):
        # Also protect login and registration before a session exists.
        self.enforce_csrf(request)
        user = request._request.user
        return (user, None) if user.is_authenticated and user.is_active else None


class RequestError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


def fail(message, status=400):
    raise RequestError(message, status)


def text(data, key, maximum=255, required=True):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > maximum or "\x00" in value:
        fail(f"Trường {key} không hợp lệ hoặc vượt {maximum} ký tự.")
    if required and not value.strip():
        fail(f"Vui lòng điền {key}.")
    return value.strip()


def endpoint(methods=("GET",), public=False, before_atomic=None):
    def decorate(func):
        @api_view(methods)
        @authentication_classes([BrowserSession])
        @permission_classes([AllowAny if public else IsAuthenticated])
        @wraps(func)
        def handler(request, *args, **kwargs):
            try:
                if request.method != "GET" and not isinstance(request.data, dict):
                    fail("Dữ liệu phải là một đối tượng JSON.")
                if before_atomic:
                    before_atomic(request)
                with transaction.atomic():
                    result = func(request, *args, **kwargs)
                    return result if isinstance(result, HttpResponseBase) else Response(result)
            except RequestError as error:
                return Response({"detail": str(error)}, status=error.status)
            except ValidationError as error:
                return Response({"detail": " ".join(error.messages)}, status=400)
            except IntegrityError:
                return Response({"detail": "Dữ liệu đã tồn tại hoặc vừa thay đổi."}, status=409)
        return handler
    return decorate
