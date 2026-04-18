# safety_firewall.py
# MediWeave — Pre-Diagnosis Safety Firewall
# Evaluates safety rules before allowing diagnosis to proceed.
# CRITICAL: This function must NEVER raise an exception.

from shared_schema import (
    TriageOutput, UncertaintyResult, PatternResult,
    PatientInput, FirewallResult,
)
from datetime import datetime, timezone


def run_firewall(
    triage: TriageOutput,
    uncertainty: UncertaintyResult,
    patterns: PatternResult,
    patient: PatientInput,
) -> FirewallResult:
    """
    Pre-diagnosis safety firewall. Evaluates rules in strict priority order.
    Once a rule triggers, returns immediately.
    NEVER raises an exception — always returns a FirewallResult.
    """
    try:
        evaluated = []
        ts = datetime.now(timezone.utc).isoformat()
        pattern_names = [p.name for p in patterns.patterns]

        # Rule 1 — Emergency override
        evaluated.append("Rule 1: Emergency override")
        if str(triage.risk_level) == "emergency":
            return FirewallResult(
                cleared=False,
                action="EMERGENCY_REDIRECT",
                rule_triggered="Rule 1: Emergency override",
                message="Immediate emergency care required. "
                        "Call 108 or 112 now.",
                rules_evaluated=evaluated,
                timestamp=ts,
            )

        # Rule 2 — Uncertainty block
        evaluated.append("Rule 2: Uncertainty block")
        if not uncertainty.diagnosis_allowed:
            return FirewallResult(
                cleared=False,
                action="REQUEST_MORE_INFO",
                rule_triggered="Rule 2: Uncertainty block",
                message="Insufficient data for safe diagnosis. "
                        "Follow-up questions required.",
                rules_evaluated=evaluated,
                timestamp=ts,
            )

        # Rule 3 — Silent cardiac risk
        evaluated.append("Rule 3: Silent cardiac risk")
        if "atypical_cardiac_silent" in pattern_names \
                and patient.age >= 45:
            return FirewallResult(
                cleared=False,
                action="CARDIAC_ESCALATION",
                rule_triggered="Rule 3: Silent cardiac risk",
                message=(
                    f"Atypical cardiac pattern detected in patient "
                    f"aged {patient.age}. ECG required before any "
                    f"recommendation can be issued."
                ),
                rules_evaluated=evaluated,
                timestamp=ts,
            )

        # Rule 4 — Elderly atypical
        evaluated.append("Rule 4: Elderly atypical")
        if patient.age >= 70 \
                and str(triage.risk_level) != "emergency" \
                and uncertainty.uncertainty_score > 0.40:
            return FirewallResult(
                cleared=False,
                action="ELDERLY_ESCALATION",
                rule_triggered="Rule 4: Elderly atypical",
                message="Atypical presentation in elderly patient. "
                        "Clinical review required.",
                rules_evaluated=evaluated,
                timestamp=ts,
            )

        # Rule 5 — Paediatric escalation
        evaluated.append("Rule 5: Paediatric escalation")
        if patient.age < 5 \
                and str(triage.risk_level) != "routine":
            return FirewallResult(
                cleared=False,
                action="PAEDIATRIC_ESCALATION",
                rule_triggered="Rule 5: Paediatric escalation",
                message="Non-routine symptoms in child under 5. "
                        "Paediatric review required.",
                rules_evaluated=evaluated,
                timestamp=ts,
            )

        # Rule 6 — All clear
        evaluated.append("Rule 6: Cleared")
        return FirewallResult(
            cleared=True,
            action="PROCEED",
            rule_triggered=None,
            message="All safety constraints satisfied. "
                    "Proceeding to recommendations.",
            rules_evaluated=evaluated,
            timestamp=ts,
        )

    except Exception as e:
        # Safety net — NEVER crash the pipeline
        return FirewallResult(
            cleared=False,
            action="EMERGENCY_REDIRECT",
            rule_triggered="INTERNAL_ERROR",
            message=(
                f"Firewall internal error: {str(e)}. "
                "Redirecting to emergency as precaution."
            ),
            rules_evaluated=["INTERNAL_ERROR"],
            timestamp=datetime.now(timezone.utc).isoformat(),
        )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import (
        NormalizedFeatures, TriageOutput,
        build_symptom_vector, PatientInput,
    )
    from uncertainty_engine import compute_uncertainty
    from pattern_detector import detect_patterns

    def make_patient(age=35, gender="male", symptoms=None,
                     duration=2, severity="low"):
        if symptoms is None:
            symptoms = ["fever"]
        return PatientInput(
            age=age, gender=gender, symptoms=symptoms,
            duration_days=duration, severity=severity,
        )

    # Test 1: ML emergency triggers Rule 1
    syms1 = ["chest_pain", "shortness_of_breath"]
    nf1 = NormalizedFeatures(
        age=45, gender=0,
        symptom_vector=build_symptom_vector(syms1),
        symptom_names=syms1, duration_days=1,
        severity=2, comorbidity_flag=0,
        medication_flag=0, language="en",
    )
    t1 = TriageOutput(risk_level="emergency", confidence=0.95, normalized=nf1)
    p1 = detect_patterns(syms1)
    u1 = compute_uncertainty(nf1, p1)
    pt1 = make_patient(age=45, symptoms=syms1, duration=1, severity="high")
    r1 = run_firewall(t1, u1, p1, pt1)
    assert r1.action == "EMERGENCY_REDIRECT"
    assert "Rule 1" in r1.rule_triggered
    print(f"  Rule 1 test passed: {r1.action}")

    # Test 2: Cardiac pattern + age 54 triggers Rule 3 (not Rule 1)
    syms2 = ["fatigue", "nausea", "shortness_of_breath"]
    nf2 = NormalizedFeatures(
        age=54, gender=0,
        symptom_vector=build_symptom_vector(syms2),
        symptom_names=syms2, duration_days=2,
        severity=0, comorbidity_flag=0,
        medication_flag=0, language="en",
    )
    t2 = TriageOutput(risk_level="monitor", confidence=0.65, normalized=nf2)
    p2 = detect_patterns(syms2)
    u2 = compute_uncertainty(nf2, p2)
    pt2 = make_patient(age=54, symptoms=syms2, duration=2)
    r2 = run_firewall(t2, u2, p2, pt2)
    assert r2.action == "CARDIAC_ESCALATION", f"Expected CARDIAC_ESCALATION, got {r2.action}"
    assert "Rule 3" in r2.rule_triggered, f"Wrong label: {r2.rule_triggered}"
    print(f"  Rule 3 test passed: {r2.action}, {r2.rule_triggered}")

    # Test 3: Clean input clears firewall
    syms3 = ["fever", "cough", "fatigue"]
    nf3 = NormalizedFeatures(
        age=30, gender=1,
        symptom_vector=build_symptom_vector(syms3),
        symptom_names=syms3, duration_days=3,
        severity=1, comorbidity_flag=0,
        medication_flag=0, language="en",
    )
    t3 = TriageOutput(risk_level="routine", confidence=0.85, normalized=nf3)
    p3 = detect_patterns(syms3)
    u3 = compute_uncertainty(nf3, p3)
    pt3 = make_patient(age=30, symptoms=syms3, duration=3)
    r3 = run_firewall(t3, u3, p3, pt3)
    assert r3.cleared == True
    assert r3.action == "PROCEED"
    print(f"  Rule 6 test passed: {r3.action}")

    print("safety_firewall: all tests passed")
