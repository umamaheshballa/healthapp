# triage.py
# MediWeave — ML Triage Engine
# Produces TriageOutput from NormalizedFeatures.
# Uses triage_model.pkl if available, otherwise rule-based fallback.

# TECHNOLOGY USED: GBM model (Gradient Boosted Machine)
# This file implements the Triage agent using a GBM model for risk stratification as primary, with rule-based fallback.
# See: Capstone Agent Table (Triage)

import os
import pickle
from shared_schema import (
    NormalizedFeatures, TriageOutput, build_feature_vector,
    ReasoningTrace,
)
from typing import Optional


MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "triage_model.pkl")


def _rule_based_triage(normalized: NormalizedFeatures) -> TriageOutput:
    """
    Deterministic rule-based triage when no ML model is available.
    Maps symptom patterns and severity to risk levels.
    """
    symptoms = set(normalized.symptom_names)
    severity = normalized.severity  # 0=low, 1=medium, 2=high

    # Emergency patterns
    emergency_patterns = [
        {"chest_pain", "shortness_of_breath"},
    ]
    for pattern in emergency_patterns:
        if pattern.issubset(symptoms):
            return TriageOutput(
                risk_level="emergency",
                confidence=0.90,
                normalized=normalized,
                reasoning=ReasoningTrace(
                    features_detected=list(symptoms),
                    rules_triggered=["R_EMERG_PATTERN"],
                    triage_reasoning=["Emergency symptom combination detected"],
                ),
            )

    # High severity override
    if severity == 2:
        return TriageOutput(
            risk_level="urgent",
            confidence=0.80,
            normalized=normalized,
            reasoning=ReasoningTrace(
                features_detected=list(symptoms),
                rules_triggered=["R_HIGH_SEVERITY"],
                triage_reasoning=["High severity reported by patient"],
            ),
        )

    # Monitor patterns
    monitor_symptoms = {"dizziness", "nausea", "vomiting", "fatigue"}
    if len(symptoms & monitor_symptoms) >= 2 or severity == 1:
        confidence = 0.70 if severity == 1 else 0.65
        return TriageOutput(
            risk_level="monitor",
            confidence=confidence,
            normalized=normalized,
            reasoning=ReasoningTrace(
                features_detected=list(symptoms),
                rules_triggered=["R_MONITOR_PATTERN"],
                triage_reasoning=["Moderate risk symptoms requiring monitoring"],
            ),
        )

    # Default: routine
    confidence = 0.85 if len(symptoms) >= 2 else 0.60
    return TriageOutput(
        risk_level="routine",
        confidence=confidence,
        normalized=normalized,
        reasoning=ReasoningTrace(
            features_detected=list(symptoms),
            rules_triggered=["R_ROUTINE"],
            triage_reasoning=["Low-risk symptom profile"],
        ),
    )


def run_triage(normalized: NormalizedFeatures) -> TriageOutput:
    """
    Main triage function. Uses ML model if available, otherwise
    falls back to deterministic rules.
    """
    # Try ML model first
    if os.path.exists(MODEL_PATH):
        try:
            with open(MODEL_PATH, "rb") as f:
                model = pickle.load(f)
            feature_vector = build_feature_vector(normalized)
            prediction = model.predict([feature_vector])[0]
            try:
                proba = model.predict_proba([feature_vector])[0]
                confidence = float(max(proba))
            except AttributeError:
                confidence = 0.70

            risk_map = {0: "routine", 1: "monitor", 2: "emergency"}
            risk_level = risk_map.get(int(prediction), "routine")

            return TriageOutput(
                risk_level=risk_level,
                confidence=round(confidence, 2),
                normalized=normalized,
                reasoning=ReasoningTrace(
                    features_detected=normalized.symptom_names,
                    rules_triggered=["ML_MODEL"],
                    ml_signal={"raw_prediction": float(prediction)},
                    triage_reasoning=[f"ML model prediction: {risk_level}"],
                ),
            )
        except Exception:
            pass  # Fall through to rule-based

    # Rule-based fallback
    return _rule_based_triage(normalized)


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import build_symptom_vector

    def _make_nf(symptoms, severity=0, age=35):
        return NormalizedFeatures(
            age=age, gender=0,
            symptom_vector=build_symptom_vector(symptoms),
            symptom_names=symptoms,
            duration_days=2, severity=severity,
            comorbidity_flag=0, medication_flag=0, language="en"
        )

    # Test 1: emergency
    nf1 = _make_nf(["chest_pain", "shortness_of_breath"])
    r1 = run_triage(nf1)
    assert r1.risk_level == "emergency", f"Expected emergency, got {r1.risk_level}"
    print(f"  ✅ Emergency: risk={r1.risk_level}, conf={r1.confidence}")

    # Test 2: routine
    nf2 = _make_nf(["fever", "cough"])
    r2 = run_triage(nf2)
    assert r2.risk_level == "routine", f"Expected routine, got {r2.risk_level}"
    print(f"  ✅ Routine: risk={r2.risk_level}, conf={r2.confidence}")

    # Test 3: monitor
    nf3 = _make_nf(["fatigue", "nausea", "shortness_of_breath"], severity=1)
    r3 = run_triage(nf3)
    assert r3.risk_level == "monitor", f"Expected monitor, got {r3.risk_level}"
    print(f"  ✅ Monitor: risk={r3.risk_level}, conf={r3.confidence}")

    print("\n✅ triage.py: all tests passed")
