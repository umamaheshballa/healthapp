# pre_triage_escalation.py
# MediWeave — Pre-Triage Emergency Detection
# Rapid emergency signal detection for fast-track escalation
# Runs before full triage if emergency signals present

from typing import List, Dict, Any, Tuple
from dataclasses import dataclass
from enum import Enum


class EscalationLevel(str, Enum):
    """Pre-triage escalation levels"""
    CRITICAL = "critical"  # Immediate 911/ambulance
    URGENT = "urgent"      # Fast-track to ER
    HIGH = "high"          # Expedited assessment
    NORMAL = "normal"      # Regular pipeline


@dataclass
class EscalationResult:
    """Pre-triage escalation decision"""
    level: EscalationLevel
    triggered_rules: List[str]
    reasoning: str
    recommended_action: str
    confidence: float


# ─────────────────────────────────────────────────────────
# CRITICAL SYMPTOM PATTERNS
# ─────────────────────────────────────────────────────────

CRITICAL_PATTERNS = [
    {
        "name": "acute_mi",
        "symptoms": {"chest_pain", "shortness_of_breath"},
        "min_symptoms": 2,
        "age_factor": ("40+", 1.0),  # Higher risk 40+
        "rule_name": "R_CRITICAL_ACUTE_MI"
    },
    {
        "name": "stroke_tia",
        "symptoms": {"headache", "dizziness", "weakness"},
        "min_symptoms": 2,
        "age_factor": ("55+", 0.8),
        "rule_name": "R_CRITICAL_STROKE"
    },
    {
        "name": "severe_respiratory",
        "symptoms": {"shortness_of_breath", "cough"},
        "min_symptoms": 2,
        "age_factor": ("ANY", 0.9),
        "rule_name": "R_CRITICAL_RESPIRATORY"
    },
    {
        "name": "anaphylaxis",
        "symptoms": {"chest_pain", "shortness_of_breath", "dizziness", "rash"},
        "min_symptoms": 2,
        "age_factor": ("ANY", 1.0),
        "rule_name": "R_CRITICAL_ANAPHYLAXIS"
    },
]

URGENT_PATTERNS = [
    {
        "name": "acute_abdomen",
        "symptoms": {"nausea", "vomiting", "body_ache"},
        "min_symptoms": 2,
        "rule_name": "R_URGENT_ACUTE_ABDOMEN"
    },
    {
        "name": "severe_infection",
        "symptoms": {"fever", "cough", "body_ache"},
        "min_symptoms": 3,
        "rule_name": "R_URGENT_INFECTION"
    },
    {
        "name": "severe_dehydration",
        "symptoms": {"dizziness", "nausea", "vomiting"},
        "min_symptoms": 3,
        "rule_name": "R_URGENT_DEHYDRATION"
    },
]

HIGH_RISK_PATTERNS = [
    {
        "name": "moderate_respiratory",
        "symptoms": {"cough", "shortness_of_breath"},
        "min_symptoms": 2,
        "rule_name": "R_HIGH_MODERATE_RESPIRATORY"
    },
    {
        "name": "fever_with_severe_headache",
        "symptoms": {"fever", "headache"},
        "min_symptoms": 2,
        "severity_threshold": 0.8,
        "rule_name": "R_HIGH_FEVER_HEADACHE"
    },
]


def evaluate_pattern_match(
    symptom_set: set,
    pattern: Dict[str, Any],
    age: int
) -> Tuple[bool, float]:
    """
    Evaluate if symptoms match a pattern.
    Returns: (matches, confidence_score)
    """
    pattern_symptoms = pattern.get("symptoms", set())
    min_required = pattern.get("min_symptoms", len(pattern_symptoms))
    
    matched_count = len(symptom_set & pattern_symptoms)
    
    if matched_count >= min_required:
        # Calculate confidence based on match quality
        confidence = matched_count / len(pattern_symptoms)
        
        # Age factor adjustment
        age_factor_str, age_boost = pattern.get("age_factor", ("ANY", 0.0))
        if age_factor_str != "ANY":
            age_threshold = int(age_factor_str.split("+")[0])
            if age >= age_threshold:
                confidence = min(1.0, confidence + age_boost)
        
        return True, confidence
    
    return False, 0.0


def run_early_escalation(
    symptoms: List[str],
    age: int,
    reported_severity: float = 0.5,
) -> EscalationResult:
    """
    Rapid pre-triage escalation assessment.
    
    Args:
        symptoms: List of detected symptoms
        age: Patient age
        reported_severity: Severity score 0-1
    
    Returns:
        EscalationResult with level and reasoning
    """
    symptom_set = set(symptoms)
    triggered_rules = []
    confidences = []
    
    # Check CRITICAL patterns
    for pattern in CRITICAL_PATTERNS:
        matches, conf = evaluate_pattern_match(symptom_set, pattern, age)
        if matches:
            triggered_rules.append(pattern["rule_name"])
            confidences.append(conf)
            
            return EscalationResult(
                level=EscalationLevel.CRITICAL,
                triggered_rules=triggered_rules,
                reasoning=f"Critical pattern '{pattern['name']}' detected: {symptoms}",
                recommended_action="CALL 911 — Ambulance dispatch required",
                confidence=max(confidences)
            )
    
    # Check URGENT patterns
    for pattern in URGENT_PATTERNS:
        matches, conf = evaluate_pattern_match(symptom_set, pattern, age)
        if matches:
            triggered_rules.append(pattern["rule_name"])
            confidences.append(conf)
            
            return EscalationResult(
                level=EscalationLevel.URGENT,
                triggered_rules=triggered_rules,
                reasoning=f"Urgent pattern '{pattern['name']}' detected: {symptoms}",
                recommended_action="Fast-track to emergency department",
                confidence=max(confidences)
            )
    
    # Check HIGH RISK patterns
    for pattern in HIGH_RISK_PATTERNS:
        matches, conf = evaluate_pattern_match(symptom_set, pattern, age)
        
        # Additional severity check for some patterns
        if matches:
            severity_threshold = pattern.get("severity_threshold", 0.0)
            if reported_severity >= severity_threshold:
                triggered_rules.append(pattern["rule_name"])
                confidences.append(conf)
                
                return EscalationResult(
                    level=EscalationLevel.HIGH,
                    triggered_rules=triggered_rules,
                    reasoning=f"High-risk pattern '{pattern['name']}' with severity {reported_severity:.1f}",
                    recommended_action="Expedited assessment — prioritize in queue",
                    confidence=max(confidences)
                )
    
    # Normal pipeline
    return EscalationResult(
        level=EscalationLevel.NORMAL,
        triggered_rules=["R_NORMAL_PIPELINE"],
        reasoning="No critical escalation signals detected",
        recommended_action="Proceed with standard pipeline",
        confidence=0.9
    )


# Self-test
if __name__ == "__main__":
    test_cases = [
        (["chest_pain", "shortness_of_breath"], 45, 0.8),  # Should be CRITICAL
        (["fever", "cough", "body_ache"], 60, 0.9),        # Should be URGENT
        (["cough", "shortness_of_breath"], 35, 0.6),       # Should be HIGH
        (["headache", "fatigue"], 30, 0.3),                # Should be NORMAL
    ]
    
    for symptoms, age, severity in test_cases:
        result = run_early_escalation(symptoms, age, severity)
        print(f"\nSymptoms: {symptoms}, Age: {age}, Severity: {severity:.1f}")
        print(f"Escalation Level: {result.level}")
        print(f"Reasoning: {result.reasoning}")
        print(f"Confidence: {result.confidence:.2f}")
