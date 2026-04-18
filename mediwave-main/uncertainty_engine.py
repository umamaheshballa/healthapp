# uncertainty_engine.py
# MediWeave — Uncertainty Quantification Engine
# Computes data completeness and diagnostic uncertainty scores.

from shared_schema import NormalizedFeatures, PatternResult, UncertaintyResult
from typing import List


def compute_uncertainty(
    normalized: NormalizedFeatures,
    patterns: PatternResult,
) -> UncertaintyResult:
    """
    Computes uncertainty score and data completeness for the current case.
    Returns UncertaintyResult with diagnosis_allowed flag.
    """
    symptom_count = sum(normalized.symptom_vector)

    # ── DATA COMPLETENESS (start at 0.50, add bonuses) ──────────────────
    completeness = 0.50
    completeness_factors: List[str] = ["Base completeness: 0.50"]

    if normalized.duration_days > 0:
        completeness += 0.15
        completeness_factors.append("+0.15: duration_days > 0")
    if normalized.severity > 0 or symptom_count > 2:
        completeness += 0.15
        completeness_factors.append(
            "+0.15: severity > 0 OR symptom_count > 2"
        )
    if normalized.comorbidity_flag == 1:
        completeness += 0.10
        completeness_factors.append("+0.10: comorbidity data provided")
    if normalized.medication_flag == 1:
        completeness += 0.10
        completeness_factors.append("+0.10: medication data provided")

    completeness = round(min(completeness, 1.0), 2)

    # ── UNCERTAINTY (start at 0.50, apply adjustments) ──────────────────
    uncertainty = 0.50
    uncertainty_factors: List[str] = ["Base uncertainty: 0.50"]

    if symptom_count >= 3:
        uncertainty -= 0.15
        uncertainty_factors.append("-0.15: symptom_count >= 3")
    if symptom_count <= 1:
        uncertainty += 0.20
        uncertainty_factors.append("+0.20: symptom_count <= 1")
    if normalized.duration_days > 1:
        uncertainty -= 0.10
        uncertainty_factors.append("-0.10: duration_days > 1")
    if normalized.duration_days == 0:
        uncertainty += 0.20
        uncertainty_factors.append("+0.20: duration_days == 0")
    if normalized.comorbidity_flag == 1:
        uncertainty -= 0.10
        uncertainty_factors.append("-0.10: comorbidity data present")
    if normalized.age > 65 and normalized.comorbidity_flag == 0:
        uncertainty += 0.15
        uncertainty_factors.append(
            "+0.15: age > 65 with no comorbidity data"
        )
    if patterns.dominant_pattern is not None:
        uncertainty -= 0.05
        uncertainty_factors.append("-0.05: dominant pattern detected")
    if patterns.has_red_flag and normalized.severity < 2:
        uncertainty += 0.10
        uncertainty_factors.append(
            "+0.10: red flag with low reported severity"
        )

    # Clamp to [0.05, 0.95]
    uncertainty = round(max(0.05, min(0.95, uncertainty)), 2)

    # ── DIAGNOSIS ALLOWED ───────────────────────────────────────────────
    diagnosis_allowed = uncertainty < 0.55 and completeness >= 0.50

    return UncertaintyResult(
        uncertainty_score=uncertainty,
        data_completeness=completeness,
        diagnosis_allowed=diagnosis_allowed,
        uncertainty_factors=uncertainty_factors,
        completeness_factors=completeness_factors,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import NormalizedFeatures, build_symptom_vector
    from pattern_detector import detect_patterns

    def make_nf(symptoms, age=35, duration=2, severity=1,
                comorbidity=0, medication=0):
        return NormalizedFeatures(
            age=age, gender=0,
            symptom_vector=build_symptom_vector(symptoms),
            symptom_names=symptoms,
            duration_days=duration, severity=severity,
            comorbidity_flag=comorbidity,
            medication_flag=medication, language="en"
        )

    # Test 1: clear case — many symptoms, duration given
    nf1 = make_nf(["fever", "cough", "fatigue"], duration=3)
    p1 = detect_patterns(["fever", "cough", "fatigue"])
    r1 = compute_uncertainty(nf1, p1)
    assert r1.diagnosis_allowed == True, f"Expected allowed, got {r1}"

    # Test 2: ambiguous case — 1 symptom, no duration
    nf2 = make_nf(["fatigue"], age=70, duration=0, comorbidity=0)
    p2 = detect_patterns(["fatigue"])
    r2 = compute_uncertainty(nf2, p2)
    assert r2.diagnosis_allowed == False, f"Expected blocked, got {r2}"

    # Test 3: red flag with low severity increases uncertainty
    nf3 = make_nf(["fatigue", "nausea", "shortness_of_breath"],
                  duration=0, severity=0)
    p3 = detect_patterns(["fatigue", "nausea", "shortness_of_breath"])
    r3 = compute_uncertainty(nf3, p3)
    assert r3.uncertainty_score > 0.55, f"Expected high uncertainty, got {r3.uncertainty_score}"

    print("uncertainty_engine: all tests passed")
