from collections import Counter, defaultdict
from datetime import timedelta

from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404
from django.urls import path
from django.utils import timezone

from apps.contests.models import Contest
from apps.contests.services import scoreboard
from apps.problems.models import Problem
from apps.submissions.models import Submission
from common.api import endpoint
from .models import RatingBatch
from .rating import rating_name


# UC-XH-04 counts compilation failures in the denominator only.
GRADED = ("AC", "PAC", "WA", "TLE", "MLE", "OLE", "IR", "RTE")


def public_results():
    return Submission.objects.filter(
        Q(current__state="CE") | Q(current__state="D", current__verdict__in=GRADED),
        preview=False, entry=None, problem__status="public",
    ).select_related("current", "problem__topic").only(
        "user_id", "created", "current__state", "current__verdict", "current__points",
        "problem__code", "problem__title", "problem__difficulty", "problem__topic__name",
    )


def history():
    return RatingBatch.objects.order_by("-pk").values_list("results", flat=True).first() or {}


def streaks(days, today):
    previous = None
    current = longest = 0
    for day in sorted(days):
        current = current + 1 if previous and day - previous == timedelta(days=1) else 1
        longest = max(longest, current)
        previous = day
    # Today's window is still open, so yesterday can end the active streak.
    if previous and previous < today - timedelta(days=1):
        current = 0
    return current, longest


def personal(user, rows, ratings, full=False):
    best, solved = {}, set()
    days, topics, difficulties = Counter(), Counter(), Counter()
    ac = 0
    for s in rows:
        r = s.current
        if r.state == "CE" or r.points is None:
            continue
        if s.problem_id not in best or best[s.problem_id].current.points < r.points:
            best[s.problem_id] = s
        if r.verdict == "AC":
            if full:
                ac += 1
                days[timezone.localdate(s.created)] += 1
                if s.problem_id not in solved:
                    topics[s.problem.topic.name] += 1
                    difficulties[s.problem.difficulty] += 1
            solved.add(s.problem_id)

    top = sorted(best.values(), key=lambda s: (-s.current.points, s.problem_id))[:300]
    weighted = sum(s.current.points * 0.98514**i for i, s in enumerate(top))
    bonus = len(solved) * 0.05
    events = ratings.get(str(user.pk), [])
    rating = events[-1]["rating"] if events else None
    data = dict(username=user.username, name=user.get_full_name(), solved=len(solved),
                pp=round(weighted + bonus, 3), rating=rating, level=rating_name(rating))
    if full:
        today = timezone.localdate()
        current, longest = streaks(days, today)
        data.update(
            bio=getattr(getattr(user, "profile", None), "bio", ""), history=events, counts=topics + difficulties,
            topics=topics, difficulties=difficulties,
            total=len(rows), ac=ac, days={day.isoformat(): n for day, n in days.items()},
            today=today, streak=current, longest_streak=longest,
            partial=sum(s.current.points > 0 and s.problem_id not in solved for s in best.values()),
            weighted_pp=round(weighted, 3), ac_bonus=round(bonus, 3),
            breakdown=[dict(code=s.problem.code, title=s.problem.title, points=s.current.points,
                            weight=0.98514**i) for i, s in enumerate(top)],
        )
    return data


@endpoint(public=True)
def rankings(request):
    stats, ratings = defaultdict(list), history()
    for s in public_results():
        stats[s.user_id].append(s)
    rows = [personal(u,stats[u.pk],ratings) for u in User.objects.filter(is_active=True,is_staff=False).order_by("username")]
    teams = [{"id":c.id,"name":c.title,"rows":[{"name":r["name"],"rank":r["rank"],"points":r["points"]}
             for r in scoreboard(c)]} for c in Contest.objects.filter(
                published=True,team_mode=True,start__lte=timezone.now(),cancellation_reason="").order_by("-end")[:20]]
    return {"items":rows, "teams":teams, "updated":timezone.now()}


@endpoint(public=True)
def profile(request, username):
    u = get_object_or_404(User.objects.filter(is_active=True),username__iexact=username)
    data = personal(u, list(public_results().filter(user=u)), history(), True)
    totals = dict(Problem.objects.filter(status="public").values_list("difficulty").annotate(total=Count("id")))
    solved = data.pop("difficulties")
    data["practice"] = [
        {"level": level, "solved": solved[level], "total": totals.get(level, 0)}
        for level, _ in Problem._meta.get_field("difficulty").choices
    ]
    return data


urlpatterns = [path("rankings/",rankings), path("profile/<str:username>/",profile)]
