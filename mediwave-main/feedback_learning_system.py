# feedback_learning_system.py
# MediWeave — Feedback Collection & Learning System
# Stores pipeline outputs, clinician corrections, audit logging
# Enables future model retraining and performance monitoring

import json
import os
from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import List, Dict, Any, Optional
from pathlib import Path


@dataclass
class ClinicalFeedback:
    """Clinician feedback on a pipeline case"""
    case_id: str
    timestamp: str
    clinician_id: str
    
    # Original pipeline output
    original_triage_risk: str
    original_diagnosis: str
    original_recommendations: List[str]
    
    # Clinician's assessment
    actual_diagnosis: str
    clinician_confidence: float  # 0-1
    
    # Corrections - all booleans (non-defaults) come first
    triage_adjusted: bool
    diagnosis_adjusted: bool
    recommendations_adjusted: bool
    
    # Optional corrections - these have defaults and come after
    triage_new_level: Optional[str] = None
    diagnosis_new: Optional[str] = None
    recommendations_new: Optional[List[str]] = None
    
    # Free-form feedback with defaults
    clinical_notes: str = ""
    learning_points: List[str] = field(default_factory=list)
    
    # Outcome tracking with defaults
    patient_outcome_known: bool = False
    patient_outcome: Optional[str] = None  # "improved", "stable", "worsened", "hospitalized"
    outcome_timestamp: Optional[str] = None


@dataclass
class PipelineExecution:
    """Complete pipeline execution record"""
    case_id: str
    timestamp: str
    
    # Patient info (anonymized if needed)
    age: int
    gender: str
    
    # Input
    raw_symptoms: List[str]
    normalized_symptoms: List[str]
    
    # Pipeline stages output
    triage_output: Dict[str, Any]
    patterns_output: Dict[str, Any]
    uncertainty_output: Dict[str, Any]
    firewall_output: Dict[str, Any]
    fusion_output: Dict[str, Any]
    recommendations: List[str]
    
    # Metadata
    processing_time_ms: float
    model_version: str
    ml_model_used: bool


@dataclass
class AuditLog:
    """Clinical audit log entry"""
    timestamp: str
    event_type: str  # "case_received", "triage_done", "escalation", "correction", "outcome_logged"
    case_id: str
    details: Dict[str, Any]
    user_id: Optional[str] = None
    severity: str = "info"  # "critical", "high", "info"


# ─────────────────────────────────────────────────────────
# FEEDBACK & LOGGING PERSISTENCE
# ─────────────────────────────────────────────────────────

FEEDBACK_DIR = "feedback_logs"
EXECUTION_DIR = "execution_logs"
AUDIT_DIR = "audit_logs"


def ensure_directories():
    """Create logging directories if they don't exist"""
    for directory in [FEEDBACK_DIR, EXECUTION_DIR, AUDIT_DIR]:
        Path(directory).mkdir(exist_ok=True)


def store_pipeline_execution(execution: PipelineExecution) -> str:
    """
    Store pipeline execution record for analysis.
    
    Returns:
        case_id for reference
    """
    ensure_directories()
    
    filename = os.path.join(EXECUTION_DIR, f"{execution.case_id}_exec.json")
    
    with open(filename, 'w') as f:
        json.dump(asdict(execution), f, indent=2, default=str)
    
    return execution.case_id


def store_clinical_feedback(feedback: ClinicalFeedback) -> str:
    """
    Store clinician feedback for model improvement.
    
    Returns:
        feedback_id
    """
    ensure_directories()
    
    feedback_id = f"{feedback.case_id}_fb_{datetime.now().strftime('%Y%m%d%H%M%S')}"
    filename = os.path.join(FEEDBACK_DIR, f"{feedback_id}.json")
    
    with open(filename, 'w') as f:
        json.dump(asdict(feedback), f, indent=2, default=str)
    
    return feedback_id


def store_audit_log(log: AuditLog) -> str:
    """
    Store audit log entry.
    
    Returns:
        log_id
    """
    ensure_directories()
    
    log_id = f"audit_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
    filename = os.path.join(AUDIT_DIR, f"{log_id}.json")
    
    with open(filename, 'w') as f:
        json.dump(asdict(log), f, indent=2, default=str)
    
    return log_id


def retrieve_feedback_for_case(case_id: str) -> List[ClinicalFeedback]:
    """
    Retrieve all feedback for a specific case.
    """
    ensure_directories()
    
    feedback_list = []
    
    for filename in os.listdir(FEEDBACK_DIR):
        if case_id in filename:
            with open(os.path.join(FEEDBACK_DIR, filename), 'r') as f:
                data = json.load(f)
                feedback = ClinicalFeedback(**data)
                feedback_list.append(feedback)
    
    return feedback_list


def generate_feedback_summary(days: int = 7) -> Dict[str, Any]:
    """
    Generate summary of recent feedback for model improvement.
    """
    ensure_directories()
    
    cutoff_date = datetime.now().timestamp() - (days * 86400)
    
    total_cases = 0
    corrections_made = 0
    triage_corrections = 0
    diagnosis_corrections = 0
    recommendation_corrections = 0
    
    top_correction_reasons = {}
    
    for filename in os.listdir(FEEDBACK_DIR):
        try:
            with open(os.path.join(FEEDBACK_DIR, filename), 'r') as f:
                data = json.load(f)
                feedback = ClinicalFeedback(**data)
                
                # Check date
                fb_timestamp = datetime.fromisoformat(feedback.timestamp).timestamp()
                if fb_timestamp < cutoff_date:
                    continue
                
                total_cases += 1
                
                if feedback.triage_adjusted:
                    triage_corrections += 1
                    corrections_made += 1
                
                if feedback.diagnosis_adjusted:
                    diagnosis_corrections += 1
                    corrections_made += 1
                
                if feedback.recommendations_adjusted:
                    recommendation_corrections += 1
                    corrections_made += 1
                
                # Track learning points
                for point in feedback.learning_points:
                    top_correction_reasons[point] = top_correction_reasons.get(point, 0) + 1
        
        except Exception as e:
            print(f"Error processing feedback file {filename}: {e}")
            continue
    
    return {
        "period_days": days,
        "total_cases_reviewed": total_cases,
        "total_corrections": corrections_made,
        "correction_rate": corrections_made / max(1, total_cases),
        "triage_corrections": triage_corrections,
        "diagnosis_corrections": diagnosis_corrections,
        "recommendation_corrections": recommendation_corrections,
        "top_learning_points": sorted(
            top_correction_reasons.items(),
            key=lambda x: x[1],
            reverse=True
        )[:10],
    }


def generate_audit_trail(case_id: str) -> List[Dict[str, Any]]:
    """
    Generate complete audit trail for a case.
    """
    ensure_directories()
    
    trail = []
    
    for filename in os.listdir(AUDIT_DIR):
        try:
            with open(os.path.join(AUDIT_DIR, filename), 'r') as f:
                data = json.load(f)
                if data.get('case_id') == case_id:
                    trail.append(data)
        except:
            pass
    
    # Sort by timestamp
    trail.sort(key=lambda x: x.get('timestamp', ''))
    
    return trail


def log_event(
    case_id: str,
    event_type: str,
    details: Dict[str, Any],
    severity: str = "info"
) -> str:
    """
    Log an event to audit trail.
    """
    audit_log = AuditLog(
        timestamp=datetime.now().isoformat(),
        event_type=event_type,
        case_id=case_id,
        details=details,
        severity=severity
    )
    
    return store_audit_log(audit_log)


def generate_learning_report() -> str:
    """
    Generate comprehensive learning report for model improvement.
    """
    summary = generate_feedback_summary(days=30)
    
    report = f"""
╔══════════════════════════════════════════════════════════════════
║ MEDIWEAVE LEARNING & FEEDBACK REPORT (Last 30 Days)
╚══════════════════════════════════════════════════════════════════

CASE REVIEW SUMMARY
──────────────────────────────────────────────────────────────────
  Total Cases Reviewed     : {summary['total_cases_reviewed']}
  Cases with Corrections   : {summary['total_corrections']}
  Correction Rate          : {summary['correction_rate']:.1%}

CORRECTION BREAKDOWN
──────────────────────────────────────────────────────────────────
  Triage Corrections       : {summary['triage_corrections']}
  Diagnosis Corrections    : {summary['diagnosis_corrections']}
  Recommendation Fixes     : {summary['recommendation_corrections']}

TOP LEARNING POINTS
──────────────────────────────────────────────────────────────────
"""
    
    for i, (point, count) in enumerate(summary['top_learning_points'], 1):
        report += f"  {i}. {point} ({count} cases)\n"
    
    report += f"""
RECOMMENDATIONS FOR MODEL IMPROVEMENT
──────────────────────────────────────────────────────────────────
• Focus retraining on high-correction-rate categories
• Increase training data for patterns with low accuracy
• Review edge cases and implement additional safety checks
• Calibrate confidence scoring based on correction patterns

Report Generated: {datetime.now().isoformat()}
╚══════════════════════════════════════════════════════════════════
"""
    
    return report


# Self-test
if __name__ == "__main__":
    # Test feedback storage
    feedback = ClinicalFeedback(
        case_id="test_001",
        timestamp=datetime.now().isoformat(),
        clinician_id="doc_123",
        original_triage_risk="monitor",
        original_diagnosis="gastroenteritis",
        original_recommendations=["rest", "hydration"],
        actual_diagnosis="appendicitis",
        clinician_confidence=0.95,
        triage_adjusted=True,
        triage_new_level="urgent",
        diagnosis_adjusted=True,
        diagnosis_new="appendicitis",
        clinical_notes="Patient presented with RLQ pain not captured by intake",
        learning_points=["RLQ pain pattern", "migrating pain not well detected"]
    )
    
    fb_id = store_clinical_feedback(feedback)
    print(f"Stored feedback: {fb_id}")
    
    # Test audit logging
    log_event(
        "test_001",
        "triage_done",
        {"triage_level": "monitor", "confidence": 0.65},
        severity="info"
    )
    
    print("Learning system tests complete")
