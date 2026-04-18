# AGENT SPECIFICATION:
# Agent: Safety & Conflict
# Role: Check interactions, contradictions
# LLM?: Optional
# Model: Nova Lite (explanation)
# Key Output: warning[], resolution

# safety_conflict_engine.py
# MediWeave — Enhanced Safety & Conflict Detection
# Multi-level risk grading, drug interactions, herb-drug conflicts
# Patient-specific validation with comorbidities and medications

from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from enum import Enum


class RiskGrade(str, Enum):
    """Multi-level risk grading system"""
    CRITICAL = "critical"  # Immediate intervention required
    HIGH = "high"          # Significant risk - physician review needed
    MODERATE = "moderate"  # Monitor required
    LOW = "low"            # Routine care
    ROUTINE = "routine"    # Standard management


@dataclass
class ConflictAlert:
    """Drug or herb-drug conflict alert"""
    conflict_type: str  # "drug-drug", "drug-herb", "drug-food", "drug-condition"
    severity: str       # "critical", "high", "moderate", "low"
    drug1: str
    drug2: str
    interaction: str
    recommendation: str
    source: str        # Guidelines source (FDA, WHO, etc.)


@dataclass
class SafetyVerdict:
    """Overall safety assessment"""
    risk_grade: RiskGrade
    conflicts: List[ConflictAlert]
    comorbidity_flags: List[str]
    medication_warnings: List[str]
    age_related_warnings: List[str]
    allergy_warnings: List[str]
    recommendation: str
    requires_physician_review: bool


# ─────────────────────────────────────────────────────────
# DRUG INTERACTION DATABASE
# ─────────────────────────────────────────────────────────

DRUG_INTERACTIONS = {
    ("aspirin", "ibuprofen"): {
        "severity": "high",
        "interaction": "Increased bleeding risk and GI ulceration",
        "recommendation": "Use one NSAID only; consider gastroprotection",
        "source": "FDA drug interaction guidelines"
    },
    ("metformin", "alcohol"): {
        "severity": "moderate",
        "interaction": "Increased risk of lactic acidosis",
        "recommendation": "Limit alcohol consumption; monitor glucose",
        "source": "APA diabetes guidelines"
    },
    ("warfarin", "aspirin"): {
        "severity": "critical",
        "interaction": "Significantly increased bleeding risk",
        "recommendation": "CONTRAINDICATED; use alternative anticoagulation",
        "source": "FDA warning"
    },
    ("lisinopril", "potassium_supplement"): {
        "severity": "high",
        "interaction": "Hyperkalemia risk",
        "recommendation": "Monitor potassium levels; adjust dose as needed",
        "source": "ACC/AHA guidelines"
    },
}

HERB_DRUG_INTERACTIONS = {
    ("ginkgo_biloba", "warfarin"): {
        "severity": "high",
        "interaction": "Increased anticoagulant effect",
        "recommendation": "Avoid combination; monitor INR if continued",
        "source": "NIH herbal database"
    },
    ("st_johns_wort", "ssri"): {
        "severity": "high",
        "interaction": "Serotonin syndrome risk",
        "recommendation": "Avoid; use alternative herbal support",
        "source": "FDA warning"
    },
    ("turmeric_curcumin", "anticoagulants"): {
        "severity": "moderate",
        "interaction": "Mild anticoagulant potentiation",
        "recommendation": "Monitor bleeding; adjust warfarin INR",
        "source": "Ayurvedic-Western medicine interaction guide"
    },
    ("ashwagandha", "thyroid_medications"): {
        "severity": "moderate",
        "interaction": "May affect thyroid function",
        "recommendation": "Monitor TSH levels; separate dosing",
        "source": "Ayurvedic medicine safety database"
    },
}

# Comorbidity risk modifiers
COMORBIDITY_RISK_MODIFIERS = {
    "diabetes": {
        "risk_increment": 0.2,
        "additional_checks": ["glucose_control", "kidney_function"],
        "warning": "Glucose monitoring required; adjust medication doses"
    },
    "hypertension": {
        "risk_increment": 0.15,
        "additional_checks": ["blood_pressure", "kidney_function"],
        "warning": "Blood pressure monitoring required"
    },
    "heart_disease": {
        "risk_increment": 0.3,
        "additional_checks": ["ecg", "troponin", "cardiac_imaging"],
        "warning": "Cardiology consultation strongly recommended"
    },
    "kidney_disease": {
        "risk_increment": 0.25,
        "additional_checks": ["creatinine", "egfr", "urinalysis"],
        "warning": "Renal dosing adjustments required"
    },
    "liver_disease": {
        "risk_increment": 0.25,
        "additional_checks": ["liver_function", "bilirubin", "albumin"],
        "warning": "Hepatic dosing adjustments required"
    },
}

# Age-related risk modifiers
AGE_RISK_MODIFIERS = {
    "pediatric": {"age_range": (0, 5), "risk_increment": 0.25},
    "child": {"age_range": (6, 12), "risk_increment": 0.15},
    "elderly": {"age_range": (65, 999), "risk_increment": 0.2},
    "very_elderly": {"age_range": (80, 999), "risk_increment": 0.3},
}

# Contraindicated conditions
CONTRAINDICATIONS = {
    "pregnancy": {
        "avoid_drugs": ["warfarin", "ace_inhibitors", "nsaids_3rd_trimester"],
        "severity": "critical",
        "warning": "Teratogenic risk — consult OB/GYN"
    },
    "breastfeeding": {
        "avoid_drugs": ["warfarin", "methotrexate", "radioactive_iodine"],
        "severity": "high",
        "warning": "Infant exposure risk — review compatibility"
    },
    "severe_allergy": {
        "avoid_drugs": [],  # Dynamically populated
        "severity": "critical",
        "warning": "Anaphylaxis risk — carry epinephrine"
    },
}


def detect_drug_interactions(
    medications: List[str]
) -> List[ConflictAlert]:
    """
    Screen for drug-drug interactions.
    """
    conflicts = []
    med_lower = [m.lower().replace(" ", "_") for m in medications]
    
    # Check all pairs
    for i, drug1 in enumerate(med_lower):
        for drug2 in med_lower[i+1:]:
            # Normalize order for lookup
            pair = tuple(sorted([drug1, drug2]))
            
            if pair in DRUG_INTERACTIONS:
                interaction_data = DRUG_INTERACTIONS[pair]
                conflicts.append(ConflictAlert(
                    conflict_type="drug-drug",
                    severity=interaction_data["severity"],
                    drug1=drug1,
                    drug2=drug2,
                    interaction=interaction_data["interaction"],
                    recommendation=interaction_data["recommendation"],
                    source=interaction_data["source"]
                ))
    
    return conflicts


def detect_herb_drug_interactions(
    medications: List[str],
    supplements: List[str]
) -> List[ConflictAlert]:
    """
    Screen for herb-drug interactions.
    """
    conflicts = []
    med_lower = [m.lower().replace(" ", "_") for m in medications]
    supp_lower = [s.lower().replace(" ", "_") for s in supplements]
    
    # Check herb-drug pairs
    for herb in supp_lower:
        for drug in med_lower:
            pair = (herb, drug)
            if pair in HERB_DRUG_INTERACTIONS:
                interaction_data = HERB_DRUG_INTERACTIONS[pair]
                conflicts.append(ConflictAlert(
                    conflict_type="drug-herb",
                    severity=interaction_data["severity"],
                    drug1=drug,
                    drug2=herb,
                    interaction=interaction_data["interaction"],
                    recommendation=interaction_data["recommendation"],
                    source=interaction_data["source"]
                ))
    
    return conflicts


def assess_comorbidity_impact(
    comorbidities: List[str]
) -> Tuple[float, List[str]]:
    """
    Calculate comorbidity risk increment.
    
    Returns:
        (total_risk_increment, warnings)
    """
    risk_increment = 0.0
    warnings = []
    
    for condition in comorbidities:
        condition_lower = condition.lower().replace(" ", "_")
        if condition_lower in COMORBIDITY_RISK_MODIFIERS:
            data = COMORBIDITY_RISK_MODIFIERS[condition_lower]
            risk_increment += data["risk_increment"]
            warnings.append(data["warning"])
    
    return min(0.5, risk_increment), warnings  # Cap at 0.5


def assess_age_risk(age: int) -> Tuple[float, str]:
    """
    Calculate age-related risk.
    
    Returns:
        (risk_increment, age_category)
    """
    for category, data in AGE_RISK_MODIFIERS.items():
        min_age, max_age = data["age_range"]
        if min_age <= age <= max_age:
            return data["risk_increment"], category
    
    return 0.0, "adult"


def run_comprehensive_safety_check(
    symptoms: List[str],
    medications: List[str] = None,
    supplements: List[str] = None,
    comorbidities: List[str] = None,
    allergies: List[str] = None,
    age: int = 40,
    pregnancy: bool = False,
) -> SafetyVerdict:
    """
    Comprehensive multi-level safety verification.
    """
    if medications is None:
        medications = []
    if supplements is None:
        supplements = []
    if comorbidities is None:
        comorbidities = []
    if allergies is None:
        allergies = []
    
    # Detect all conflicts
    drug_conflicts = detect_drug_interactions(medications)
    herb_conflicts = detect_herb_drug_interactions(medications, supplements)
    all_conflicts = drug_conflicts + herb_conflicts
    
    # Assess comorbidity impact
    comorbidity_risk, comorbidity_warnings = assess_comorbidity_impact(comorbidities)
    
    # Assess age impact
    age_risk, age_category = assess_age_risk(age)
    
    # Pregnancy check
    pregnancy_warnings = []
    if pregnancy:
        pregnancy_warnings.append("PREGNANCY STATUS: Teratogenic risk assessment required")
    
    # Allergy-related checks
    allergy_warnings = []
    if allergies:
        allergy_warnings.append(f"Known allergies: {', '.join(allergies)}")
    
    # Calculate overall risk grade
    base_risk = 0.0
    
    # Increment from conflicts
    if drug_conflicts:
        critical_count = sum(1 for c in drug_conflicts if c.severity == "critical")
        high_count = sum(1 for c in drug_conflicts if c.severity == "high")
        base_risk += (critical_count * 0.4) + (high_count * 0.2)
    
    if herb_conflicts:
        base_risk += sum(0.15 for c in herb_conflicts if c.severity in ["high", "critical"])
    
    # Add comorbidity and age risks
    total_risk = base_risk + comorbidity_risk + age_risk
    total_risk = min(1.0, total_risk)  # Cap at 1.0
    
    # Determine risk grade
    if total_risk >= 0.8 or any(c.severity == "critical" for c in all_conflicts):
        risk_grade = RiskGrade.CRITICAL
        requires_review = True
    elif total_risk >= 0.6 or any(c.severity == "high" for c in all_conflicts):
        risk_grade = RiskGrade.HIGH
        requires_review = True
    elif total_risk >= 0.4:
        risk_grade = RiskGrade.MODERATE
        requires_review = False
    elif total_risk >= 0.2:
        risk_grade = RiskGrade.LOW
        requires_review = False
    else:
        risk_grade = RiskGrade.ROUTINE
        requires_review = False
    
    # Generate recommendation
    recommendation_parts = []
    if requires_review:
        recommendation_parts.append("PHYSICIAN REVIEW REQUIRED")
    if all_conflicts:
        recommendation_parts.append(f"Address {len(all_conflicts)} medication interactions")
    if comorbidities:
        recommendation_parts.append(f"Monitor {len(comorbidities)} comorbidities")
    
    recommendation = "; ".join(recommendation_parts) if recommendation_parts else "Standard care appropriate"
    
    return SafetyVerdict(
        risk_grade=risk_grade,
        conflicts=all_conflicts,
        comorbidity_flags=comorbidity_warnings,
        medication_warnings=[],
        age_related_warnings=[f"Age category: {age_category}, risk increment: +{age_risk:.0%}"],
        allergy_warnings=allergy_warnings + pregnancy_warnings,
        recommendation=recommendation,
        requires_physician_review=requires_review
    )


# Self-test
if __name__ == "__main__":
    verdict = run_comprehensive_safety_check(
        symptoms=["chest_pain", "shortness_of_breath"],
        medications=["warfarin", "aspirin"],
        supplements=["ginkgo_biloba"],
        comorbidities=["heart_disease", "kidney_disease"],
        age=72
    )
    
    print(f"Risk Grade: {verdict.risk_grade}")
    print(f"Physician Review: {verdict.requires_physician_review}")
    print(f"Conflicts found: {len(verdict.conflicts)}")
    for conflict in verdict.conflicts:
        print(f"  - {conflict.drug1} + {conflict.drug2}: {conflict.severity}")
