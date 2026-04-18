# followup_engine.py
# MediWeave — Clinical Follow-Up Question Generator
# Produces targeted follow-up questions based on detected patterns,
# uncertainty, and firewall decisions.

from shared_schema import (
    PatternResult, UncertaintyResult, FirewallResult,
    PatientInput, FollowUpResult,
)
from typing import List


# ─────────────────────────────────────────────────────────
# QUESTION BANK — pattern-specific follow-up questions
# ─────────────────────────────────────────────────────────

PATTERN_QUESTIONS = {
    "cardio_respiratory_overlap": [
        "Do you have chest tightness or pressure, even mild or intermittent?",
        "Is the discomfort spreading to your arm, jaw, neck, or back?",
        "Do you have a history of heart disease or high blood pressure?",
        "Have you experienced this symptom combination before?",
    ],
    "atypical_cardiac_silent": [
        "Do you feel any pressure, tightness, or heaviness in your chest — even if mild or comes and goes?",
        "Is the discomfort spreading to your left arm, jaw, neck, or back?",
        "Do you have a history of heart disease, high blood pressure, or high cholesterol?",
        "Has this happened before? If yes, what was the diagnosis at the time?",
    ],
    "neurological_alert": [
        "Did the headache come on suddenly or gradually?",
        "Are you experiencing any vision changes or sensitivity to light?",
        "Have you had any recent head injury or fall?",
        "Is this the worst headache you have ever experienced?",
    ],
    "covid_profile": [
        "Have you had a COVID-19 test in the last 5 days?",
        "Have you been in contact with a confirmed COVID-19 case recently?",
        "Are you experiencing any difficulty breathing while walking or at rest?",
        "Has your sense of smell or taste changed suddenly?",
    ],
}

DEFAULT_QUESTIONS = [
    "How many days have these symptoms been present?",
    "Do you have any chronic conditions such as diabetes or heart disease?",
    "Are you currently taking any medications?",
    "Have these symptoms occurred before? If yes, what was the diagnosis?",
]

ELDERLY_QUESTION = (
    "Have you had any falls or balance problems recently?"
)

# ─────────────────────────────────────────────────────────
# PRIORITY MAP — firewall action → follow-up priority
# ─────────────────────────────────────────────────────────

PRIORITY_MAP = {
    "EMERGENCY_REDIRECT": "immediate",
    "CARDIAC_ESCALATION": "immediate",
    "PAEDIATRIC_ESCALATION": "immediate",
    "ELDERLY_ESCALATION": "soon",
    "REQUEST_MORE_INFO": "soon",
    "PROCEED": "routine",
}


def generate_followup(
    patterns: PatternResult,
    uncertainty: UncertaintyResult,
    firewall: FirewallResult,
    patient: PatientInput,
) -> FollowUpResult:
    """
    Generates targeted follow-up questions based on detected patterns,
    uncertainty, and firewall decisions.
    """
    # Step 1: Select questions based on dominant pattern
    if (patterns.dominant_pattern is not None
            and patterns.dominant_pattern in PATTERN_QUESTIONS):
        questions = PATTERN_QUESTIONS[patterns.dominant_pattern][:4]
        pattern_basis = patterns.dominant_pattern
    else:
        questions = DEFAULT_QUESTIONS.copy()
        pattern_basis = None

    # Step 2: Elderly patient adjustment
    if patient.age >= 65 and ELDERLY_QUESTION not in questions:
        questions = questions[:3] + [ELDERLY_QUESTION]

    # Step 3: Determine priority
    priority = PRIORITY_MAP.get(firewall.action, "soon")

    # Step 4: Return result
    return FollowUpResult(
        questions=questions[:4],
        reason=firewall.message,
        priority=priority,
        pattern_basis=pattern_basis,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import (
        NormalizedFeatures, TriageOutput, build_symptom_vector,
    )
    from pattern_detector import detect_patterns
    from uncertainty_engine import compute_uncertainty
    from safety_firewall import run_firewall

    syms = ["fatigue", "nausea", "shortness_of_breath"]
    nf = NormalizedFeatures(
        age=52, gender=0,
        symptom_vector=build_symptom_vector(syms),
        symptom_names=syms, duration_days=0,
        severity=0, comorbidity_flag=0,
        medication_flag=0, language="en",
    )
    triage = TriageOutput(
        risk_level="monitor", confidence=0.50, normalized=nf,
    )
    patient = PatientInput(
        age=52, gender="male", symptoms=syms,
        duration_days=0, severity="low",
    )
    pats = detect_patterns(syms)
    unc = compute_uncertainty(nf, pats)
    fw = run_firewall(triage, unc, pats, patient)
    r = generate_followup(pats, unc, fw, patient)

    assert len(r.questions) <= 4
    assert len(r.questions) >= 1
    assert r.priority in ["immediate", "soon", "routine"]
    assert r.pattern_basis == "atypical_cardiac_silent"

    # Elderly patient gets elderly question
    patient_old = PatientInput(
        age=72, gender="female", symptoms=["fatigue"],
        duration_days=0, severity="low",
    )
    pats_old = detect_patterns(["fatigue"])
    nf_old = NormalizedFeatures(
        age=72, gender=1,
        symptom_vector=build_symptom_vector(["fatigue"]),
        symptom_names=["fatigue"], duration_days=0,
        severity=0, comorbidity_flag=0,
        medication_flag=0, language="en",
    )
    triage_old = TriageOutput(
        risk_level="routine", confidence=0.60, normalized=nf_old,
    )
    unc_old = compute_uncertainty(nf_old, pats_old)
    fw_old = run_firewall(triage_old, unc_old, pats_old, patient_old)
    r_old = generate_followup(pats_old, unc_old, fw_old, patient_old)
    assert any("fall" in q.lower() for q in r_old.questions)

    print("followup_engine: all tests passed")
