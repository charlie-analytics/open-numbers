"""Method 1. When a market says 70%, does it happen 70 times in 100?

One question can never show that a forecast was wrong, so many settled questions are
sorted into ten groups by the chance the market gave, and each group is counted.

    said      the price of the "yes" ticket one day before the planned end, 0 to 1
    happened  1 if the answer was yes, 0 if it was no
    day       the planned end, used to draw whole days again at random
"""
from dataclasses import dataclass

import numpy as np

GROUPS = 10


@dataclass
class Group:
    """All questions whose price fell in the same tenth."""
    low: float          # lower edge of the group, in percent
    questions: int
    said: float         # average price, in percent
    happened: float     # how many times in 100 the answer was yes


def _arrays(said, happened):
    said, happened = np.asarray(said, float), np.asarray(happened, float)
    if said.shape != happened.shape:
        raise ValueError("said and happened need the same length")
    if said.size and (said.min() < 0 or said.max() > 1):
        raise ValueError("prices must lie between 0 and 1")
    return said, happened


def _group_number(said):
    # A price of exactly 1 belongs to the last group.
    return np.minimum((said * GROUPS).astype(int), GROUPS - 1)


def ten_groups(said, happened):
    """Count every tenth on its own. An empty tenth is returned as None."""
    said, happened = _arrays(said, happened)
    number, out = _group_number(said), []
    for i in range(GROUPS):
        inside = number == i
        out.append(Group(100 * i / GROUPS, int(inside.sum()), 100 * said[inside].mean(),
                         100 * happened[inside].mean()) if inside.any() else None)
    return out


def usual_miss(groups):
    """Average distance between said and happened, in points. Every question counts once."""
    groups = [g for g in groups if g]
    return sum(g.questions * abs(g.happened - g.said) for g in groups) / sum(g.questions for g in groups)


def near(said, happened, low=0.65, high=0.75):
    """The answer to the title: all questions priced between low and high (high left out)."""
    said, happened = _arrays(said, happened)
    inside = (said >= low) & (said < high)
    if not inside.any():
        return None
    return Group(100 * low, int(inside.sum()), 100 * said[inside].mean(), 100 * happened[inside].mean())


def luck_range(said, happened, day, draws=400, level=0.90, seed=4):
    """Range that luck alone gives each group, found by drawing whole days again at random.

    Questions that end on the same day share news and results. Drawing single questions
    would treat them as unrelated and make the range too narrow.
    Returns one (low, high) pair in percent for each group, or None.
    """
    said, happened = _arrays(said, happened)
    number = _group_number(said)
    _, day_number = np.unique(np.asarray(day), return_inverse=True)
    days = day_number.max() + 1
    asked, came = np.zeros((days, GROUPS)), np.zeros((days, GROUPS))
    np.add.at(asked, (day_number, number), 1)
    np.add.at(came, (day_number, number), happened)

    picks = np.random.default_rng(seed).integers(0, days, size=(draws, days))
    n, yes = asked[picks].sum(axis=1), came[picks].sum(axis=1)
    with np.errstate(invalid="ignore"):
        hit = 100 * yes / n
    tail = 50 * (1 - level)
    out = []
    for i in range(GROUPS):
        column = hit[:, i][~np.isnan(hit[:, i])]
        out.append(tuple(np.percentile(column, [tail, 100 - tail])) if column.size else None)
    return out


def fits_luck(group, luck, slack=0.5):
    """True if what the market said lies inside the luck range, with half a point for rounding."""
    return luck[0] - slack <= group.said <= luck[1] + slack
