"""Invented data for the examples and the tests. No market price is in here.

Because the data is invented, the right answer of each method is known beforehand.
"""
import datetime as dt

import numpy as np


def questions(number=6000, days=300, tilt=0.0, seed=1):
    """Settled questions. With tilt=0 the market is honest. With tilt=0.1 things happen less
    often than it says, and most of all around 50%."""
    rng = np.random.default_rng(seed)
    said = rng.beta(0.6, 0.9, number).clip(0.001, 0.999)
    truth = said - tilt * 4 * said * (1 - said)
    return said, (rng.random(number) < truth).astype(int), rng.integers(0, days, number)


def weekends(number=60, shares=8, known=0.25, noise=0.004, seed=2):
    """Weekend moves of shares, and the guess of a token that knows the part `known` of each move."""
    rng = np.random.default_rng(seed)
    market = rng.normal(0, 0.012, (number, 1))
    real = market + rng.normal(0, 0.012, (number, shares))
    guess = known * real + rng.normal(0, noise, (number, shares))
    weekend = np.repeat(np.arange(number), shares)
    return guess.ravel(), real.ravel(), weekend


def coin(days=3000, start=100.0, yearly_move=0.65, yearly_trend=0.25, seed=3):
    """Daily closes of an invented coin, with their dates."""
    rng = np.random.default_rng(seed)
    steps = rng.normal(yearly_trend / 365, yearly_move / 365 ** 0.5, days - 1)
    closes = start * np.exp(np.concatenate([[0], np.cumsum(steps)]))
    return [dt.date(2000, 1, 1) + dt.timedelta(days=i) for i in range(days)], closes
