import numpy as np
import pytest

import invented_data as made_up
from open_numbers import calibration as cal


def test_groups_by_hand():
    groups = cal.ten_groups([0.72, 0.78, 0.71, 0.05], [1, 1, 0, 0])
    assert groups[7].questions == 3
    assert groups[7].said == pytest.approx(100 * (0.72 + 0.78 + 0.71) / 3)
    assert groups[7].happened == pytest.approx(200 / 3)
    assert groups[0].happened == 0 and groups[4] is None


def test_edges():
    groups = cal.ten_groups([0.0, 1.0, 0.9, 0.1], [0, 1, 1, 0])
    assert [g.questions if g else 0 for g in groups] == [1, 1, 0, 0, 0, 0, 0, 0, 0, 2]


def test_every_question_counts_once_in_the_usual_miss():
    groups = cal.ten_groups([0.5] * 3 + [0.95], [1, 1, 1, 0])
    assert cal.usual_miss(groups) == pytest.approx((3 * 50 + 95) / 4)


def test_seventy_leaves_the_upper_edge_out():
    assert cal.near([0.65, 0.70, 0.75], [1, 0, 1]).questions == 2
    assert cal.near([0.1], [0]) is None


def test_an_honest_market_passes_and_a_tilted_one_fails():
    honest, tilted = made_up.questions(), made_up.questions(tilt=0.08)
    count = lambda q: sum(cal.fits_luck(g, r) for g, r in zip(cal.ten_groups(*q[:2]), cal.luck_range(*q)))
    assert count(honest) >= 8
    assert count(tilted) <= 5
    assert cal.usual_miss(cal.ten_groups(*tilted[:2])) > 2 * cal.usual_miss(cal.ten_groups(*honest[:2]))


def test_days_with_one_shared_outcome_widen_the_range():
    # 20 questions on each day all go the same way, so 1,000 questions are only 50 observations.
    rng = np.random.default_rng(0)
    day = np.repeat(np.arange(50), 20)
    together = np.repeat(rng.random(50) < 0.7, 20).astype(int)
    alone = (rng.random(1000) < 0.7).astype(int)
    width = lambda h: np.diff(cal.luck_range([0.7] * 1000, h, day)[7])[0]
    assert width(together) > 2.5 * width(alone)


def test_bad_input():
    with pytest.raises(ValueError):
        cal.ten_groups([1.2], [1])
    with pytest.raises(ValueError):
        cal.ten_groups([0.2, 0.3], [1])
