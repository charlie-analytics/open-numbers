import datetime as dt

import numpy as np
import pytest

from open_numbers import last_day as ld, resampling as rs
from open_numbers.public_sources import without_holes


def test_block_means_keep_the_average():
    values = np.random.default_rng(0).random(997)
    assert rs.block_means(values, 50, draws=4000).mean() == pytest.approx(values.mean(), abs=0.003)


def test_unrelated_values_are_worth_their_number():
    flags = np.random.default_rng(1).random(4000) < 0.3
    assert rs.worth_in_independent_days(flags, 1, draws=6000) == pytest.approx(4000, rel=0.1)


def test_repeated_values_are_worth_less():
    flags = np.repeat(np.random.default_rng(2).random(400) < 0.3, 10)
    assert 250 < rs.worth_in_independent_days(flags, 100, draws=6000) < 600


def test_separate_windows():
    freq, windows = rs.separate_windows([1, 0, 0, 1, 0, 0, 1], 3)
    assert windows.tolist() == [3, 2, 2]
    assert freq.tolist() == [1, 0, 0]


def test_nothing_seen_does_not_mean_impossible():
    # With 95% certainty and 59 unrelated windows the limit is close to 5%.
    assert rs.highest_with_no_case(59) == pytest.approx(0.05, abs=0.001)
    assert np.isnan(rs.worth_in_independent_days([0] * 50, 5))


def test_wilson_range_against_a_published_formula_value():
    # 10 of 100 at 95%: 5.52% to 17.44%
    low, high = rs.range_for(0.1, 100, z=1.96)
    assert (low, high) == (pytest.approx(0.0552, abs=1e-4), pytest.approx(0.1744, abs=1e-4))
    assert rs.range_for(0, 10)[0] == 0


def test_tested_range_holds_the_truth_more_often_than_the_block_range():
    term, loan = 90, 0.8
    first, second = rs.invented_records(0.0, 0.035, 1500, 300, seed=1), rs.invented_records(0.0, 0.035, 1500, 300, seed=2)
    unrelated, truth = rs.worth_in_invented_records(first, term, loan)
    assert 1500 / 90 * 0.7 < unrelated < 1500 / 10
    flags = [ld.short_at_end(path, term, loan) for path in second]
    holds = lambda r: r[0] <= truth <= r[1]
    careful = np.mean([holds(rs.range_for(f.mean(), unrelated)) for f in flags])
    block = np.mean([holds(rs.block_range(f, term, 200)) for f in flags])
    assert careful > 0.82 and careful > block


def test_a_hole_in_the_record_stops_the_count():
    day = lambda i: dt.date(2026, 1, i)
    with pytest.raises(ValueError, match="missing"):
        without_holes({day(1): 1.0, day(3): 2.0}, day(1), day(3))
