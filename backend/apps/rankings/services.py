from collections import defaultdict

from django.db import connection, transaction
from django.utils import timezone

from apps.contests.models import Contest
from apps.contests.services import scoreboard
from .models import RatingBatch, RatingPolicy
from .rating import INITIAL_MEAN, INITIAL_THRESHOLD, MODEL, recalculate_ratings


def _placements(contest, previous):
    """Only use a complete set of places when replaying the rating chain."""
    rows = scoreboard(contest)
    if any(row["pending"] for row in rows):
        if not previous:
            return []
        if "placements" in previous:
            return previous["placements"]
        # Older batches recorded just the rated subset.
        return [[int(uid), rank, True] for uid, rank in zip(previous["ordered"], previous["ranks"], strict=True)]
    return [[row["user_id"], row["rank"], bool(row["attempts"])] for row in rows if not row["team_id"]]


@transaction.atomic
def rebuild_ratings():
    if connection.vendor == "postgresql":
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(50972521)")
    prev = RatingBatch.objects.order_by("-pk").first()
    previous = {item["contest"]: item for item in prev.inputs} if prev else {}
    chain = defaultdict(list)
    inputs = []
    contests = Contest.objects.filter(
        published=True, rated=True, finalized=True, team_mode=False,
        end__lte=timezone.now(), cancellation_reason="",
    ).select_related("rating_policy").order_by("end", "pk")
    for contest in contests:
        rule = getattr(contest, "rating_policy", None) or RatingPolicy(contest=contest)
        placements = _placements(contest, previous.get(contest.pk))
        ids, ranks = [], []
        for uid, rank, attempted in placements:
            prior = chain.get(str(uid), [])
            rating = prior[-1]["rating"] if prior else INITIAL_THRESHOLD
            if (uid in rule.excluded or (uid in rule.disqualified and not rule.rate_disqualified)
                    or not (attempted or rule.rate_all)
                    or (rule.rating_floor is not None and rating < rule.rating_floor)
                    or (rule.rating_ceiling is not None and rating > rule.rating_ceiling)):
                continue
            ids.append(str(uid))
            ranks.append(rank)
        if not ids:
            continue
        history = [chain[k] for k in ids]
        means = [h[-1]["mean"] if h else INITIAL_MEAN for h in history]
        ratings, updated, performances = recalculate_ratings(
            ranks, means, [len(h) for h in history], [[x["performance"] for x in reversed(h)] for h in history],
        )
        inputs.append({
            "contest": contest.pk, "ordered": ids, "ranks": ranks, "means": means,
            "placements": placements,
        })
        for i, key in enumerate(ids):
            chain[key].append(dict(
                contest=contest.pk, title=contest.title, end=contest.end.isoformat(), rank=ranks[i],
                mean=updated[i], rating=ratings[i], performance=performances[i],
            ))
    if (inputs or prev) and (
        not prev or prev.model_version != MODEL or prev.results != chain or prev.inputs != inputs
    ):
        RatingBatch.objects.create(model_version=MODEL, inputs=inputs, results=dict(chain))
