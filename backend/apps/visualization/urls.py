"""Private, synchronous trace creation for the local pilot."""
from django.urls import path
from rest_framework.response import Response

from common.api import endpoint, fail
from .interpreter import RUNTIMES, trace
from .language import LIMITS
from .lessons import CATALOG, Limit, random_input, simulate, spec_for


def field(data, name, default=None):
    # Keep leading indentation and trailing newlines in the manifest.
    value = data.get(name, default)
    if not isinstance(value, str) or len(value) > LIMITS[name] or "\x00" in value:
        fail(f"Trường {name} phải là văn bản, tối đa {LIMITS[name]} ký tự.")
    try:
        value.encode("utf-8")
    except UnicodeError:
        fail(f"Trường {name} không đúng mã hóa UTF-8.")
    return value


@endpoint(["POST"])
def create_trace(request):
    runtime = request.data.get("runtime")
    if runtime not in RUNTIMES:
        fail("Chọn Python, C hoặc C++17 để trực quan hóa.")
    code = field(request.data, "code")
    stdin = field(request.data, "input", "")
    result = trace(code, stdin, runtime)
    result["owner"] = request.user.pk
    return Response(result, headers={"Cache-Control": "private, no-store"})


@endpoint(public=True)
def catalog(request):
    return {"items": list(CATALOG.values())}


@endpoint(["POST"], public=True)
def demo(request, slug):
    if slug not in CATALOG:
        fail("Không tìm thấy thuật toán.", 404)
    if request.data.keys() - {"input", "random"}:
        fail("Chỉ nhận dữ liệu đầu vào của mô phỏng.")
    i = CATALOG[slug]["id"]
    spec = spec_for(i)
    values = request.data.get("input", spec["sample"])
    if request.data.get("random") is True:
        values = random_input(spec, values)
    try:
        result = simulate(i, values)
        from apps.administration.models import ImportItem
        codes = ImportItem.objects.filter(problem__status="public", payload__algorithm=slug).values_list(
            "problem__code", flat=True)
        result["practice"] = list(dict.fromkeys([*result["practice"], *codes]))
        return result
    except Limit:
        fail("Quá nhiều bước mô phỏng. Hãy giảm kích thước dữ liệu.")
    except ValueError as exc:
        fail(str(exc))


urlpatterns = [
    path("visualization/algorithms/", catalog),
    path("visualization/algorithms/<slug:slug>/", demo),
    path("visualization/trace/", create_trace, name="visualization-trace"),
]
