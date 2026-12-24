import datetime as dt

import numpy as np
import pytest

import invented_data as made_up
from open_numbers import weekend as wk


def test_scores_with_known_answers():
    real = [0.04, -0.02, 0.01]
    assert wk.part_of_the_way(real, real) == 1
    assert wk.part_of_the_way([0, 0, 0], real) == 0
    assert wk.part_of_the_way([0.02, -0.01, 0.005], real) == pytest.approx(0.5)
    assert wk.part_of_the_way([-0.04, 0.02, -0.01], real) == pytest.approx(-1)


def test_no_move_has_no_score():
    with pytest.raises(ValueError):
        wk.part_of_the_way([0.1], [0.0])


def test_dividend_is_added_back():
    # A share that closes at 100, pays 2 and opens at 98 has not moved.
    assert wk.real_move(100, 98, 2) == pytest.approx(0)


def test_premium_of_the_token_is_no_news():
    assert wk.token_move(103, 103) == 0


def test_direction_counts_only_real_moves():
    assert wk.right_direction([0.02, -0.02, 0.001, 0.015], [0.01, 0.01, 0.01, 0.03]) == (2, 3)


def test_range_holds_the_known_part():
    guess, real, weekend = made_up.weekends(number=200, known=0.4, noise=0.0)
    assert wk.part_of_the_way(guess, real) == pytest.approx(0.4)
    guess, real, weekend = made_up.weekends(known=0.4, noise=0.002)
    low, high = wk.weekend_range(guess, real, weekend, draws=300)
    assert low < wk.part_of_the_way(guess, real) < high


def test_last_price_skips_bars_without_a_trade():
    bars = [(100, 10.0, 5), (200, 11.0, 7), (300, 99.0, 0), (400, 12.0, 1)]
    assert wk.last_price(bars, 350) == 11.0
    assert wk.last_price(bars, 400) == 12.0          # a bar that ends at this moment counts
    assert wk.last_price(bars, 50) is None
    assert wk.last_price(bars, 10_000, oldest=1000) is None


def test_moments_follow_new_york_over_the_clock_change():
    # Summer time ended on Sunday, 1 November 2026: that weekend has one more hour.
    usual = wk.moments(dt.date(2026, 10, 23), dt.date(2026, 10, 26))
    longer = wk.moments(dt.date(2026, 10, 30), dt.date(2026, 11, 2))
    length = lambda m: (m["opening"] - m["bell"]) / 3600
    assert length(usual) == 65.5 and length(longer) == 66.5
    assert length(wk.moments(dt.date(2026, 10, 23), dt.date(2026, 10, 26), early_close=True)) == 68.5
