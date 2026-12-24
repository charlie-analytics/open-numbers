import math

import numpy as np
import pytest

import invented_data as made_up
from open_numbers import last_day as ld

# Six closes that can be checked by hand, with a term of two days.
CLOSES = [100, 40, 90, 200, 80, 100]


def test_values_by_hand():
    assert ld.value_at_end(CLOSES, 2) == pytest.approx([0.9, 5.0, 80 / 90, 0.5])
    assert ld.lowest_on_the_way(CLOSES, 2) == pytest.approx([0.4, 90 / 40, 80 / 90, 0.4])


def test_exactly_the_loan_is_covered():
    assert ld.short_at_end(CLOSES, 2, 0.5).tolist() == [False] * 4
    assert ld.short_at_end(CLOSES, 2, 0.51).tolist() == [False, False, False, True]


def test_a_fall_on_the_way_is_seen_only_by_the_daily_lender():
    assert ld.short_on_some_day(CLOSES, 2, 0.5).tolist() == [True, False, False, True]


def test_first_day_itself_does_not_count():
    assert not ld.short_on_some_day([1, 5, 5, 5], 2, 0.9).any()


def test_sale_is_made_at_the_first_close_below_the_line():
    raised = ld.sold_on_the_way(CLOSES, 2, 0.5)
    assert raised[0] == pytest.approx(0.4) and np.isnan(raised[1]) and raised[3] == pytest.approx(0.4)
    # with a cushion the line is 0.95, so the first loan is still sold at 40 and the third at 80
    assert ld.sold_on_the_way(CLOSES, 2, 0.5, 0.9)[2] == pytest.approx(80 / 90)


def test_loss_is_counted_per_dollar_lent():
    assert ld.loss([0.4, 0.5, 2.0], 0.5) == pytest.approx([0.2, 0, 0])


def test_fair_charge_by_hand():
    # Half of the loans bring back 0.4 and half are repaid: 0.5 * 0.4 + 0.5 * 0.5 * (1 + c) = 0.5
    assert ld.fair_charge([0.4, 2.0], 0.5) == pytest.approx(0.2)
    assert ld.fair_charge([0.9, 2.0], 0.5) == pytest.approx(0, abs=1e-6)
    assert ld.fair_charge([0.1, 0.2], 0.5) == math.inf


def test_every_last_day_loss_is_also_a_loss_on_some_day():
    closes = made_up.coin()[1]
    for term in (30, 180):
        for loan in (0.5, 0.8):
            end, some = ld.short_at_end(closes, term, loan), ld.short_on_some_day(closes, term, loan)
            assert len(end) == len(closes) - term and not (end & ~some).any()


def test_frequency_matches_the_formula_on_a_long_invented_record():
    days, yearly_move, trend, term = 400_000, 0.65, 0.25, 90
    closes = made_up.coin(days=days, yearly_move=yearly_move, yearly_trend=trend)[1]
    sd = yearly_move * math.sqrt(term / 365)
    truth = (1 + math.erf((math.log(0.7) - trend * term / 365) / sd / math.sqrt(2))) / 2
    assert ld.short_at_end(closes, term, 0.7).mean() == pytest.approx(truth, abs=0.012)


def test_stretches():
    flags = np.zeros(100, bool)
    flags[[3, 4, 10, 60, 61, 99]] = True
    assert ld.stretches(flags, 30) == [(3, 10), (60, 61), (99, 99)]
    assert ld.stretches(flags, 5) == [(3, 4), (10, 10), (60, 61), (99, 99)]
    assert ld.stretches(np.zeros(5, bool), 30) == []


def test_bad_input():
    with pytest.raises(ValueError):
        ld.value_at_end([1, 2, 3], 3)
    with pytest.raises(ValueError):
        ld.value_at_end([1, 0, 3], 1)
