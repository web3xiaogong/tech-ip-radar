"""Tests for the scoring module with updated weights."""
from app.core.scoring import calc_opportunity_score, check_compliance_intercept


def test_basic_score():
    score = calc_opportunity_score(
        demand=8.0, longevity=8.0, personal_fit=8.0,
        moat=8.0, platform_fit=8.0, novelty=8.0,
    )
    # All 8.0: 8*(0.22+0.22+0.18+0.14+0.12+0.12) = 8*1.0 = 8.0
    assert score == 8.0


def test_weighted_score():
    score = calc_opportunity_score(
        demand=5.0, longevity=9.0, personal_fit=7.0,
        moat=9.0, platform_fit=6.0, novelty=4.0,
    )
    expected = 5*0.14 + 9*0.22 + 7*0.18 + 9*0.22 + 6*0.12 + 4*0.12
    assert score == round(expected, 2)


def test_with_bonuses():
    score = calc_opportunity_score(
        demand=7.0, longevity=7.0, personal_fit=7.0,
        moat=7.0, platform_fit=7.0, novelty=7.0,
        builder_bonus=1.5, empty_field_bonus=0.5,
    )
    assert score == round(7.0 + 1.5 + 0.5, 2)


def test_score_clamped():
    score = calc_opportunity_score(
        demand=10.0, longevity=10.0, personal_fit=10.0,
        moat=10.0, platform_fit=10.0, novelty=10.0,
        builder_bonus=3.0, empty_field_bonus=2.0,
    )
    assert score == 10.0  # clamped to max 10


def test_zero_scores():
    score = calc_opportunity_score(
        demand=0, longevity=0, personal_fit=0,
        moat=0, platform_fit=0, novelty=0,
    )
    assert score == 0.0


def test_compliance_intercept_block():
    blocked, reason = check_compliance_intercept(8.0, threshold=7.0)
    assert blocked is True
    assert "exceeds" in reason


def test_compliance_intercept_pass():
    blocked, reason = check_compliance_intercept(5.0, threshold=7.0)
    assert blocked is False
    assert reason == ""
