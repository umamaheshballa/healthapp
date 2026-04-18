# explainability_engine.py
# MediWeave — Explainability & Transparency Layer
# Shows feature contributions, rule triggers, and reasoning
# Provides transparent audit trail for clinical review

from dataclasses import dataclass, field
from typing import List, Dict, Any, Tuple
from datetime import datetime


@dataclass
class FeatureContribution:
    """Individual feature's contribution to risk"""
    feature_name: str
    feature_value: Any
    contribution_score: float  # -1.0 to +1.0 (negative = protective, positive = risk)
    reasoning: str
    evidence_weight: float  # 0-1 confidence in contribution


@dataclass
class RuleTrigger:
    """Triggered safety or triage rule"""
    rule_id: str
    rule_name: str
    triggered: bool
    condition: str
    impact: str  # How this affects final decision
    suggested_action: str
    severity: str  # "critical", "high", "moderate", "info"


@dataclass
class ExplainabilityTrace:
    """Complete explainability audit trail"""
    patient_id: str = ""
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Feature analysis
    feature_contributions: List[FeatureContribution] = field(default_factory=list)
    top_risk_features: List[str] = field(default_factory=list)
    top_protective_features: List[str] = field(default_factory=list)
    
    # Rule analysis
    rules_triggered: List[RuleTrigger] = field(default_factory=list)
    rules_not_triggered: List[RuleTrigger] = field(default_factory=list)
    
    # Decision gates
    decision_gates: Dict[str, Any] = field(default_factory=dict)
    
    # Confidence & uncertainty
    overall_confidence: float = 0.0
    uncertainty_factors: List[str] = field(default_factory=list)
    missing_information: List[str] = field(default_factory=list)
    
    # Alternative paths
    alternative_decisions: List[Tuple[str, float]] = field(default_factory=list)
    
    # Audit metadata
    model_version: str = "2.0"
    feature_set_version: str = "1.0"


def analyze_feature_contributions(
    symptoms: List[str],
    age: int,
    severity: float,
    triage_risk_level: str
) -> List[FeatureContribution]:
    """
    Analyze individual feature contributions to risk.
    
    Returns:
        List of features with contribution analysis
    """
    contributions = []
    
    # High-risk symptoms contribute positively
    high_risk_symptoms = {
        "chest_pain": (0.9, "Acute cardiac indicator"),
        "shortness_of_breath": (0.85, "Respiratory or cardiac emergency"),
        "severe_headache": (0.8, "Neurological indicator"),
    }
    
    for symptom in symptoms:
        if symptom in high_risk_symptoms:
            score, reasoning = high_risk_symptoms[symptom]
            contributions.append(FeatureContribution(
                feature_name=f"symptom:{symptom}",
                feature_value=symptom,
                contribution_score=score,
                reasoning=reasoning,
                evidence_weight=0.95
            ))
    
    # Protective symptoms (reduce risk)
    protective_symptoms = {
        "mild_symptoms": (-0.3, "Low severity reported"),
        "gradual_onset": (-0.2, "Chronic rather than acute"),
    }
    
    # Age factor
    if age > 70:
        contributions.append(FeatureContribution(
            feature_name="age",
            feature_value=age,
            contribution_score=0.3,
            reasoning="Age >70 increases risk of serious conditions",
            evidence_weight=0.9
        ))
    elif age < 5:
        contributions.append(FeatureContribution(
            feature_name="age",
            feature_value=age,
            contribution_score=0.25,
            reasoning="Pediatric patient with limited physiologic reserve",
            evidence_weight=0.85
        ))
    
    # Severity factor
    if severity > 0.7:
        contributions.append(FeatureContribution(
            feature_name="reported_severity",
            feature_value=severity,
            contribution_score=0.4,
            reasoning="High severity strongly indicates significant pathology",
            evidence_weight=0.8
        ))
    
    # Sort by absolute contribution
    contributions.sort(key=lambda x: abs(x.contribution_score), reverse=True)
    
    return contributions


def identify_triggered_rules(
    patterns_detected: List[str],
    risk_level: str,
    uncertainty_score: float,
    red_flags: bool
) -> Tuple[List[RuleTrigger], List[RuleTrigger]]:
    """
    Identify which safety and triage rules were triggered.
    
    Returns:
        (triggered_rules, not_triggered_rules)
    """
    triggered = []
    not_triggered = []
    
    # Define all potential rules
    all_rules = [
        {
            "id": "R_EMERG_001",
            "name": "Emergency Override",
            "condition": "risk_level == emergency",
            "impact": "Immediate escalation to emergency protocols",
            "severity": "critical"
        },
        {
            "id": "R_CARDIAC_001",
            "name": "Silent Cardiac Risk",
            "condition": "atypical_cardiac_silent in patterns AND age >= 45",
            "impact": "ECG and cardiology consultation required",
            "severity": "high"
        },
        {
            "id": "R_PATTERN_001",
            "name": "Red Flag Pattern Detection",
            "condition": "red_flags == True AND confidence > 0.8",
            "impact": "Expedited physician review",
            "severity": "high"
        },
        {
            "id": "R_UNCERTAINTY_001",
            "name": "High Uncertainty Gate",
            "condition": "uncertainty_score > 0.5",
            "impact": "Request additional information",
            "severity": "moderate"
        },
        {
            "id": "R_DATA_001",
            "name": "Insufficient Data",
            "condition": "missing_key_features == True",
            "impact": "Generate targeted follow-up questions",
            "severity": "moderate"
        },
    ]
    
    # Evaluate each rule
    for rule in all_rules:
        is_triggered = False
        
        if "emergency" in rule["id"]:
            is_triggered = risk_level == "emergency"
        elif "cardiac" in rule["id"]:
            is_triggered = "atypical_cardiac_silent" in patterns_detected
        elif "pattern" in rule["id"]:
            is_triggered = red_flags
        elif "uncertainty" in rule["id"]:
            is_triggered = uncertainty_score > 0.5
        
        trigger_obj = RuleTrigger(
            rule_id=rule["id"],
            rule_name=rule["name"],
            triggered=is_triggered,
            condition=rule["condition"],
            impact=rule["impact"],
            suggested_action="Review and document in clinical record",
            severity=rule["severity"]
        )
        
        if is_triggered:
            triggered.append(trigger_obj)
        else:
            not_triggered.append(trigger_obj)
    
    return triggered, not_triggered


def generate_explainability_narrative(trace: ExplainabilityTrace) -> str:
    """
    Generate human-readable explainability narrative.
    """
    narrative = f"""
╔══════════════════════════════════════════════════════════════════
║ MEDIWEAVE EXPLAINABILITY REPORT
║ Generated: {trace.timestamp}
╚══════════════════════════════════════════════════════════════════

1. FEATURE CONTRIBUTION ANALYSIS
─────────────────────────────────────────────────────────────────

TOP RISK-INCREASING FEATURES:
"""
    
    for i, contrib in enumerate(trace.feature_contributions[:5], 1):
        narrative += f"\n  {i}. {contrib.feature_name} → {contrib.contribution_score:+.2f}\n"
        narrative += f"     Reasoning: {contrib.reasoning}\n"
        narrative += f"     Confidence: {contrib.evidence_weight:.0%}\n"
    
    narrative += f"\n\n2. DECISION GATES & RULES\n" \
                 f"─────────────────────────────────────────────────────────────────\n"
    
    for rule in trace.rules_triggered:
        narrative += f"\n  ✓ TRIGGERED: {rule.rule_name}\n"
        narrative += f"    Condition: {rule.condition}\n"
        narrative += f"    Impact: {rule.impact}\n"
    
    narrative += f"\n\n3. CONFIDENCE & UNCERTAINTY\n" \
                 f"─────────────────────────────────────────────────────────────────\n"
    narrative += f"  Overall Confidence: {trace.overall_confidence:.0%}\n"
    
    if trace.missing_information:
        narrative += f"\n  Missing Information:\n"
        for item in trace.missing_information:
            narrative += f"    • {item}\n"
    
    if trace.uncertainty_factors:
        narrative += f"\n  Uncertainty Factors:\n"
        for factor in trace.uncertainty_factors:
            narrative += f"    • {factor}\n"
    
    if trace.alternative_decisions:
        narrative += f"\n\n4. ALTERNATIVE DECISIONS\n" \
                     f"─────────────────────────────────────────────────────────────────\n"
        for alt_decision, alt_prob in trace.alternative_decisions:
            narrative += f"  • {alt_decision}: {alt_prob:.1%}\n"
    
    narrative += f"\n\n5. AUDIT TRAIL\n" \
                 f"─────────────────────────────────────────────────────────────────\n"
    narrative += f"  Model Version: {trace.model_version}\n"
    narrative += f"  Feature Set: {trace.feature_set_version}\n"
    narrative += f"  Timestamp: {trace.timestamp}\n"
    
    narrative += f"\n╚══════════════════════════════════════════════════════════════════\n"
    
    return narrative


def create_full_explainability_trace(
    symptoms: List[str],
    age: int,
    severity: float,
    triage_risk_level: str,
    patterns_detected: List[str],
    uncertainty_score: float,
    red_flags: bool,
    missing_data: List[str] = None
) -> ExplainabilityTrace:
    """
    Create comprehensive explainability trace.
    """
    if missing_data is None:
        missing_data = []
    
    # Analyze features
    features = analyze_feature_contributions(symptoms, age, severity, triage_risk_level)
    
    # Identify rules
    triggered, not_triggered = identify_triggered_rules(
        patterns_detected, triage_risk_level, uncertainty_score, red_flags
    )
    
    # Build trace
    trace = ExplainabilityTrace(
        feature_contributions=features,
        top_risk_features=[f.feature_name for f in features if f.contribution_score > 0.5],
        top_protective_features=[f.feature_name for f in features if f.contribution_score < -0.2],
        rules_triggered=triggered,
        rules_not_triggered=not_triggered,
        overall_confidence=1.0 - uncertainty_score,
        uncertainty_factors=[
            "Limited symptom count" if len(symptoms) < 2 else None,
            "Conflicting indicators" if len(triggered) > 0 and uncertainty_score > 0.6 else None,
        ],
        missing_information=missing_data,
        alternative_decisions=[
            ("urgent" if triage_risk_level != "urgent" else "emergency", uncertainty_score * 0.3),
            ("monitor" if triage_risk_level != "monitor" else "routine", uncertainty_score * 0.2),
        ]
    )
    
    # Filter out None values
    trace.uncertainty_factors = [f for f in trace.uncertainty_factors if f is not None]
    
    return trace


# Self-test
if __name__ == "__main__":
    trace = create_full_explainability_trace(
        symptoms=["chest_pain", "shortness_of_breath"],
        age=54,
        severity=0.8,
        triage_risk_level="emergency",
        patterns_detected=["cardio_respiratory_overlap"],
        uncertainty_score=0.3,
        red_flags=True,
        missing_data=["cardiac_history", "medication_list"]
    )
    
    narrative = generate_explainability_narrative(trace)
    print(narrative)
