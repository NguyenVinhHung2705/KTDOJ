"""React administration API backed by the registered permission and form policies."""
import json
from datetime import datetime
from urllib.parse import urlencode

from django import forms
from django.contrib import admin, messages
from django.contrib.admin.models import LogEntry
from django.contrib.admin.utils import flatten, label_for_field, lookup_field
from django.contrib.auth import update_session_auth_hash
from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import FieldDoesNotExist, PermissionDenied
from django.core.paginator import Paginator
from django.db import models
from django.db.models.deletion import ProtectedError, RestrictedError
from django.http import QueryDict, HttpResponseRedirect
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.html import strip_tags
from django.views.decorators.http import require_safe
from rest_framework.response import Response

from common.api import endpoint, fail, text
from .display import LABELS
from .navigation import GROUPS, NAMES


LABELS = {**LABELS, "submitted_at": "Ngày nộp", "username": "Tên đăng nhập",
          "is_staff": "Vai trò", "is_superuser": "Toàn quyền", "is_active": "Hoạt động",
          "groups": "Nhóm quyền", "user_permissions": "Quyền riêng", "permissions": "Quyền",
          "last_login": "Đăng nhập lần cuối", "date_joined": "Ngày tham gia",
          "usable_password": "Cho phép đăng nhập bằng mật khẩu", "subtasks": "Nhóm điểm (JSON)"}
ACTIONS = {"rejudge", "cancel_activation", "duplicate", "finalize"}
BASE = "#/manage/"


@require_safe
def redirect_admin(request, path=""):
    parts = path.strip("/").split("/")
    key = ".".join(parts[:2])
    target = "#/manage"
    if key in NAMES:
        target = BASE + key
        if len(parts) > 2:
            if parts[2] == "add":
                target += "/new"
            elif parts[2].isdecimal():
                target += "/" + parts[2]
        if request.GET.get("q"):
            target += "?" + urlencode({"q": request.GET["q"][:100]})
    return HttpResponseRedirect("/" + target)


def registry(request):
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied
    return {model._meta.label_lower: policy for model, policy in admin.site._registry.items()
            if model._meta.label_lower in NAMES and policy.has_module_permission(request)}


def sections(request):
    available = registry(request)
    groups = []
    for slug, title, entries in GROUPS:
        items = []
        for key, label in entries:
            policy = available.get(key)
            if policy:
                url = BASE + key if policy.has_view_or_change_permission(request) else None
                add = BASE + key + "/new" if policy.has_add_permission(request) else None
                if url or add:
                    items.append(dict(key=key, label=label, url=url, add=add))
        if items:
            groups.append(dict(key=slug, title=title, items=items))
    return groups


def get_policy(request, key):
    policy = registry(request).get(key)
    if not policy:
        raise PermissionDenied
    return policy


def printable(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return timezone.localtime(value).strftime("%d/%m/%y %H:%M")
    if isinstance(value, bool):
        return "Có" if value else "Không"
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False, indent=2)
    if isinstance(value, models.Manager):
        return ", ".join(map(str, value.all()))
    return str(value)


def display(policy, obj, name):
    if name == "is_staff":
        return "Admin" if obj.is_staff else "User"
    if name == "submitted_at":
        return printable(obj.created)
    if hasattr(obj, f"get_{name}_display"):
        return str(getattr(obj, f"get_{name}_display")())
    return printable(lookup_field(name, obj, policy)[2])


def label(policy, name):
    return LABELS.get(name) or str(label_for_field(name, policy.model, model_admin=policy))


def notices(request):
    return [dict(text=str(msg), level=msg.level_tag) for msg in messages.get_messages(request)]


def action_choices(policy, request):
    return {k: v for k, v in policy.get_actions(request).items() if k in ACTIONS}


def filters(policy, request, qs):
    result = []
    for key in policy.get_list_filter(request):
        if not isinstance(key, str) or key == "is_superuser":
            continue
        field = policy.model._meta.get_field(key)
        if key == "is_staff":
            options = [("1", "Admin"), ("0", "User")]
        elif isinstance(field, models.BooleanField):
            options = [("1", "Có"), ("0", "Không")]
        elif field.choices:
            options = [(str(k), str(v)) for k, v in field.flatchoices]
        elif field.is_relation:
            related = field.related_model.objects.filter(pk__in=qs.values(key)).order_by("pk")
            options = [(str(o.pk), str(o)) for o in related]
        else:
            options = [(str(v), str(v)) for v in qs.order_by(key).values_list(key, flat=True).distinct()]
        result.append(dict(key=key, label=label(policy, key), options=options))
    for item in result:
        value = request.GET.get(item["key"])
        if value:
            if value not in dict(item["options"]):
                fail("Bộ lọc không hợp lệ.")
            qs = qs.filter(**{item["key"]: value})
    return qs, result


@endpoint(["GET", "POST"])
def collection(request, key):
    http = request._request
    policy = get_policy(http, key)
    if not policy.has_view_or_change_permission(http):
        raise PermissionDenied
    qs = policy.get_queryset(http)
    actions = action_choices(policy, http)
    if request.method == "POST":
        name = text(request.data, "action", 48)
        if name not in actions:
            raise PermissionDenied
        ids = request.data.get("ids")
        if not isinstance(ids, list) or not 1 <= len(ids) <= 50 or not all(
                type(i) is int and 0 < i < 2**63 for i in ids):
            fail("Chọn từ 1 đến 50 bản ghi.")
        selected = qs.filter(pk__in=ids)
        if selected.count() != len(ids):
            fail("Danh sách đã thay đổi.", 409)
        actions[name][0](policy, http, selected)
        return {"messages": notices(http)}
    qs, options = filters(policy, http, qs)
    term = text(request.GET, "q", 100, required=False)
    if term and policy.get_search_fields(http):
        qs, distinct = policy.get_search_results(http, qs, term)
        if distinct:
            qs = qs.distinct()
    columns = [name for name in policy.get_list_display(http) if name != "is_superuser"]
    related = list(policy.get_list_select_related(http) or ())
    sortable = {}
    for name in columns:
        try:
            field = policy.model._meta.get_field(name)
        except FieldDoesNotExist:
            if name == "submitted_at":
                sortable[name] = "created"
            continue
        if field.many_to_one:
            related.append(field.name)
        sortable[name] = field.attname
    ordering = request.GET.get("order", "")
    if ordering.removeprefix("-") in sortable:
        field = sortable[ordering.removeprefix("-")]
        qs = qs.order_by(("-" if ordering.startswith("-") else "") + field, "-pk")
    else:
        qs = qs.order_by(*(qs.query.order_by or qs.model._meta.ordering), "-pk")
    if related:
        qs = qs.select_related(*set(related))
    page = Paginator(qs, 50).get_page(request.GET.get("page", "1")[:9])
    return {
        "search": bool(policy.get_search_fields(http)), "filters": options,
        "columns": [dict(key=n, label=label(policy, n), sortable=n in sortable) for n in columns],
        "rows": [dict(id=obj.pk, cells=[display(policy, obj, n)[:300] for n in columns]) for obj in page],
        "page": page.number, "pages": page.paginator.num_pages, "count": page.paginator.count,
        "actions": [{"key": k, "label": str(a[2])} for k, a in actions.items()],
    }


def revision(obj, form):
    # Keep the form snapshot opaque. In particular, never return a password hash.
    state = []
    for k, value in sorted(form.initial.items()):
        if k == "password":
            continue
        if isinstance(value, list) and all(isinstance(v, models.Model) for v in value):
            value = sorted(v.pk for v in value)
        state.append((k, repr(value)))
    state.append(("version", getattr(obj, "version", None)))
    return salted_hmac("management.form", repr((obj.pk, state)), algorithm="sha256").hexdigest()


def field_schema(form, name):
    bound = form[name]
    field = bound.field
    value = bound.value()
    kind = "text"
    options = []
    if name == "usable_password":
        kind, value = "select", "true"
        options = [("true", "Có"), ("false", "Không")]
    elif bound.is_hidden:
        kind = "hidden"
    elif isinstance(field.widget, forms.PasswordInput):
        kind, value = "password", ""
    elif isinstance(field, forms.BooleanField):
        kind, value = "checkbox", bool(value)
    elif isinstance(field, (forms.SplitDateTimeField, forms.DateTimeField)):
        kind = "datetime-local"
        if isinstance(value, datetime):
            if timezone.is_aware(value):
                value = timezone.localtime(value)
            value = value.strftime("%Y-%m-%dT%H:%M:%S")
    elif isinstance(field, (forms.ModelChoiceField, forms.ChoiceField)):
        multi = isinstance(field, (forms.ModelMultipleChoiceField, forms.MultipleChoiceField))
        kind = "multiple" if multi else "select"
        options = [(str(k), str(v)) for k, v in field.choices]
        if multi:
            value = [str(v) for v in value or []]
        elif value is None and field.required and options:
            value = options[0][0]
    elif isinstance(field, forms.JSONField):
        kind = "json"
    elif isinstance(field.widget, forms.Textarea):
        kind = "textarea"
    elif isinstance(field, (forms.IntegerField, forms.FloatField, forms.DecimalField)):
        kind = "number"
    elif isinstance(field, forms.EmailField):
        kind = "email"
    if kind not in ("multiple", "checkbox"):
        value = "" if value is None else str(value)
    return dict(name=name, kind=kind, label=LABELS.get(name) or str(bound.label), value=value,
                required=field.required, help=strip_tags(str(field.help_text or "")), options=options)


def schema(http, policy, obj, form, editable):
    groups = []
    for title, spec in policy.get_fieldsets(http, obj):
        fields = []
        for name in flatten(spec["fields"]):
            if name in ("password", "invite_code", "token"):
                continue
            if editable and name in form.fields:
                fields.append(field_schema(form, name))
            elif obj and hasattr(obj, name):
                fields.append(dict(name=name, kind="readonly", label=label(policy, name),
                                   value=display(policy, obj, name)))
        if fields:
            groups.append({"title": str(title or "Thông tin"), "fields": fields})
    history = []
    if obj:
        content = ContentType.objects.get_for_model(obj, for_concrete_model=False)
        entries = LogEntry.objects.filter(content_type=content, object_id=str(obj.pk)).select_related("user")
        history = [dict(who=e.user.username, date=printable(e.action_time), action=e.get_change_message())
                   for e in entries.order_by("-action_time")[:50]]
    return dict(groups=groups, editable=editable, history=history,
                version=revision(obj, form) if obj and editable else "",
                deletable=bool(obj and policy.has_delete_permission(http, obj)))


def form_data(form, data):
    values = QueryDict(mutable=True)
    for name, field in form.fields.items():
        if name == "password" or field.disabled:
            continue
        value = data.get(name)
        if value is None:
            continue
        if isinstance(field, forms.SplitDateTimeField):
            day, _, hour = str(value).partition("T")
            values[name + "_0"], values[name + "_1"] = day, hour
        elif isinstance(field, forms.BooleanField):
            values[name] = "true" if value in (True, "true", "on") else "false"
        elif isinstance(value, list):
            values.setlist(name, [str(v) for v in value])
        else:
            values[name] = str(value)
    return values


def invalid(form):
    return Response({"detail": "Kiểm tra lại các trường được đánh dấu.",
                     "errors": {k: list(v) for k, v in form.errors.items()}}, status=400)


def delete_record(http, policy, obj):
    if not obj or not policy.has_delete_permission(http, obj):
        raise PermissionDenied
    # Avoid the admin HTML deletion collector and any implicit cascade to other resources.
    from django.db.models.deletion import Collector
    try:
        collector = Collector(using=obj._state.db)
        collector.collect([obj])
        if any(model != type(obj) and rows for model, rows in collector.data.items()) or any(
                qs.exists() for qs in collector.fast_deletes):
            fail("Có bản ghi liên quan. Hãy xử lý các liên kết trước khi xóa.", 409)
        policy.log_deletions(http, [obj])
        policy.delete_model(http, obj)
    except (ProtectedError, RestrictedError):
        fail("Bản ghi đang được sử dụng.", 409)
    return {"deleted": True}


@endpoint(["GET", "POST"])
def detail(request, key, pk=None):
    http = request._request
    policy = get_policy(http, key)
    creating = pk is None
    obj = None
    if creating:
        if not policy.has_add_permission(http):
            raise PermissionDenied
    else:
        if pk >= 2**63 or not policy.has_view_or_change_permission(http):
            raise PermissionDenied
        if request.method == "POST" and key not in ("auth.user", "contests.entry"):
            obj = policy.get_queryset(http).select_for_update(of=("self",)).filter(pk=pk).first()
        else:
            obj = policy.get_object(http, str(pk))
        if not obj or not policy.has_view_or_change_permission(http, obj):
            fail("Không tìm thấy bản ghi.", 404)
    editable = creating or policy.has_change_permission(http, obj)
    factory = policy.get_form(http, obj, change=not creating)
    form = factory(instance=obj)
    if request.method == "GET":
        return schema(http, policy, obj, form, editable)
    operation = request.data.get("operation", "save")
    if not editable and operation != "delete":
        raise PermissionDenied
    if obj and request.data.get("version") != revision(obj, form):
        fail("Dữ liệu đã thay đổi. Hãy tải lại trang trước khi lưu.", 409)
    if operation == "delete":
        return delete_record(http, policy, obj)
    data = request.data.get("values")
    if not isinstance(data, dict):
        fail("Thiếu dữ liệu biểu mẫu.")
    if any(not isinstance(v, (str, int, bool, list, type(None))) or
           (isinstance(v, list) and not all(isinstance(i, (str, int)) for i in v)) for v in data.values()):
        fail("Giá trị trường không hợp lệ.")
    if operation == "password":
        if not obj or key != "auth.user":
            raise PermissionDenied
        if not all(isinstance(data.get(k, ""), str) for k in ("password1", "password2")):
            fail("Mật khẩu không hợp lệ.")
        password = policy.change_password_form(obj, data={
            "password1": data.get("password1", ""), "password2": data.get("password2", ""),
            "usable_password": "false" if data.get("disable") is True else "true",
        })
        if not password.is_valid():
            return invalid(password)
        password.save()
        policy.log_change(http, obj, "Thay đổi mật khẩu.")
        if http.user.pk == obj.pk:
            update_session_auth_hash(http, obj)
        return {"id": obj.pk, "messages": []}
    if operation != "save":
        fail("Thao tác không hợp lệ.")
    bound = factory(data=form_data(form, data), instance=obj)
    if not bound.is_valid():
        return invalid(bound)
    saved = policy.save_form(http, bound, change=not creating)
    policy.save_model(http, saved, bound, change=not creating)
    policy.save_related(http, bound, [], change=not creating)
    message = policy.construct_change_message(http, bound, [], add=creating)
    (policy.log_addition if creating else policy.log_change)(http, saved, message)
    return {"id": saved.pk, "messages": notices(http)}
