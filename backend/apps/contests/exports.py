import csv
from io import BytesIO, StringIO
from zipfile import ZIP_DEFLATED, ZipFile

from django.http import HttpResponse
from django.utils import timezone

from apps.administration.models import Audit
from common.api import endpoint, fail

from .scoring import standings, visible_submissions
from .services import contest_by_id


def export_permissions(user, contest, now):
    if not user.is_authenticated or contest.cancellation_reason or now < contest.start:
        return []
    if contest.owner_id:
        return ["csv"] if user.pk == contest.owner_id else []
    allowed = []
    if user.has_perm("contests.export_results"):
        allowed.append("csv")
    if now >= contest.end and user.has_perms(["contests.export_submissions", "submissions.read_code"]):
        allowed.append("zip")
    return allowed


def csv_text(value):
    value = str(value)
    if value.lstrip().startswith(("=", "+", "-", "@")) or any(ord(ch) < 32 for ch in value):
        return "'" + value
    return value


def result_file(contest, board, now):
    output = StringIO(newline="")
    writer = csv.writer(output)
    unit = "phút" if contest.format == "ICPC" else "giây"
    status = "Đóng băng" if contest.frozen(now) else (
        "Đã chốt" if (contest.finalized or (contest.owner_id and now >= contest.end)) and not board["pending"] else "Tạm thời"
    )
    headers = ["Hạng", "Thí sinh / Đội", "Điểm", f"Thời gian ({unit})", "Phạt (phút)", "Mốc cuối (giây)"]
    for i in range(contest.problems.count()):
        headers.extend([f"Bài {i + 1}", f"Lượt {i + 1}"])
    writer.writerow(headers + ["Trạng thái", "Phiên bản", "Thời điểm xuất"])
    for r in board["rows"]:
        fields = [r["rank"], csv_text(r["name"]), r["points"], r["time"], r["penalty"], r["last"]]
        for cell in r["cells"]:
            fields.extend([cell["points"], cell["attempts"]])
        writer.writerow(fields + [status, board["version"], now.isoformat()])
    return output.getvalue().encode("utf-8-sig")


def submission_file(contest, board, now):
    output = BytesIO()
    total = 0
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("info.txt", f"KTDOJ #{contest.pk}\n{now.isoformat()}\n{board['version']}\n")
        rows = visible_submissions(contest, now).values_list("entry_id", "pk", "problem_id", "source")
        for entry_id, pk, problem_id, source in rows.iterator(chunk_size=100):
            data = source.encode()
            total += len(data)
            if total > 64 * 1024 * 1024:
                fail("Gói bài nộp vượt giới hạn 64 MiB của bản thử nghiệm.", 413)
            archive.writestr(f"{entry_id}/{problem_id}/{pk}.txt", data)
    return output.getvalue()


@endpoint()
def export(request, contest_id, kind):
    contest = contest_by_id(contest_id, viewer=request.user)
    now = timezone.now()
    if kind not in export_permissions(request.user, contest, now):
        fail("Không có quyền xuất dữ liệu này vào lúc này.", 403)
    board = standings(contest, now)
    if request.GET.get("version", board["version"]) != board["version"]:
        fail("Bảng điểm đã cập nhật. Hãy tải lại trước khi xuất.", 409)
    if kind == "csv":
        body = result_file(contest, board, now)
        mime = "text/csv; charset=utf-8"
    else:
        if board["pending"]:
            fail("Còn bài nộp cần xử lý. Hãy thử lại sau.", 409)
        body = submission_file(contest, board, now)
        mime = "application/zip"
    Audit.objects.create(actor=request.user, action=f"contest.export.{kind}",
                         target=f"contest:{contest.pk}/{board['version']}")
    response = HttpResponse(body, content_type=mime)
    response["Content-Disposition"] = f'attachment; filename="contest-{contest.pk}-{board["version"]}.{kind}"'
    response["Cache-Control"] = "private, no-store"
    return response
