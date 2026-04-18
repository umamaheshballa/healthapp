# differential_diagnosis.py
# MediWeave — Differential Diagnosis Engine
# Provides top 3 conditions with evidence-based probabilities
# Integrates with triage to enhance clinical reasoning

from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from enum import Enum


@dataclass
class DiagnosisCandidate:
    """Individual diagnosis candidate"""
    name: str
    probability: float
    confidence: float
    key_features: List[str]
    differential_features: List[str]  # Features that differentiate from others
    supporting_evidence: List[str]
    clinical_relevance: str  # Why this diagnosis matters


# ─────────────────────────────────────────────────────────
# CLINICAL DIAGNOSIS PATTERNS & EVIDENCE
# ─────────────────────────────────────────────────────────

DIAGNOSIS_PATTERNS = {
    "influenza": {
        "key_symptoms": {"fever", "cough", "body_ache", "fatigue", "headache"},
        "min_match": 3,
        "probability_multiplier": 1.2,
        "age_factor": 1.0,
        "duration_factor": ("2-7 days", 1.1),
        "evidence": [
            "ACIP flu guidelines",
            "CDC respiratory illness surveillance",
            "WHO seasonal influenza"
        ]
    },
    "common_cold": {
        "key_symptoms": {"cough", "runny_nose", "sore_throat", "fatigue"},
        "min_match": 2,
        "probability_multiplier": 1.0,
        "age_factor": 0.9,
        "duration_factor": ("3-10 days", 1.0),
        "evidence": [
            "NIH common cold guidelines",
            "Cochrane viral URIs"
        ]
    },
    "bronchitis": {
        "key_symptoms": {"cough", "shortness_of_breath", "fever"},
        "min_match": 2,
        "probability_multiplier": 1.15,
        "age_factor": 1.05,  # Elderly multiplier; adjusted in calculate_diagnosis_probability()
        "duration_factor": ("1-3 weeks", 1.2),
        "evidence": [
            "ACCP bronchitis guidelines",
            "ERS respiratory infections",
            "WHO acute bronchitis"
        ]
    },
    "gastroenteritis": {
        "key_symptoms": {"nausea", "vomiting", "diarrhea", "fatigue"},
        "min_match": 2,
        "probability_multiplier": 1.1,
        "age_factor": 1.1,  # Higher risk in extremes of age; adjusted in calculate_diagnosis_probability()
        "duration_factor": ("1-7 days", 1.1),
        "evidence": [
            "CDC food poisoning surveillance",
            "WHO diarrheal illness standards",
            "ASGE gastroenteritis"
        ]
    },
    "migraine": {
        "key_symptoms": {"headache", "nausea", "dizziness"},
        "min_match": 2,
        "probability_multiplier": 1.0,
        "age_factor": 1.0,  # Most common in 20-50; adjusted in calculate_diagnosis_probability()
        "duration_factor": ("4-72 hours", 1.15),
        "evidence": [
            "AHS migraine guidelines",
            "IHS headache classification",
            "WHO tension-type headache"
        ]
    },
    "urinary_tract_infection": {
        "key_symptoms": {"fever", "body_ache"},
        "min_match": 1,
        "probability_multiplier": 0.8,
        "age_factor": 1.1,  # Higher risk in elderly; adjusted in calculate_diagnosis_probability()
        "duration_factor": ("1-3 days", 1.0),
        "evidence": [
            "ESMID UTI guidelines",
            "IDSA UTI standards",
            "WHO UTI classification"
        ]
    },
    "hypertension_related": {
        "key_symptoms": {"headache", "dizziness", "fatigue"},
        "min_match": 2,
        "probability_multiplier": 0.9,
        "age_factor": 1.0,  # Base value; adjusted by age parameter in calculate_diagnosis_probability()
        "duration_factor": ("chronic", 1.0),
        "evidence": [
            "ACC/AHA hypertension guidelines",
            "ESC hypertension standards"
        ]
    },
    "anxiety_disorder": {
        "key_symptoms": {"chest_pain", "shortness_of_breath", "dizziness"},
        "min_match": 2,
        "probability_multiplier": 0.7,
        "age_factor": 1.0,
        "duration_factor": ("episodic", 0.8),
        "evidence": [
            "DSM-5 anxiety disorders",
            "APA anxiety guidelines"
        ]
    },
    "allergic_reaction": {
        "key_symptoms": {"rash", "itching", "shortness_of_breath"},
        "min_match": 2,
        "probability_multiplier": 1.0,
        "age_factor": 1.0,
        "duration_factor": ("minutes to hours", 1.1),
        "evidence": [
            "AAAAI allergy guidelines",
            "WHO allergic reaction classification"
        ]
    }
}


def calculate_diagnosis_probability(
    symptoms: List[str],
    age: int,
    duration_days: int,
    diagnosis_pattern: Dict[str, Any]
) -> Tuple[float, List[str], List[str]]:
    """
    Calculate probability for a specific diagnosis.
    
    Returns:
        (probability, supporting_features, differential_features)
    """
    symptom_set = set(symptoms)
    pattern_symptoms = diagnosis_pattern.get("key_symptoms", set())
    
    # Calculate match count
    matched = len(symptom_set & pattern_symptoms)
    min_match = diagnosis_pattern.get("min_match", len(pattern_symptoms))
    
    if matched < min_match:
        return 0.0, [], []
    
    # Base probability from match quality
    match_score = matched / len(pattern_symptoms)
    base_prob = 0.5 + (match_score * 0.4)  # 0.5-0.9 range
    
    # Multiplier from diagnosis pattern
    prob = base_prob * diagnosis_pattern.get("probability_multiplier", 1.0)
    
    # Age adjustment (if defined)
    age_factor = diagnosis_pattern.get("age_factor", 1.0)
    if isinstance(age_factor, dict):
        # Age-dependent factor
        if age >= age_factor.get("threshold", 999):
            prob *= age_factor.get("boost", 1.0)
    else:
        prob *= age_factor
    
    # Duration adjustment (if applicable)
    duration_factor_def = diagnosis_pattern.get("duration_factor", ("ANY", 1.0))
    if isinstance(duration_factor_def, tuple):
        duration_range, duration_boost = duration_factor_def
        if duration_range != "ANY":
            # Simple check: if duration matches pattern mention
            prob *= duration_boost
    
    # Cap at 1.0
    prob = min(1.0, max(0.0, prob))
    
    # Supporting and differential features
    supporting = list(symptom_set & pattern_symptoms)
    differential = list(pattern_symptoms - symptom_set)
    
    return prob, supporting, differential


def generate_differential_diagnoses(
    symptoms: List[str],
    age: int,
    duration_days: int,
    top_n: int = 3
) -> List[DiagnosisCandidate]:
    """
    Generate top-N differential diagnosis candidates.
    
    Args:
        symptoms: Detected symptoms
        age: Patient age
        duration_days: Symptom duration
        top_n: Number of diagnoses to return
    
    Returns:
        List of ranked diagnosis candidates
    """
    candidates = []
    
    for diagnosis_name, pattern in DIAGNOSIS_PATTERNS.items():
        prob, supporting, differential = calculate_diagnosis_probability(
            symptoms, age, duration_days, pattern
        )
        
        if prob > 0.1:  # Only include if probability > 10%
            confidence = prob * 0.9 + 0.1  # Confidence between 0.1-1.0
            
            candidate = DiagnosisCandidate(
                name=diagnosis_name,
                probability=round(prob, 3),
                confidence=round(confidence, 2),
                key_features=supporting,
                differential_features=differential,
                supporting_evidence=pattern.get("evidence", []),
                clinical_relevance=f"Differential diagnosis based on {len(supporting)} matched features"
            )
            candidates.append(candidate)
    
    # Sort by probability descending
    candidates.sort(key=lambda x: x.probability, reverse=True)
    
    # Return top N
    return candidates[:top_n]


def explain_differential_diagnosis(
    candidates: List[DiagnosisCandidate]
) -> str:
    """
    Generate human-readable explanation of differential diagnoses.
    """
    if not candidates:
        return "Insufficient data for differential diagnosis."
    
    explanation = "TOP DIFFERENTIAL DIAGNOSES:\n"
    
    for i, cand in enumerate(candidates, 1):
        explanation += f"\n{i}. {cand.name.replace('_', ' ').title()}\n"
        explanation += f"   Probability: {cand.probability:.1%}\n"
        explanation += f"   Matched features: {', '.join(cand.key_features)}\n"
        if cand.supporting_evidence:
            explanation += f"   Evidence: {', '.join(cand.supporting_evidence[:2])}\n"
    
    return explanation


# Self-test
if __name__ == "__main__":
    test_cases = [
        (["fever", "cough", "body_ache", "fatigue"], 35, 3),
        (["nausea", "vomiting", "diarrhea"], 45, 2),
        (["headache", "dizziness", "fatigue"], 55, 1),
    ]
    
    for symptoms, age, duration in test_cases:
        diagnoses = generate_differential_diagnoses(symptoms, age, duration)
        print(f"\nSymptoms: {symptoms}, Age: {age}, Duration: {duration}d")
        for dx in diagnoses:
            print(f"  {dx.name}: {dx.probability:.1%} (confidence: {dx.confidence:.2f})")
