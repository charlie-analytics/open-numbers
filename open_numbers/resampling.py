"""How much do overlapping windows overstate the sample?

Two loans of 365 days that start one day apart share 364 days. They are almost the same
observation, so thousands of windows can hold the evidence of a handful.
"""
import numpy as np


def block_means(values, block, draws=2000, seed=11):
    """Average of `values` in each draw of a circular block bootstrap.

    Blocks of neighbouring first days are drawn whole, so the overlap inside a block stays.
    The end of the record is joined to its start, so that every day is equally likely.
    """
    values = np.asarray(values, float)
    n = len(values)
    if not 0 < block <= n:
        raise ValueError("the block must fit into the record")
    summed = np.concatenate([[0.0], np.cumsum(np.concatenate([values, values]))])
    starts = np.arange(n)
    whole, rest = divmod(n, block)
    rng = np.random.default_rng(seed)
    full = summed[starts + block] - summed[starts]
    total = full[rng.integers(0, n, size=(draws, whole))].sum(axis=1)
    if rest:
        part = summed[starts + rest] - summed[starts]
        total += part[rng.integers(0, n, size=draws)]
    return total / n


def block_range(values, block, draws=2000, level=0.90, seed=11):
    """Range of the average over the draws, for example from the 5th to the 95th percentile."""
    tail = 50 * (1 - level)
    return tuple(np.percentile(block_means(values, block, draws, seed), [tail, 100 - tail]))


def worth_in_independent_days(flags, block, draws=2000, seed=11):
    """How many unrelated windows would give the same uncertainty as these overlapping ones.

        p * (1 - p) / variance of the block averages

    Returns NaN if the event never or always happened.
    """
    flags = np.asarray(flags, float)
    p = flags.mean()
    if p in (0.0, 1.0):
        return float("nan")
    return p * (1 - p) / block_means(flags, block, draws, seed).var()


def separate_windows(flags, term):
    """Frequency from windows that do not overlap, once for each possible first day.

    Starting on day 0, term, 2 * term, ... gives one answer. Starting on day 1 gives another.
    Returns (frequencies, windows in each), one entry for each of the `term` starting points.
    """
    flags = np.asarray(flags, float)
    picks = [flags[i::term] for i in range(min(term, len(flags)))]
    return np.array([p.mean() for p in picks]), np.array([len(p) for p in picks])


def highest_with_no_case(windows, level=0.95):
    """If nothing happened in this many unrelated windows, the largest frequency that would
    still have left a chance of 1 - level to see nothing."""
    return 1 - (1 - level) ** (1 / windows)


def range_for(share, windows, z=1.645):
    """Wilson range for a frequency seen in a number of unrelated windows (z = 1.645 is 90%)."""
    middle = (share + z * z / (2 * windows)) / (1 + z * z / windows)
    half = z * np.sqrt(share * (1 - share) / windows + z * z / (4 * windows ** 2)) / (1 + z * z / windows)
    return 0.0 if share == 0 else float(middle - half), 1.0 if share == 1 else float(middle + half)


def invented_records(mean, spread, days, records=1000, seed=7):
    """Price records in which every daily move is drawn on its own, one row for each record.

    In such a world the true frequency is known, so a method can be tested against it.
    """
    steps = np.random.default_rng(seed).normal(mean, spread, size=(records, days - 1))
    return np.exp(np.concatenate([np.zeros((records, 1)), np.cumsum(steps, axis=1)], axis=1))


def worth_in_invented_records(records, term, loan):
    """How many unrelated windows give the same spread as the overlapping ones do between
    invented records of equal length. Returns (windows, average frequency)."""
    seen = (records[:, term:] < loan * records[:, :-term]).mean(axis=1)
    p = seen.mean()
    return (p * (1 - p) / seen.var() if 0 < p < 1 and seen.var() else float("nan")), p
