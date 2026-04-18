# nlp_intake.py
# MediWeave — Enhanced NLP Intake Layer
# Handles semi-structured and natural language symptom descriptions
# Integrates with existing PatientInput processing pipeline

import re
from typing import List, Tuple, Dict, Any, Optional
from dataclasses import dataclass

@dataclass
class IntakeAnalysis:
    """Enhanced intake analysis with NLP features"""
    raw_text: str
    extracted_symptoms: List[str]
    severity_indicators: Dict[str, float]  # symptom -> severity confidence
    duration_extraction: Dict[str, Any]
    context_flags: Dict[str, bool]  # emergency signals, medication mentions, etc.
    confidence: float


# ─────────────────────────────────────────────────────────
# SYMPTOM VOCABULARY EXPANSION (NLP-friendly mappings)
# ─────────────────────────────────────────────────────────

NLP_SYMPTOM_KEYWORDS = {
    "fever": [
        "fever", "high fever", "temperature", "pyrexia", "feverish",
        "burning up", "sweating", "hot", "chills and fever"
    ],
    "cough": [
        "cough", "coughing", "dry cough", "wet cough", "productive cough",
        "hacky cough", "hacking", "bronchitis", "tussis"
    ],
    "headache": [
        "headache", "head pain", "migraine", "migrained", "pounding head",
        "tension headache", "throbbing head", "cephalgia", "cephalalgia"
    ],
    "fatigue": [
        "fatigue", "tired", "exhaustion", "weakness", "weak",
        "malaise", "general tiredness", "worn out", "lack of energy",
        "lethargic", "lethargy", "drained", "energy loss"
    ],
    "nausea": [
        "nausea", "nauseous", "sick stomach", "queasy", "upset stomach",
        "feeling sick", "feeling nauseous", "gag reflex"
    ],
    "vomiting": [
        "vomiting", "vomit", "throwing up", "puking", "regurgitation",
        "retching"
    ],
    "diarrhea": [
        "diarrhea", "loose stools", "loose motion", "loose bowels",
        "runny stool", "watery stool", "gastroenteritis"
    ],
    "chest_pain": [
        "chest pain", "chest discomfort", "chest tightness", "chest pressure",
        "angina", "heart pain", "palpitation", "chest ache", "heartburn",
        "sternum pain", "substernal pain"
    ],
    "shortness_of_breath": [
        "shortness of breath", "dyspnea", "dyspneic", "breathlessness",
        "difficulty breathing", "can't breathe", "labored breathing",
        "breathless", "out of breath", "struggling to breathe",
        "tachypnea", "rapid breathing"
    ],
    "dizziness": [
        "dizziness", "dizzy", "vertigo", "spinning", "lightheaded",
        "lightheadedness", "faint", "feeling faint", "woozy", "vertigo"
    ],
    "sore_throat": [
        "sore throat", "throat pain", "pharyngitis", "scratchy throat",
        "throat ache", "throat discomfort", "strep", "tonsillitis"
    ],
    "runny_nose": [
        "runny nose", "nasal congestion", "congestion", "stuffy nose",
        "nose running", "rhinitis", "rhinorrhoea", "nasal discharge"
    ],
    "body_ache": [
        "body ache", "body aches", "muscle ache", "muscle pain",
        "myalgia", "joint pain", "joint ache", "aching joints",
        "muscle soreness", "general aching"
    ],
    "rash": [
        "rash", "skin rash", "eruption", "hives", "urticaria",
        "skin eruption", "itchy rash", "red rash", "skin irritation"
    ],
    "loss_of_smell": [
        "loss of smell", "anosmia", "no smell", "can't smell",
        "loss of taste", "can't taste", "ageusia", "loss of taste and smell"
    ]
}

# Severity signal keywords
SEVERITY_INDICATORS = {
    "high": [
        "severe", "terrible", "unbearable", "excruciating", "worst",
        "critical", "extreme", "intense", "very bad", "really bad"
    ],
    "medium": [
        "moderate", "quite bad", "concerning", "notable", "significant",
        "bothering", "uncomfortable"
    ],
    "low": [
        "mild", "slight", "minor", "little", "barely", "insignificant",
        "manageable", "tolerable", "barely noticeable"
    ]
}

# Emergency signal keywords
EMERGENCY_SIGNALS = [
    "chest pain", "chest pressure", "chest tightness",
    "shortness of breath", "can't breathe", "difficulty breathing",
    "severe chest pain", "severe headache", "loss of consciousness",
    "unconscious", "fainting", "unable to move", "paralysis",
    "severe bleeding", "heavy bleeding", "can't stop bleeding",
    "choking", "throat closing", "suicidal", "hurting myself"
]

# Duration extraction patterns
DURATION_PATTERNS = [
    (r"(\d+)\s*(?:hour|hr|hrs)", lambda m: {"value": int(m.group(1)), "unit": "hours"}),
    (r"(\d+)\s*(?:day|days|d)", lambda m: {"value": int(m.group(1)), "unit": "days"}),
    (r"(\d+)\s*(?:week|weeks|w)", lambda m: {"value": int(m.group(1)), "unit": "weeks"}),
    (r"(\d+)\s*(?:month|months|m)", lambda m: {"value": int(m.group(1)), "unit": "months"}),
]

# Context keywords
CONTEXT_KEYWORDS = {
    "medication": ["medicine", "medication", "taking", "on", "prescribed", "antibiotic", "tablet", "pill"],
    "comorbidity": ["diabetes", "heart", "blood pressure", "asthma", "chronic", "condition"],
    "allergies": ["allergy", "allergic", "reaction", "anaphylaxis"],
    "recent_travel": ["travel", "visited", "came from", "returned from"],
    "contact": ["exposure", "contact", "meeting", "around someone"],
}


def extract_symptoms_from_text(text: str) -> Tuple[List[str], Dict[str, float]]:
    """
    Extract symptoms from natural language text with confidence scores.
    Returns: (symptom_list, confidence_dict)
    """
    text_lower = text.lower()
    extracted = []
    confidence_map = {}
    
    for symptom, keywords in NLP_SYMPTOM_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                extracted.append(symptom)
                # Confidence based on keyword specificity (exact match gets higher score)
                confidence = 0.95 if keyword == symptom else 0.85
                confidence_map[symptom] = max(confidence_map.get(symptom, 0), confidence)
                break
    
    # Deduplicate
    extracted = list(dict.fromkeys(extracted))
    
    return extracted, confidence_map


def extract_severity(text: str) -> float:
    """
    Extract severity from text. Returns normalized score 0-1.
    """
    text_lower = text.lower()
    
    # Check high severity
    for keyword in SEVERITY_INDICATORS["high"]:
        if keyword in text_lower:
            return 0.9
    
    # Check medium severity
    for keyword in SEVERITY_INDICATORS["medium"]:
        if keyword in text_lower:
            return 0.6
    
    # Check low severity
    for keyword in SEVERITY_INDICATORS["low"]:
        if keyword in text_lower:
            return 0.3
    
    # Default: medium
    return 0.5


def extract_duration(text: str) -> Optional[Dict[str, Any]]:
    """
    Extract symptom duration from text.
    Returns: {"value": int, "unit": str} or None
    """
    text_lower = text.lower()
    
    for pattern, parse_func in DURATION_PATTERNS:
        match = re.search(pattern, text_lower)
        if match:
            return parse_func(match)
    
    return None


def detect_emergency_signals(text: str) -> Tuple[bool, List[str]]:
    """
    Detect emergency keywords in patient description.
    Returns: (is_emergency, matched_signals)
    """
    text_lower = text.lower()
    matched = []
    
    for signal in EMERGENCY_SIGNALS:
        if signal in text_lower:
            matched.append(signal)
    
    return len(matched) > 0, matched


def analyze_intake(raw_text: str) -> IntakeAnalysis:
    """
    Comprehensive NLP analysis of patient intake text.
    """
    symptoms, severity_conf = extract_symptoms_from_text(raw_text)
    severity = extract_severity(raw_text)
    duration = extract_duration(raw_text)
    is_emergency, emergency_signals = detect_emergency_signals(raw_text)
    
    # Build context flags
    text_lower = raw_text.lower()
    context_flags = {}
    for context_type, keywords in CONTEXT_KEYWORDS.items():
        context_flags[context_type] = any(kw in text_lower for kw in keywords)
    context_flags["emergency_detected"] = is_emergency
    
    # Overall confidence based on extraction success
    base_confidence = 0.8 if len(symptoms) > 0 else 0.3
    if duration:
        base_confidence = min(0.95, base_confidence + 0.1)
    
    return IntakeAnalysis(
        raw_text=raw_text,
        extracted_symptoms=symptoms,
        severity_indicators=severity_conf,
        duration_extraction=duration,
        context_flags=context_flags,
        confidence=base_confidence,
    )


# Self-test
if __name__ == "__main__":
    test_texts = [
        "I've been having severe chest pain and difficulty breathing for 3 days",
        "mild headache and sore throat for a week, taking aspirin",
        "feeling very tired and weak, have diabetes, may have fever",
    ]
    
    for text in test_texts:
        analysis = analyze_intake(text)
        print(f"\nInput: {text}")
        print(f"Symptoms: {analysis.extracted_symptoms}")
        print(f"Emergency: {analysis.context_flags['emergency_detected']}")
        print(f"Duration: {analysis.duration_extraction}")
        print(f"Confidence: {analysis.confidence:.2f}")
