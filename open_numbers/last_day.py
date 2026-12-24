"""Method 3. A loan that is judged only on its last day.

The borrower hands over $100 of a coin and receives `loan` dollars, for example 50. The lender
never asks for more on the way. On the last day the loan is covered if the coin is still worth
at least the loan. Interest is left out; a loan of 50 at 10% is read as a loan of 55.

Every day in the record is used once as a first day. All prices are daily closes.
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def _prices(closes):
    closes = np.asarray(closes, float)
    if closes.ndim != 1 or not np.all(closes > 0):
        raise ValueError("closes must be one row of positive prices")
    return closes


def _check(closes, term):
    if not 0 < term < len(closes):
        raise ValueError("the term must be shorter than the record")


def value_at_end(closes, term):
    """What $1 of the coin on each first day was worth on the last day."""
    closes = _prices(closes)
    _check(closes, term)
    return closes[term:] / closes[:-term]


def lowest_on_the_way(closes, term):
    """Lowest daily close within the term, as a part of the first day's price."""
    closes = _prices(closes)
    _check(closes, term)
    return sliding_window_view(closes[1:], term).min(axis=1) / closes[:-term]


def short_at_end(closes, term, loan):
    """True for each first day whose loan was not covered on the last day. `loan` is 0.5 for 50%."""
    return value_at_end(closes, term) < loan


def short_on_some_day(closes, term, loan):
    """True for each first day after which the coin closed below the loan at least once."""
    return lowest_on_the_way(closes, term) < loan


def sold_on_the_way(closes, term, loan, cushion=0.0):
    """A lender who looks at every close and sells once the coin is worth less than the loan
    plus a cushion. Returns, for each first day, the money raised for each $1 of coin on the
    first day, or NaN if nothing was sold. The sale is made at that close, without cost."""
    closes = _prices(closes)
    _check(closes, term)
    path = sliding_window_view(closes[1:], term) / closes[:-term, None]
    under = path < loan * (1 + cushion)
    first = under.argmax(axis=1)
    raised = path[np.arange(len(path)), first]
    return np.where(under.any(axis=1), raised, np.nan)


def loss(worth, loan):
    """Money missing for each $1 lent. Nothing is missing if the coin covers the loan."""
    return np.maximum(0, 1 - np.asarray(worth, float) / loan)


def fair_charge(worth, loan, precision=1e-9):
    """Charge for each $1 lent at which the lender breaks even on average over the record.

    The borrower owes loan * (1 + charge) and hands over the coin when it is worth less:

        average of min(loan * (1 + charge), worth) = loan

    No profit, no cost of money and no reward for bearing the risk is in it. Returns infinity
    if no charge is high enough.
    """
    worth = np.asarray(worth, float)
    if worth.mean() <= loan:
        return float("inf")
    low, high = 0.0, 1.0
    while np.minimum(loan * (1 + high), worth).mean() < loan:
        high *= 2
    while high - low > precision:
        middle = (low + high) / 2
        if np.minimum(loan * (1 + middle), worth).mean() < loan:
            low = middle
        else:
            high = middle
    return high


def stretches(flags, gap):
    """Groups of first days with a loss. Two losses belong to one group if at most `gap` days
    lie between them. Returns a list of (first position, last position)."""
    out = []
    for i in np.flatnonzero(flags):
        if out and i - out[-1][1] <= gap:
            out[-1][1] = int(i)
        else:
            out.append([int(i), int(i)])
    return [tuple(g) for g in out]
