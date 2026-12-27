"""Shared labels for the management dashboard and Django's permission-filtered app list."""

GROUPS = (
    ("problems", "Kho bài tập", (
        ("problems.problem", "Bài tập và test"),
        ("problems.topic", "Chủ đề"),
        ("problems.problemrevision", "Phiên bản đề"),
        ("problems.proposal", "Đề xuất bài tập"),
        ("administration.autosource", "Nguồn nhập tự động"),
    )),
    ("contests", "Thi đấu", (
        ("contests.contest", "Cuộc thi"),
        ("contests.entry", "Thí sinh"),
        ("teams.team", "Đội thi"),
        ("contests.announcement", "Thông báo"),
    )),
    ("judge", "Chấm bài", (
        ("submissions.submission", "Bài nộp"),
        ("submissions.run", "Lượt chấm"),
        ("submissions.station", "Máy chấm"),
    )),
    ("people", "Thành viên", (
        ("auth.user", "Tài khoản"),
        ("auth.group", "Nhóm quyền"),
        ("discussions.comment", "Bình luận"),
    )),
    ("learning", "Học tập và xếp hạng", (
        ("learning.curriculum", "Chương trình học"),
        ("learning.assessment", "Bài đánh giá"),
        ("learning.plan", "Lộ trình học"),
        ("rankings.ratingpolicy", "Cấu hình rating"),
        ("rankings.ratingbatch", "Lịch sử rating"),
    )),
    ("activity", "Nhật ký", (
        ("administration.audit", "Hoạt động hệ thống"),
        ("admin.logentry", "Thao tác quản trị"),
    )),
)
NAMES = {key: name for _, _, entries in GROUPS for key, name in entries}


def sections(apps):
    """Only use URLs granted by each ModelAdmin, including add-only access."""
    available = {}
    for app in apps:
        for model in app["models"]:
            if not (model["admin_url"] or model["add_url"]):
                continue
            key = app["app_label"] + "." + model["object_name"].lower()
            available[key] = dict(key=key, label=NAMES.get(key, str(model["name"])),
                                  url=model["admin_url"], add=model["add_url"])
    groups = []
    for slug, title, entries in GROUPS:
        items = [available.pop(key) for key, _ in entries if key in available]
        if items:
            groups.append(dict(key=slug, title=title, items=items))
    if available:
        groups.append(dict(key="other", title="Khác", items=list(available.values())))
    return groups
