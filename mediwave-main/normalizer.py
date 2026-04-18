# AGENT SPECIFICATION:
# Agent: Normalization
# Role: Map free text to structured clinical form
# LLM?: Yes
# Model: Nova Lite
# Key Output: symptom_objects[]
# MediWeave — Input Normalizer
# Converts raw PatientInput into ML-ready NormalizedFeatures.

from shared_schema import (
    PatientInput, NormalizedFeatures,
    GENDER_ENCODING, SEVERITY_ENCODING,
    SYMPTOM_LIST, build_symptom_vector,
)
from typing import List

# ─────────────────────────────────────────────────────────
# AMBIGUOUS MAPPINGS — maps vague/medical terms to
# canonical SYMPTOM_LIST entries
# ─────────────────────────────────────────────────────────

AMBIGUOUS_MAPPINGS = {
    "general_malaise":        "fatigue",
    "vague_chest_discomfort": "chest_pain",
    "chest_discomfort":       "chest_pain",
    "mild_dyspnea":           "shortness_of_breath",
    "dyspnea":                "shortness_of_breath",
    "breathlessness":         "shortness_of_breath",
    "poor_sleep":             "fatigue",
    "tiredness":              "fatigue",
    "weakness":               "fatigue",
    "myalgia":                "body_ache",
    "muscle_ache":            "body_ache",
    "rhinorrhoea":            "runny_nose",
    "anosmia":                "loss_of_smell",
    "loss_of_taste":          "loss_of_smell",
    "pyrexia":                "fever",
    "high_temperature":       "fever",
    "cephalalgia":            "headache",
    "migraine":               "headache",
    "loose_stools":           "diarrhea",
    "loose_motions":          "diarrhea",
    "upset_stomach":          "nausea",
    "vertigo":                "dizziness",
    "lightheadedness":        "dizziness",
    "palpitation":            "chest_pain",
    "chest_tightness":        "chest_pain",
    "scratchy_throat":        "sore_throat",
    "throat_pain":            "sore_throat",
    "skin_eruption":          "rash",
    "hives":                  "rash",
}


def _guard_phantom_symptoms(
    original_symptoms: list,
    mapped_symptoms: list,
    mappings: dict,
) -> list:
    """
    Ensures every output symptom is traceable to an input symptom.
    Prevents phantom symptoms from appearing in the output.
    """
    from shared_schema import SYMPTOM_LIST
    valid = []
    for mapped in mapped_symptoms:
        if mapped not in SYMPTOM_LIST:
            continue
        for original in original_symptoms:
            cleaned = original.strip().lower().replace(" ", "_")
            expected = mappings.get(cleaned, cleaned)
            if mapped == expected or mapped == cleaned:
                valid.append(mapped)
                break
    return list(dict.fromkeys(valid))


def normalize_input(patient: PatientInput) -> NormalizedFeatures:
    """
    Converts PatientInput into NormalizedFeatures.
    Applies ambiguous mapping, deduplication, and encoding.
    """
    # Step 1: Map ambiguous symptoms to canonical names
    mapped_symptoms: List[str] = []
    for symptom in patient.symptoms:
        cleaned = symptom.strip().lower().replace(" ", "_")
        mapped = AMBIGUOUS_MAPPINGS.get(cleaned, cleaned)
        mapped_symptoms.append(mapped)

    # Step 2: Filter to only valid SYMPTOM_LIST entries and deduplicate
    valid_symptoms = list(dict.fromkeys(
        s for s in mapped_symptoms if s in SYMPTOM_LIST
    ))

    # Step 3: Guard against phantom symptoms
    valid_symptoms = _guard_phantom_symptoms(
        patient.symptoms, valid_symptoms, AMBIGUOUS_MAPPINGS
    )

    # Step 4: Build binary symptom vector
    symptom_vector = build_symptom_vector(valid_symptoms)

    # Step 5: Encode categorical fields
    gender_encoded = GENDER_ENCODING.get(patient.gender, 2)
    severity_encoded = SEVERITY_ENCODING.get(patient.severity, 0)

    # Step 6: Flags
    comorbidity_flag = 1 if patient.existing_conditions else 0
    medication_flag = 1 if patient.medications else 0

    return NormalizedFeatures(
        age=patient.age,
        gender=gender_encoded,
        symptom_vector=symptom_vector,
        symptom_names=valid_symptoms,
        duration_days=patient.duration_days,
        severity=severity_encoded,
        comorbidity_flag=comorbidity_flag,
        medication_flag=medication_flag,
        language=patient.language,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Test 1: basic normalization
    p1 = PatientInput(
        age=30, gender="male",
        symptoms=["fever", "cough", "fatigue"],
        duration_days=2, severity="low"
    )
    r1 = normalize_input(p1)
    assert r1.symptom_names == ["fever", "cough", "fatigue"]
    assert r1.gender == 0
    assert r1.severity == 0
    assert len(r1.symptom_vector) == 15
    print(f"  Test 1: basic normalization passed")

    # Test 2: ambiguous mapping (vague_chest_discomfort → chest_pain)
    p2 = PatientInput(
        age=52, gender="male",
        symptoms=["general_malaise", "vague_chest_discomfort", "mild_dyspnea"],
        duration_days=0, severity="low"
    )
    r2 = normalize_input(p2)
    assert "fatigue" in r2.symptom_names, f"Expected fatigue, got {r2.symptom_names}"
    assert "chest_pain" in r2.symptom_names, f"Expected chest_pain, got {r2.symptom_names}"
    assert "shortness_of_breath" in r2.symptom_names
    assert "nausea" not in r2.symptom_names, f"Phantom nausea: {r2.symptom_names}"
    print(f"  Test 2: ambiguous mapping passed: {r2.symptom_names}")

    # Test 3: deduplication
    p3 = PatientInput(
        age=40, gender="female",
        symptoms=["tiredness", "fatigue", "poor_sleep"],
        duration_days=1, severity="medium"
    )
    r3 = normalize_input(p3)
    assert r3.symptom_names.count("fatigue") == 1
    print(f"  Test 3: deduplication passed")

    # Test 4: nausea appears only when user provides it
    p4 = PatientInput(
        age=30, gender="female",
        symptoms=["fever", "nausea", "vomiting"],
        duration_days=1, severity="medium"
    )
    r4 = normalize_input(p4)
    assert "nausea" in r4.symptom_names, f"nausea missing: {r4.symptom_names}"
    print(f"  Test 4: explicit nausea passed: {r4.symptom_names}")

    # Test 5: no phantom symptoms
    p5 = PatientInput(
        age=54, gender="male",
        symptoms=["general_malaise", "vague_chest_discomfort",
                  "mild_dyspnea", "fatigue"],
        duration_days=2, severity="low"
    )
    r5 = normalize_input(p5)
    assert "nausea" not in r5.symptom_names, f"Phantom nausea: {r5.symptom_names}"
    assert "fatigue" in r5.symptom_names
    assert "chest_pain" in r5.symptom_names
    assert "shortness_of_breath" in r5.symptom_names
    print(f"  Test 5: no phantom symptoms passed: {r5.symptom_names}")

    print("\nnormalizer.py: all tests passed")

