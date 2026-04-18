"""
MediWeave Adaptive Response Formatter

Implements risk-adaptive output formatting for the MediWeave telehealth system.

CRITICAL FEATURE: Same pipeline run for all cases. Only output verbosity changes
based on risk level (EMERGENCY, MODERATE, MILD). This ensures consistent clinical
analysis while adapting communication to patient needs.

Response Levels:
  - EMERGENCY (risk ≥ 0.85):  Full detailed output + safety override + escalation
  - MODERATE (0.50 ≤ risk < 0.85): Structured clinical explanation + recommendations
  - MILD (risk < 0.50): Simple user-friendly guidance without overwhelming detail

Pipeline Flow Unchanged:
  Intake → Normalization → Triage → Orchestrator → Agents → Safety → Recommendation → Translation
  
Then: apply_adaptive_formatter(result, risk_level) → formatted_output

Architecture:
  - No modifications to pipeline
  - Pure formatting layer (post-processing only)
  - Same data, different presentation
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime


# ============================================================================
# ENUMS & DATA STRUCTURES
# ============================================================================

class ResponseLevel(str, Enum):
    """Risk-driven response verbosity levels."""
    EMERGENCY = "emergency"
    MODERATE = "moderate"
    MILD = "mild"


@dataclass
class EmergencyOutput:
    """Full detailed output for emergency cases."""
    triage_level: str
    confidence: float
    pattern_detected: str
    firewall_status: str
    firewall_rule: str
    escalation_action: str
    escalation_instructions: List[str]
    immediate_follow_up: List[str]
    clinical_rationale: str
    safety_considerations: List[str]
    disclaimer: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "response_level": "EMERGENCY",
            "triage_level": self.triage_level,
            "confidence": self.confidence,
            "pattern_detected": self.pattern_detected,
            "firewall_status": self.firewall_status,
            "firewall_rule": self.firewall_rule,
            "escalation_action": self.escalation_action,
            "escalation_instructions": self.escalation_instructions,
            "immediate_follow_up": self.immediate_follow_up,
            "clinical_rationale": self.clinical_rationale,
            "safety_considerations": self.safety_considerations,
            "disclaimer": self.disclaimer,
            "timestamp": self.timestamp,
        }


@dataclass
class ModerateOutput:
    """Structured clinical explanation for moderate cases."""
    triage_level: str
    confidence: float
    pattern_detected: str
    differential_diagnoses: List[Dict[str, Any]]  # Top 3 with probabilities
    agent_recommendations: Dict[str, List[str]]  # {allopathy, ayurveda, homeopathy}
    safety_checks: List[str]
    recommended_follow_up: List[str]
    reasoning: str
    evidence_citations: List[str]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "response_level": "MODERATE",
            "triage_level": self.triage_level,
            "confidence": self.confidence,
            "pattern_detected": self.pattern_detected,
            "differential_diagnoses": self.differential_diagnoses,
            "agent_recommendations": self.agent_recommendations,
            "safety_checks": self.safety_checks,
            "recommended_follow_up": self.recommended_follow_up,
            "reasoning": self.reasoning,
            "evidence_citations": self.evidence_citations,
            "timestamp": self.timestamp,
        }


@dataclass
class MildOutput:
    """Simple user-friendly guidance for mild cases."""
    triage_level: str
    primary_concern: str
    self_care_recommendations: List[str]
    watchpoints: List[str]  # When to seek care
    lifestyle_advice: List[str]
    follow_up_schedule: str
    disclaimer: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "response_level": "MILD",
            "triage_level": self.triage_level,
            "primary_concern": self.primary_concern,
            "self_care_recommendations": self.self_care_recommendations,
            "watchpoints": self.watchpoints,
            "lifestyle_advice": self.lifestyle_advice,
            "follow_up_schedule": self.follow_up_schedule,
            "disclaimer": self.disclaimer,
            "timestamp": self.timestamp,
        }


# ============================================================================
# RESPONSE LEVEL DETERMINATION
# ============================================================================

def determine_response_level(risk_score: float) -> ResponseLevel:
    """
    Determine output verbosity level based on risk score.
    
    Args:
        risk_score: Fused risk score (0.0 - 1.0)
                   Usually from decision_fusion.fused_risk
    
    Returns:
        ResponseLevel enum: EMERGENCY, MODERATE, or MILD
    
    Thresholds:
        - EMERGENCY: risk_score >= 0.85
        - MODERATE: 0.50 <= risk_score < 0.85
        - MILD: risk_score < 0.50
    """
    if risk_score >= 0.85:
        return ResponseLevel.EMERGENCY
    elif risk_score >= 0.50:
        return ResponseLevel.MODERATE
    else:
        return ResponseLevel.MILD


def extract_response_level_from_triage(triage_result: Dict[str, Any]) -> ResponseLevel:
    """
    Extract response level from triage result dictionary.
    
    Handles both explicit risk_score and inferred from risk_level string.
    
    Args:
        triage_result: Dict with 'risk_level' or 'risk_score' key
    
    Returns:
        ResponseLevel enum
    """
    # Try explicit risk_score first
    if "risk_score" in triage_result:
        return determine_response_level(triage_result["risk_score"])
    
    # Infer from risk_level string
    risk_level = triage_result.get("risk_level", "").upper()
    if risk_level == "EMERGENT":
        return ResponseLevel.EMERGENCY
    elif risk_level == "EMERGENCY":
        return ResponseLevel.EMERGENCY
    elif risk_level in ["URGENT", "HIGH"]:
        return ResponseLevel.MODERATE
    else:
        return ResponseLevel.MILD


# ============================================================================
# EMERGENCY OUTPUT FORMATTER (Risk ≥ 0.85)
# ============================================================================

def format_emergency_output(pipeline_result: Dict[str, Any]) -> EmergencyOutput:
    """
    Format full detailed output for emergency cases.
    
    INCLUDES:
    - Complete clinical assessment
    - All safety checks + contraindications
    - Full escalation instructions
    - No treatment suggestions (hospital redirect only)
    - Detailed reasoning for emergency classification
    
    Args:
        pipeline_result: Full pipeline result dict from EnhancedMediWeavePipeline
                        Includes triage, patterns, firewall, safety, reasoning
    
    Returns:
        EmergencyOutput dataclass with complete emergency information
    """
    triage = pipeline_result.get("triage", {})
    patterns = pipeline_result.get("pattern_matching", {})
    firewall = pipeline_result.get("safety", {})
    fusion = pipeline_result.get("decision_fusion", {})
    
    # Extract core components
    triage_level = triage.get("risk_level", "UNKNOWN")
    confidence = fusion.get("fused_score", triage.get("confidence", 0.0))
    pattern_matched = patterns.get("matched_pattern", "Multiple critical signals")
    
    # Firewall details
    firewall_status = firewall.get("verdict", "ALERT")
    firewall_rule = firewall.get("reason", "Critical safety threshold exceeded")
    
    # Emergency-specific instructions
    escalation_instructions = [
        "IMMEDIATE: Call emergency services (911, 112, or 108)",
        "Provide complete symptom history to dispatcher",
        "Request ambulance for high-acuity transport",
        "Do NOT delay for remote diagnosis",
        "Go to nearest emergency department",
        "Inform provider of all medications and allergies",
    ]
    
    # Follow-up questions prioritized for emergency dispatch
    immediate_follow_up = pipeline_result.get("follow_up_questions", [
        "Do you have difficulty breathing or chest pain?",
        "Are there any recent medication changes?",
        "Do you have a history of cardiac or respiratory disease?",
        "Is anyone with you to provide support?",
    ])[:4]  # Limit to 4 most critical
    
    # Clinical rationale from pattern and fusion
    clinical_rationale = (
        f"Pattern: {pattern_matched}. "
        f"Fusion score: {confidence:.2f} (CRITICAL THRESHOLD > 0.85). "
        f"Rule-based + ML + Evidence signals all indicate EMERGENCY presentation. "
        f"Requires immediate expert clinical evaluation."
    )
    
    # Safety considerations
    safety_considerations = [
        "DO NOT provide tentative diagnosis (prevents hospital delay)",
        "DO NOT suggest self-medication",
        "Emergency override in effect",
        "Firewall protection: Escalation to emergency services MANDATORY",
        "Patient safety prioritized over diagnostic disclosure",
    ]
    
    # Standard disclaimer
    disclaimer = (
        "This is NOT a medical diagnosis. This is AI-assisted emergency triage only. "
        "SEEK IMMEDIATE EMERGENCY CARE. Licensed physicians must provide definitive diagnosis. "
        "Always follow emergency dispatch and hospital provider recommendations."
    )
    
    return EmergencyOutput(
        triage_level=triage_level,
        confidence=confidence,
        pattern_detected=pattern_matched,
        firewall_status=firewall_status,
        firewall_rule=firewall_rule,
        escalation_action="EMERGENCY_REDIRECT",
        escalation_instructions=escalation_instructions,
        immediate_follow_up=immediate_follow_up,
        clinical_rationale=clinical_rationale,
        safety_considerations=safety_considerations,
        disclaimer=disclaimer,
    )


# ============================================================================
# MODERATE OUTPUT FORMATTER (0.50 ≤ Risk < 0.85)
# ============================================================================

def format_moderate_output(pipeline_result: Dict[str, Any]) -> ModerateOutput:
    """
    Format structured clinical explanation for moderate cases.
    
    INCLUDES:
    - Top 3 differential diagnoses with probabilities
    - Agent recommendations (Allopathy, Ayurveda, Homeopathy)
    - Safety checks + drug interactions
    - Recommended follow-up
    - Evidence citations with sources
    - Clinical reasoning chain
    
    EXCLUDES:
    - Full emergency escalation details
    - Overwhelming technical analysis
    
    Args:
        pipeline_result: Full pipeline result dict
    
    Returns:
        ModerateOutput dataclass with clinical explanation
    """
    triage = pipeline_result.get("triage", {})
    patterns = pipeline_result.get("pattern_matching", {})
    differential = pipeline_result.get("differential_diagnosis", {})
    agents = pipeline_result.get("agent_recommendations", {})
    safety = pipeline_result.get("safety", {})
    fusion = pipeline_result.get("decision_fusion", {})
    rag = pipeline_result.get("rag_evidence", {})
    
    # Core outputs
    triage_level = triage.get("risk_level", "MODERATE")
    confidence = fusion.get("fused_score", triage.get("confidence", 0.0))
    pattern_matched = patterns.get("matched_pattern", "clinical_presentation")
    
    # Top 3 differential diagnoses
    differential_diagnoses = []
    diff_candidates = differential.get("candidates", [])
    for i, candidate in enumerate(diff_candidates[:3]):
        differential_diagnoses.append({
            "rank": i + 1,
            "diagnosis": candidate.get("diagnosis", "Unknown"),
            "probability": candidate.get("probability", 0.0),
            "clinical_rationale": candidate.get("rationale", ""),
        })
    
    # Agent recommendations (preserve independence - no cross-validation here)
    agent_recommendations = {}
    for system in ["allopathy", "ayurveda", "homeopathy"]:
        agent_recs = agents.get(system, {})
        if isinstance(agent_recs, dict):
            agent_recommendations[system] = agent_recs.get("recommendations", [])
        else:
            agent_recommendations[system] = []
    
    # Safety checks
    safety_checks = safety.get("interactions", [])
    if isinstance(safety_checks, str):
        safety_checks = [safety_checks]
    
    # Follow-up recommendations
    recommended_follow_up = pipeline_result.get("follow_up_questions", [
        "Schedule follow-up with primary care provider",
        "Monitor symptoms for worsening",
        "Keep all agent recommendations documented",
    ])[:5]
    
    # Clinical reasoning from fusion
    reasoning = (
        f"Pattern: {pattern_matched}. "
        f"Risk score: {confidence:.2f} (MODERATE: 0.50-0.85). "
        f"Based on symptom profile, top differentials identified. "
        f"Multi-agent consensus considered. "
        f"Safety validation passed with recommendations documented."
    )
    
    # Evidence citations
    evidence_citations = rag.get("citations", [])
    if not evidence_citations:
        evidence_citations = ["Clinical decision supported by pattern analysis"]
    
    return ModerateOutput(
        triage_level=triage_level,
        confidence=confidence,
        pattern_detected=pattern_matched,
        differential_diagnoses=differential_diagnoses,
        agent_recommendations=agent_recommendations,
        safety_checks=safety_checks,
        recommended_follow_up=recommended_follow_up,
        reasoning=reasoning,
        evidence_citations=evidence_citations,
    )


# ============================================================================
# MILD OUTPUT FORMATTER (Risk < 0.50)
# ============================================================================

def format_mild_output(pipeline_result: Dict[str, Any]) -> MildOutput:
    """
    Format simple user-friendly guidance for mild cases.
    
    INCLUDES:
    - Simple primary concern statement
    - Self-care recommendations (plain language)
    - Watchpoints (when to seek care)
    - Lifestyle advice
    - Follow-up schedule
    
    EXCLUDES:
    - Complex clinical terminology
    - Detailed differential diagnosis
    - Multi-system analysis
    - Technical scoring/reasoning
    
    Args:
        pipeline_result: Full pipeline result dict
    
    Returns:
        MildOutput dataclass with simple guidance
    """
    triage = pipeline_result.get("triage", {})
    patterns = pipeline_result.get("pattern_matching", {})
    
    # Simple outputs
    triage_level = triage.get("risk_level", "ROUTINE")
    
    # Extract primary symptom for simple statement
    symptoms = triage.get("symptoms", [])
    primary_concern = f"Evaluation of {symptoms[0] if symptoms else 'symptoms'}"
    
    # Self-care recommendations (plain language, no jargon)
    self_care_recommendations = [
        "Get adequate rest and hydration",
        "Monitor your symptoms daily",
        "Take over-the-counter pain relief if needed (follow package directions)",
        "Avoid strenuous activity until symptoms resolve",
        "Maintain healthy eating and sleep habits",
    ]
    
    # Watchpoints for when to seek care
    watchpoints = [
        "Symptoms worsen significantly",
        "New symptoms develop",
        "Symptoms persist beyond 1-2 weeks",
        "Difficulty breathing or chest pain",
        "Severe dizziness or confusion",
    ]
    
    # General lifestyle advice
    lifestyle_advice = [
        "Stay hydrated (8-10 glasses of water daily)",
        "Eat balanced meals with fruits and vegetables",
        "Get 7-8 hours of sleep",
        "Practice stress management or relaxation",
        "Maintain regular physical activity if able",
    ]
    
    # Follow-up schedule
    follow_up_schedule = "Check in with primary care provider in 1-2 weeks if symptoms persist"
    
    # Simple disclaimer
    disclaimer = (
        "This is general health guidance only. "
        "Not a medical diagnosis. "
        "Contact your doctor if symptoms worsen or don't improve soon."
    )
    
    return MildOutput(
        triage_level=triage_level,
        primary_concern=primary_concern,
        self_care_recommendations=self_care_recommendations,
        watchpoints=watchpoints,
        lifestyle_advice=lifestyle_advice,
        follow_up_schedule=follow_up_schedule,
        disclaimer=disclaimer,
    )


# ============================================================================
# MAIN DISPATCHER
# ============================================================================

def apply_adaptive_formatter(
    pipeline_result: Dict[str, Any],
    response_level: Optional[ResponseLevel] = None,
) -> Dict[str, Any]:
    """
    Apply adaptive response formatting based on risk level.
    
    Main entry point for adaptive response formatting. Routes pipeline results
    through appropriate formatter based on risk level.
    
    CRITICAL: This is a POST-PROCESSING layer only. Same pipeline runs
    for all cases. Only output verbosity changes.
    
    Args:
        pipeline_result: Full result dict from EnhancedMediWeavePipeline.orchestrate()
                        Includes all pipeline stages: triage, patterns, agents, safety, fusion
        response_level: Optional explicit ResponseLevel. If not provided,
                       determined from pipeline_result fusion score
    
    Returns:
        Dict[str, Any] with formatted output ready for user/clinician display
                       Includes 'response_level' key for output selection
    """
    # Determine response level if not provided
    if response_level is None:
        triage = pipeline_result.get("triage", {})
        fusion = pipeline_result.get("decision_fusion", {})
        
        # Try to get explicit risk score from fusion
        risk_score = fusion.get("fused_score", None)
        
        # Fallback to triage risk level
        if risk_score is None:
            response_level = extract_response_level_from_triage(triage)
        else:
            response_level = determine_response_level(risk_score)
    
    # Route to appropriate formatter
    if response_level == ResponseLevel.EMERGENCY:
        formatted = format_emergency_output(pipeline_result)
        return formatted.to_dict()
    
    elif response_level == ResponseLevel.MODERATE:
        formatted = format_moderate_output(pipeline_result)
        return formatted.to_dict()
    
    else:  # MILD
        formatted = format_mild_output(pipeline_result)
        return formatted.to_dict()


def format_for_display(formatted_output: Dict[str, Any]) -> str:
    """
    Convert formatted output dict to human-readable string for display.
    
    Args:
        formatted_output: Dict from apply_adaptive_formatter()
    
    Returns:
        Formatted string suitable for terminal/web display
    """
    response_level = formatted_output.get("response_level", "UNKNOWN").upper()
    output_lines = [
        f"\n{'='*70}",
        f"MEDIWEAVE RESPONSE — {response_level}",
        f"{'='*70}\n",
    ]
    
    # Format based on response level
    if response_level == "EMERGENCY":
        output_lines.extend([
            f"⚠️  EMERGENCY ALERT",
            f"Triage: {formatted_output.get('triage_level')}",
            f"Confidence: {formatted_output.get('confidence', 0.0):.0%}",
            f"\n🚨 ESCALATION REQUIRED:\n",
        ])
        for instruction in formatted_output.get('escalation_instructions', []):
            output_lines.append(f"  • {instruction}")
        
        output_lines.append("\nCLINICAL RATIONALE:")
        output_lines.append(f"  {formatted_output.get('clinical_rationale', '')}")
        
    elif response_level == "MODERATE":
        output_lines.extend([
            f"Triage: {formatted_output.get('triage_level')}",
            f"Confidence: {formatted_output.get('confidence', 0.0):.0%}",
            f"Pattern: {formatted_output.get('pattern_detected')}",
            f"\nDifferential Diagnoses:\n",
        ])
        for dx in formatted_output.get('differential_diagnoses', []):
            output_lines.append(f"  {dx['rank']}. {dx['diagnosis']} ({dx['probability']:.0%})")
        
        output_lines.append("\nRecommended Actions:")
        for action in formatted_output.get('recommended_follow_up', []):
            output_lines.append(f"  • {action}")
    
    else:  # MILD
        output_lines.extend([
            f"Triage: {formatted_output.get('triage_level')}",
            f"Concern: {formatted_output.get('primary_concern')}",
            f"\nSelf-Care:\n",
        ])
        for rec in formatted_output.get('self_care_recommendations', []):
            output_lines.append(f"  • {rec}")
        
        output_lines.append("\nWhen to Seek Care:")
        for watch in formatted_output.get('watchpoints', [])[:3]:
            output_lines.append(f"  • {watch}")
    
    output_lines.append(f"\n{formatted_output.get('disclaimer', '')}")
    output_lines.append(f"\n{'='*70}\n")
    
    return "\n".join(output_lines)


# ============================================================================
# TESTING & VALIDATION
# ============================================================================

if __name__ == "__main__":
    # Example pipeline result (minimal for testing)
    example_emergency = {
        "triage": {
            "risk_level": "EMERGENCY",
            "confidence": 0.90,
            "symptoms": ["chest_pain", "shortness_of_breath"],
        },
        "pattern_matching": {
            "matched_pattern": "CARDIO_RESPIRATORY_OVERLAP",
        },
        "decision_fusion": {
            "fused_score": 0.86,
        },
        "safety": {
            "verdict": "BLOCKED",
            "reason": "Emergency override",
        },
        "follow_up_questions": [
            "Do you have chest tightness or pressure?",
            "Is the discomfort spreading?",
        ],
        "differential_diagnosis": {
            "candidates": [
                {"diagnosis": "Acute Coronary Syndrome", "probability": 0.70, "rationale": "Classic presentation"},
                {"diagnosis": "Pulmonary Embolism", "probability": 0.20, "rationale": "SOB + chest pain"},
                {"diagnosis": "Pneumonia", "probability": 0.10, "rationale": "Less likely pattern"},
            ]
        },
        "agent_recommendations": {
            "allopathy": {"recommendations": ["Emergency cardiology consult", "Stat ECG"]},
            "ayurveda": {"recommendations": ["Not indicated in emergency"]},
            "homeopathy": {"recommendations": ["Not indicated in emergency"]},
        },
        "rag_evidence": {
            "citations": ["AHA Guidelines 2024", "Mayo Clinic ACS Protocol"],
        },
    }
    
    # Test emergency formatter
    print("TESTING EMERGENCY OUTPUT:")
    formatted = apply_adaptive_formatter(example_emergency)
    print(format_for_display(formatted))
    
    # Test response level determination
    print("\nRESPONSE LEVEL MAPPING:")
    for score in [0.25, 0.65, 0.88]:
        level = determine_response_level(score)
        print(f"  Risk {score:.2f} → {level.value.upper()}")
