from django.contrib.auth.models import User
from django.core import signing
from django.urls import path
from django.utils import timezone

from common.api import endpoint, fail
from .models import Assessment, Plan
from .plans import SALT, plan_info, proposal, review_key, save_plan, suggestions, verify_preview
from .progress import Progress


@endpoint(["GET","POST"])
def learning(request):
    user = request.user
    write = request.method == "POST"
    if write:
        user = User.objects.select_for_update().get(pk=user.pk)
    progress = Progress(user, lock=write)
    if progress.issue:
        if write:
            fail(progress.issue, 409)
        return {"issue": progress.issue}
    history = Plan.objects.filter(user=user).order_by("-pk")
    current = history.first()
    data = request.data if write else {}
    action = data.get("action")
    if action == "start":
        if not progress.test_available:
            fail("Chưa đủ bài đánh giá.",409)
        Assessment.objects.get_or_create(user=user, curriculum=progress.edition)
    elif action == "finish":
        if not progress.assessment()["ready"] or progress.session.finished:
            fail("Cần có kết quả cho từng bài đánh giá.",409)
        progress.session.result = {"evidence":progress.test_evidence()}
        progress.session.finished = timezone.now()
        progress.session.save()
    elif action in ("preview","apply"):
        goal = data.get("goal")
        preview, snapshot = proposal(progress, goal, current)
        key = review_key(user, progress, goal, current)
        if action == "preview":
            return {**preview, "token":signing.dumps(key, salt=SALT)}
        verify_preview(data.get("token"), key)
        if not preview["changed"]:
            fail("Kế hoạch hiện tại vẫn phù hợp.")
        current = save_plan(user, progress, preview, snapshot)
    elif write:
        fail("Thao tác không hợp lệ.")
    if write:
        progress = Progress(user)
    units = []
    for tid, unit in progress.units.items():
        unlocked = progress.can_open(tid)
        units.append({**progress.stats[tid], "lesson":unit["lesson"] if unlocked else None,
                      "problems":progress.exercises(tid) if unlocked else []})
    plan = current.topic_ids if current and current.version == progress.edition.version else list(progress.units)
    return {"units":units, "assessment":progress.assessment(), "history":[plan_info(p) for p in history[:25]],
        "suggestions":suggestions(progress,[i for i in plan if i in progress.units]),
        "plan":plan,"version":progress.edition.version,"algorithm":progress.edition.algorithm}


from .knowledge import urlpatterns as knowledge_urls

urlpatterns = [path("learning/",learning), *knowledge_urls]
