from collections import Counter, defaultdict
from datetime import timedelta
from unicodedata import combining, normalize

from django.contrib.auth.models import User
from django.db.models import Count, F, Max, Q
from django.shortcuts import get_object_or_404
from django.urls import path
from django.utils import timezone

from apps.accounts.models import Avatar
from apps.contests.models import Contest
from apps.contests.services import scoreboard
from apps.discussions.models import Comment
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
        "user_id", "created", "language", "shared", "current__state", "current__verdict", "current__points",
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


def practice_points(scores, solved):
    weighted = sum(score * 0.98514**i for i, score in enumerate(scores))
    return weighted, solved * 0.05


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
    weighted, bonus = practice_points((s.current.points for s in top), len(solved))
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


def practice_activity(rows):
    """Newest first, with a single entry per problem in each list."""
    days = Counter()
    languages = defaultdict(set)
    latest, accepted, shared = {}, {}, {}
    for s in rows:
        days[timezone.localdate(s.created).isoformat()] += 1
        latest.setdefault(s.problem_id, s)
        if s.current.verdict == "AC" and s.current.points is not None:
            accepted.setdefault(s.problem_id, s)
            languages[s.language].add(s.problem_id)
            if s.shared:
                shared.setdefault(s.problem_id, s)

    def recent(items):
        return [dict(id=s.pk, code=s.problem.code, title=s.problem.title, created=s.created,
                     language=s.language, verdict=s.current.verdict) for s in list(items)[:20]]

    unfinished = [s for pid, s in latest.items() if pid not in accepted]
    return dict(activity=days, languages={k: len(v) for k, v in languages.items()},
                attempting=len(unfinished), recent_ac=recent(accepted.values()),
                recent_attempts=recent(unfinished), recent_shared=recent(shared.values()))


def profile_standing(user, data, ratings):
    """Use the same participants and competition ranks as the rankings page."""
    members = set(User.objects.filter(is_active=True, is_staff=False).values_list("pk", flat=True))
    by_level = public_results().filter(
        current__state="D", current__verdict="AC", current__points__isnull=False,
        user__is_active=True, user__is_staff=False,
    ).values_list("user_id", "problem__difficulty").annotate(n=Count("problem_id", distinct=True))
    solved, tied_or_ahead = Counter(), Counter()
    difficulties = data["difficulties"]
    for uid, level, n in by_level.iterator():
        if uid not in members:
            continue
        solved[uid] += n
        if uid != user.pk and n >= difficulties[level]:
            tied_or_ahead[level] += 1
    counts = Counter(solved.values())
    if len(members) > len(solved):
        counts[0] = len(members) - len(solved)
    rated = Counter(events[-1]["rating"] for uid, events in ratings.items() if events and int(uid) in members)

    def rank(distribution, value):
        if user.pk not in members or value is None:
            return None
        return 1 + sum(n for score, n in distribution.items() if score > value)

    totals = dict(Problem.objects.filter(status="public").values_list("difficulty").annotate(total=Count("id")))
    # Staff profiles can compare with learners without entering the leaderboard.
    peers = len(members) - int(user.pk in members)

    def beats(level):
        if not peers or not totals.get(level):
            return None
        # People without an AC have no aggregate row. Only a positive count beats them.
        if not difficulties[level]:
            return 0
        return round(100 * (peers - tied_or_ahead[level]) / peers, 2)

    practice = [
        {"level": level, "solved": difficulties[level], "total": totals.get(level, 0), "beats": beats(level)}
        for level, _ in Problem._meta.get_field("difficulty").choices
    ]
    return dict(solved_rank=rank(counts, data["solved"]), rating_rank=rank(rated, data["rating"]),
                distribution=rated if data["rating"] is not None else counts, practice=practice)


def individual_rows():
    # One record per user/problem, even when a problem was submitted many times.
    results = public_results().filter(
        current__state="D", current__points__isnull=False, user__is_active=True, user__is_staff=False,
    ).values("user_id", "problem_id").annotate(
        best=Max("current__points"), accepted=Count("pk", filter=Q(current__verdict="AC")),
    ).order_by("user_id", "-best", "problem_id")
    scores, solved = defaultdict(list), Counter()
    for row in results.iterator():
        uid = row["user_id"]
        if len(scores[uid]) < 300:
            scores[uid].append(row["best"])
        if row["accepted"]:
            solved[uid] += 1
    ratings = history()
    members = User.objects.filter(is_active=True, is_staff=False).only("username", "first_name", "last_name")
    for user in members.order_by("username").iterator():
        count = solved[user.pk]
        weighted, bonus = practice_points(scores[user.pk], count)
        events = ratings.get(str(user.pk))
        rating = events[-1]["rating"] if events else None
        yield dict(username=user.username, name=user.get_full_name(), solved=count, pp=round(weighted + bonus, 3),
                   rating=rating, level=rating_name(rating))


def search_key(value):
    return "".join(c for c in normalize("NFD", value.casefold().replace("đ", "d")) if not combining(c))


@endpoint(public=True)
def users(request):
    params = request.query_params
    metric = params.get("sort", "rating")
    if metric not in ("rating", "pp", "solved"):
        metric = "rating"
    query = search_key(params.get("q", "")[:150].strip())
    page_size = 50
    try:
        page = max(1, int(params.get("page", 1)))
    except ValueError:
        page = 1

    def score(row):
        value = row[metric]
        # Unrated users follow the rated field, ordered by practice points.
        return (value is not None, value if value is not None else row["pp"])

    rows = sorted(individual_rows(), key=score, reverse=True)
    previous, matches = None, []
    for position, row in enumerate(rows, 1):
        key = score(row)
        if key != previous:
            rank = position
            previous = key
        if not query or query in search_key(row["username"] + " " + row["name"]):
            matches.append(dict(row, rank=rank))
    pages = max(1, (len(matches) + page_size - 1) // page_size)
    page = min(page, pages)
    start = (page - 1) * page_size
    items = matches[start:start + page_size]
    versions = dict(Avatar.objects.filter(user__username__in=[r["username"] for r in items])
                    .values_list("user__username", "version"))
    for row in items:
        row["avatar_url"] = Avatar.url_for(versions.get(row["username"]))
    return dict(items=items, total=len(matches), page=page, pages=pages, page_size=page_size, sort=metric)


@endpoint(public=True)
def rankings(request):
    rows = list(individual_rows())
    teams = [{"id":c.id,"name":c.title,"rows":[{"name":r["name"],"rank":r["rank"],"points":r["points"]}
             for r in scoreboard(c)]} for c in Contest.objects.filter(
                published=True,team_mode=True,start__lte=timezone.now(),cancellation_reason="").order_by("-end")[:20]]
    return {"items":rows, "teams":teams, "updated":timezone.now()}


@endpoint(public=True)
def profile(request, username):
    users = User.objects.select_related("profile").annotate(avatar_version=F("avatar__version"))
    u = get_object_or_404(users, is_active=True, username__iexact=username)
    rows = list(public_results().filter(user=u).order_by("-created", "-pk"))
    ratings = history()
    data = personal(u, rows, ratings, True)
    data["avatar_url"] = Avatar.url_for(u.avatar_version)
    data.update(practice_activity(rows))
    data.update(profile_standing(u, data, ratings))
    del data["difficulties"]
    data["joined"] = timezone.localdate(u.date_joined).replace(day=1)
    # Leave comment text and source code to the existing permission-checked endpoints.
    comments = Comment.objects.filter(author=u, hidden=False, problem__status="public")
    data["comment_count"] = comments.count()
    data["comments"] = list(comments.order_by("-created", "-pk").values(
        "id", "problem__code", "problem__title", "created")[:20])
    return data


urlpatterns = [path("users/", users), path("rankings/",rankings), path("profile/<str:username>/",profile)]
