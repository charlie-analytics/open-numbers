"""Method 2. Does the Sunday price of a token know Monday's opening price of the share?

The share closes on Friday at 16:00 in New York and opens on Monday at 9:30. A token of the
same share trades all weekend. The distance from Friday's close to Monday's opening is "the
way", and the score is the part of the way that a guess had come.

    guess   how far the token moved since the closing bell, for example +0.012
    real    how far the share opened from Friday's close, for example +0.043
"""
import datetime as dt
from bisect import bisect_right

import numpy as np

try:
    from zoneinfo import ZoneInfo
    NEW_YORK = ZoneInfo("America/New_York")
except Exception as error:      # Windows without the time zone tables
    raise ImportError("time zone tables are missing, run: pip install tzdata") from error

HOUR = 3600


def real_move(friday_close, monday_open, dividend=0.0):
    """The way. A share pays its dividend out that morning, and a token keeps it inside."""
    return (monday_open + dividend) / friday_close - 1


def token_move(at_the_bell, later):
    """Measured from the token's own price at the bell, so a small premium does not count as news."""
    return later / at_the_bell - 1


def part_of_the_way(guess, real):
    """1 is a perfect guess, 0 is as good as Friday's price, below 0 is worse than Friday's price.

        1 - sum of |guess - real| / sum of |real|
    """
    guess, real = np.asarray(guess, float), np.asarray(real, float)
    way = np.abs(real).sum()
    if way == 0:
        raise ValueError("no share moved, so there is no way to measure")
    return 1 - np.abs(guess - real).sum() / way


def right_direction(guess, real, at_least=0.01):
    """(times right, times asked) among guesses that had moved by at_least."""
    guess, real = np.asarray(guess, float), np.asarray(real, float)
    moved = np.abs(guess) >= at_least
    return int((guess[moved] * real[moved] > 0).sum()), int(moved.sum())


def weekend_range(guess, real, weekend, score=part_of_the_way, draws=1000, level=0.90, seed=48):
    """Range of the score when whole weekends are drawn again at random.

    Shares move together, so ten shares on one weekend are close to one observation.
    """
    guess, real = np.asarray(guess, float), np.asarray(real, float)
    _, number = np.unique(np.asarray(weekend), return_inverse=True)
    members = [np.flatnonzero(number == i) for i in range(number.max() + 1)]
    rng, scores = np.random.default_rng(seed), []
    for _ in range(draws):
        rows = np.concatenate([members[i] for i in rng.integers(0, len(members), len(members))])
        scores.append(score(guess[rows], real[rows]))
    tail = 50 * (1 - level)
    return tuple(np.percentile(scores, [tail, 100 - tail]))


def last_price(bars, moment, oldest=96 * HOUR):
    """Price of the last trade before a moment, from bars of (end of bar, last price, dollars traded).

    Bars without a trade are skipped. A price older than `oldest` seconds is no price.
    """
    i = bisect_right([b[0] for b in bars], moment) - 1
    while i >= 0 and not bars[i][2]:
        i -= 1
    return None if i < 0 or moment - bars[i][0] > oldest else bars[i][1]


def moments(friday, monday, early_close=False):
    """The three moments of a weekend as seconds since 1970, in New York time."""
    at = lambda day, hour, minute=0: int(
        dt.datetime(day.year, day.month, day.day, hour, minute, tzinfo=NEW_YORK).timestamp())
    return dict(bell=at(friday, 13 if early_close else 16),
                sunday=at(monday - dt.timedelta(days=1), 17),
                opening=at(monday, 9, 30))
