from typing import Tuple


def calc_opportunity_score(
    demand: float,
    longevity: float,
    personal_fit: float,
    moat: float,
    platform_fit: float,
    novelty: float,
    builder_bonus: float = 0.0,
    empty_field_bonus: float = 0.0,
) -> float:
    """Calculate opportunity score with updated weights (v2).

    Weights: longevity=0.22, moat=0.22, personal_fit=0.18,
             demand=0.14, platform_fit=0.12, novelty=0.12
    """
    score = (
        longevity * 0.22
        + moat * 0.22
        + personal_fit * 0.18
        + demand * 0.14
        + platform_fit * 0.12
        + novelty * 0.12
        + builder_bonus
        + empty_field_bonus
    )
    return round(max(0.0, min(10.0, score)), 2)


def check_compliance_intercept(compliance_risk_score: float, threshold: float = 7.0) -> Tuple[bool, str]:
    """Independent compliance interceptor. Does NOT participate in weighted scoring.
    Returns (should_block, reason).
    """
    if compliance_risk_score >= threshold:
        return True, f"Compliance risk score {compliance_risk_score} exceeds threshold {threshold}, content blocked"
    return False, ""
