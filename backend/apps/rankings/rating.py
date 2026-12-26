"""Independent numerical implementation of the specification's V10 equations.

Reference and comparison procedure in README.md. No dependency on the OJ site.
Input order is best to worst. Each performance history is newest first.
"""

from bisect import bisect_right
from math import pi, sqrt, tanh

MODEL = "V10-3b4577391edb63ed3626e55459751b293203ea5a"
INITIAL_MEAN = 1500.0
INITIAL_THRESHOLD = 1200
NOISE = 328.33 ** 2
PRIOR = 40000 * (NOISE / 212 ** 2)
DRIFT = 1219.047619 * (NOISE / 212 ** 2)
LIMIT = sqrt((sqrt(DRIFT ** 2 + 4 * NOISE * DRIFT) - DRIFT) / 2)
SCALE = sqrt(3) / pi
BOUNDS = (INITIAL_MEAN - 20 * sqrt(PRIOR), INITIAL_MEAN + 20 * sqrt(PRIOR))

THRESHOLDS = (1200, 1400, 1600, 1900, 2200, 2300, 2400, 2600, 2900)
LEVELS = (
    "Newbie", "Pupil", "Specialist", "Expert", "Candidate Master", "Master",
    "International Master", "Grandmaster", "International Grandmaster", "Legendary Grandmaster",
)


def rating_name(value):
    return None if value is None else LEVELS[bisect_right(THRESHOLDS, value)]


def _root(curve, target, interval=BOUNDS):
    """Invert an increasing curve with the same final 2-point bracket as V10."""
    left, right = interval
    while right - left > 2:
        mid = (right + left) / 2
        value = curve(mid)
        if value == target:
            return mid
        if value < target:
            left = mid
        else:
            right = mid
    low, high = curve(left), curve(right)
    if target <= low:
        return left
    if target >= high:
        return right
    fraction = (target - low) / (high - low)
    return left * (1 - fraction) + right * fraction


def _performances(ranks, means, widths):
    def field(x):
        return sum(tanh((x - m) / (2 * d)) * (1 / d) for m, d in zip(means, widths))

    def estimate(index, interval):
        # Use ordered addition here, not a compensated sum. A tie contributes zero.
        target = 0.0
        place = ranks[index]
        for other, width in zip(ranks, widths):
            if place != other:
                target += (1 if place < other else -1) / width
        return _root(field, target, interval)

    last = len(ranks) - 1
    result = [0.0] * len(ranks)
    result[0] = estimate(0, BOUNDS)
    result[last] = estimate(last, BOUNDS)
    # The bracket affects rounding even for tied contestants. Split by position.
    intervals = [(0, last)]
    while intervals:
        a, b = intervals.pop()
        if b - a < 2:
            continue
        mid = (a + b) // 2
        result[mid] = estimate(mid, (result[b], result[a]))
        intervals.extend(((a, mid), (mid, b)))
    return result


def _posterior(previous, history, variance):
    width = sqrt(NOISE) * SCALE
    weight = 1.0
    precision = 0.0
    observations = []
    for age, score in enumerate(history):
        if age:
            v = variance[len(history) - age]
            weight *= (v / (v + DRIFT)) ** 2
        observations.append((score, weight / width))
        precision += weight / NOISE

    def influence(x, offset=0):
        return sum(w * tanh((x - score) / (2 * width)) for score, w in observations[offset:])

    prior = 1 / variance[len(history)] - precision
    center = previous + influence(previous, 1) / prior
    return _root(lambda x: prior * x + influence(x), prior * center)


def recalculate_ratings(ranking, old_mean, times_ranked, historical_p):
    """Return parallel lists of displayed ratings, means and performances."""
    if not len(ranking) == len(old_mean) == len(times_ranked) == len(historical_p):
        raise ValueError("Thiếu dữ liệu Rating.")
    if any(n != len(h) for n, h in zip(times_ranked, historical_p)):
        raise ValueError("Lịch sử performance không đầy đủ.")
    if any(a > b for a, b in zip(ranking, ranking[1:])):
        raise ValueError("Thứ hạng phải theo thứ tự tăng dần.")

    # Local table avoids sharing mutable variance state across request threads.
    variance = [PRIOR]
    for _ in range(max(times_ranked, default=0) + 1):
        variance.append(1 / (1 / (variance[-1] + DRIFT) + 1 / NOISE))

    if len(ranking) <= 1:
        performances, means = list(old_mean), list(old_mean)
    else:
        widths = [SCALE * sqrt(variance[n] + DRIFT + NOISE) for n in times_ranked]
        performances = _performances(ranking, old_mean, widths)
        means = [
            _posterior(old, [score, *history], variance)
            for old, score, history in zip(old_mean, performances, historical_p)
        ]
    ratings = [
        max(1, round(mean - (sqrt(variance[n + 1]) - LIMIT)))
        for mean, n in zip(means, times_ranked)
    ]
    return ratings, means, performances
