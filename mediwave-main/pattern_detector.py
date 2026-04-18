# pattern_detector.py
# MediWeave — Clinical Pattern Detection Engine
# Detects known symptom patterns and assigns severity weights.

from shared_schema import PatternResult, DetectedPattern
from typing import List


# ─────────────────────────────────────────────────────────
# PATTERN DICTIONARY — 7 clinical patterns
# Each: required symptoms (set), weight (0.0-1.0), note
# ─────────────────────────────────────────────────────────

PATTERNS = {
    "cardio_respiratory_overlap": {
        "required": {"chest_pain", "shortness_of_breath"},
        "weight": 0.90,
        "note": (
            "Possible cardiac or pulmonary emergency. "
            "Rule out MI and PE immediately."
        ),
    },
    "atypical_cardiac_silent": {
        "required": {"fatigue", "nausea", "shortness_of_breath"},
        "weight": 0.85,
        "note": (
            "Silent MI risk common in elderly patients and women. "
            "Symptoms frequently minimized. ECG required."
        ),
    },
    "neurological_alert": {
        "required": {"headache", "dizziness", "vomiting"},
        "weight": 0.80,
        "note": (
            "Neurological red flag. Rule out raised "
            "intracranial pressure."
        ),
    },
    "covid_profile": {
        "required": {"fever", "cough", "loss_of_smell"},
        "weight": 0.70,
        "note": "Classic COVID-19 triad. Recommend antigen test.",
    },
    "gastroenteritis_acute": {
        "required": {"nausea", "vomiting", "diarrhea"},
        "weight": 0.50,
        "note": "Acute gastroenteritis. Monitor for dehydration.",
    },
    "viral_respiratory": {
        "required": {"fever", "cough", "runny_nose"},
        "weight": 0.50,
        "note": (
            "Likely viral URTI. Monitor for "
            "bacterial superinfection."
        ),
    },
    "classic_flu": {
        "required": {"fever", "body_ache", "fatigue"},
        "weight": 0.50,
        "note": "Influenza-like illness. Rest, hydration, antipyretics.",
    },
}


def detect_patterns(symptom_names: List[str]) -> PatternResult:
    """
    Detects clinical patterns from a list of symptom names.
    Returns matched patterns sorted by severity weight (descending).
    """
    active = set(symptom_names)
    matched: List[DetectedPattern] = []

    for name, cfg in PATTERNS.items():
        if cfg["required"].issubset(active):
            matched.append(DetectedPattern(
                name=name,
                matched_symptoms=sorted(cfg["required"]),
                severity_weight=cfg["weight"],
                clinical_note=cfg["note"],
            ))

    # Sort by severity_weight descending (stable — deterministic)
    matched.sort(key=lambda p: p.severity_weight, reverse=True)

    highest_severity_weight = matched[0].severity_weight if matched else 0.0
    dominant_pattern = matched[0].name if matched else None
    has_red_flag = any(p.severity_weight >= 0.80 for p in matched)

    return PatternResult(
        patterns=matched,
        highest_severity_weight=highest_severity_weight,
        dominant_pattern=dominant_pattern,
        has_red_flag=has_red_flag,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    r1 = detect_patterns(["fever", "cough", "loss_of_smell"])
    assert r1.dominant_pattern == "covid_profile"
    assert r1.has_red_flag == False

    r2 = detect_patterns(["fatigue", "nausea", "shortness_of_breath"])
    assert r2.dominant_pattern == "atypical_cardiac_silent"
    assert r2.has_red_flag == True

    r3 = detect_patterns(["fever", "headache"])
    assert r3.dominant_pattern is None
    assert r3.has_red_flag == False

    r4 = detect_patterns(["chest_pain", "shortness_of_breath"])
    assert r4.highest_severity_weight == 0.90

    print("pattern_detector: all tests passed")
