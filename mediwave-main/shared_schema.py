# ═══════════════════════════════════════════════════════════
# MEDIWEAVE — SINGLE SOURCE OF TRUTH
# Both Person A and Person B import ONLY from this file.
# Never redefine these classes or constants anywhere else.
# SYMPTOM_LIST is LOCKED — changing it requires retraining
# the ML model AND updating all agents.
# ═══════════════════════════════════════════════════════════

from pydantic import BaseModel, Field, model_validator
from typing import List, Literal, Optional, Dict, Any
from enum import Enum

class RiskLevel(str, Enum):
    EMERGENT = "emergent"
    URGENT = "urgent"
    MONITOR = "monitor"
    ROUTINE = "routine"
    SELF_CARE = "self-care"

class DiagnosisProb(BaseModel):
    name: str
    prob: float

class DifferentialDiagnosis(BaseModel):
    diagnoses: List[DiagnosisProb]

class EvidenceLink(BaseModel):
    guideline: str
    matched_features: List[str]
    confidence: float

class ReasoningTrace(BaseModel):
    features_detected: List[str] = Field(default_factory=list)
    rules_triggered: List[str] = Field(default_factory=list)
    temporal_features: Dict[str, Any] = Field(default_factory=dict)
    ml_signal: Dict[str, float] = Field(default_factory=dict)
    ensemble_score: float = 0.0
    uncertainty_score: float = 0.0
    data_completeness: float = 1.0
    triage_reasoning: List[str] = Field(default_factory=list)
    safety_rules_triggered: List[str] = Field(default_factory=list)
    risk_domains: List[str] = Field(default_factory=list)

class PipelineState(BaseModel):
    normalization: str = "pending"
    triage: str = "pending"
    orchestration: str = "pending"

# ─────────────────────────────────────────────────────────
# SHARED CONSTANTS
# ─────────────────────────────────────────────────────────

SYMPTOM_LIST: List[str] = [
    "fever",                  # index 0
    "cough",                  # index 1
    "headache",               # index 2
    "fatigue",                # index 3
    "nausea",                 # index 4
    "vomiting",               # index 5
    "diarrhea",               # index 6
    "chest_pain",             # index 7
    "shortness_of_breath",    # index 8
    "dizziness",              # index 9
    "sore_throat",            # index 10
    "runny_nose",             # index 11
    "body_ache",              # index 12
    "rash",                   # index 13
    "loss_of_smell"           # index 14
]
# Total features from symptoms = 15
# Total ML feature vector = 15 (symptoms) + 1 (age) + 1 (gender)
#                         + 1 (duration_days) + 1 (severity)
#                         + 1 (comorbidity_flag) + 1 (medication_flag)
#                         = 21 features total

GENDER_ENCODING: dict  = {"male": 0, "female": 1, "other": 2}
SEVERITY_ENCODING: dict = {"low": 0, "medium": 1, "high": 2}

FEATURE_VECTOR_LENGTH: int = len(SYMPTOM_LIST) + 6  # = 21


def build_symptom_vector(symptom_names: List[str]) -> List[int]:
    """
    Converts a list of symptom strings into a fixed-length binary vector.
    Call this in normalizer.py (Person A) — do not rewrite this logic elsewhere.

    Example:
        build_symptom_vector(["fever", "cough"]) 
        → [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
    """
    return [1 if s in symptom_names else 0 for s in SYMPTOM_LIST]


def build_feature_vector(normalized: "NormalizedFeatures") -> List[int]:
    """
    Assembles the complete 21-feature ML input vector from NormalizedFeatures.
    Call this in triage.py (Person A) — do not rewrite this logic elsewhere.

    Order: symptom_vector(15) + age(1) + gender(1) + duration(1)
           + severity(1) + comorbidity_flag(1) + medication_flag(1)
    """
    return (
        normalized.symptom_vector +
        [
            normalized.age,
            normalized.gender,
            normalized.duration_days,
            normalized.severity,
            normalized.comorbidity_flag,
            normalized.medication_flag,
        ]
    )


# ─────────────────────────────────────────────────────────
# 1. Patient Input  (Streamlit UI → normalizer.py)
# ─────────────────────────────────────────────────────────

class PatientInput(BaseModel):
    patient_hash: Optional[str]       = None
    age: int                          = Field(..., ge=0, le=120)
    gender: Literal["male", "female", "other"]
    symptoms: List[str]               = Field(..., min_length=1, max_length=15)
    duration_days: int                = Field(..., ge=0, le=3650)
    severity: Literal["low", "medium", "high"]
    existing_conditions: List[str]    = Field(default_factory=list)
    medications: List[str]            = Field(default_factory=list)
    allergies: List[str]              = Field(default_factory=list)
    modality_preferences: List[str]   = Field(default_factory=list)
    language: str                     = Field(default="en", min_length=2, max_length=10)
    raw_text: Optional[str]           = None


# ─────────────────────────────────────────────────────────
# 2. Normalized Features  (normalizer.py → triage.py)
# ─────────────────────────────────────────────────────────

class NormalizedFeatures(BaseModel):
    age: int
    gender: int                # 0=male 1=female 2=other  (use GENDER_ENCODING)
    symptom_vector: List[int]  # binary, length = 15, built by build_symptom_vector()
    symptom_names: List[str]   # readable names — agents use this, not the vector
    raw_input: Optional[str] = None
    interpreted_symptoms: Optional[List[str]] = None
    duration_days: int
    severity: int              # 0=low 1=medium 2=high  (use SEVERITY_ENCODING)
    comorbidity_flag: int      # 1 if existing_conditions non-empty, else 0
    medication_flag: int       # 1 if medications non-empty, else 0
    language: str              # carried forward to translator

    @model_validator(mode="after")
    def validate_vector(self) -> "NormalizedFeatures":
        if len(self.symptom_vector) != len(SYMPTOM_LIST):
            raise ValueError(
                f"symptom_vector length must be {len(SYMPTOM_LIST)}, "
                f"got {len(self.symptom_vector)}. "
                f"Use build_symptom_vector() from shared_schema.py."
            )
        if not all(v in (0, 1) for v in self.symptom_vector):
            raise ValueError("symptom_vector must contain only 0 or 1 values.")
        return self


# ─────────────────────────────────────────────────────────
# 3. Triage Output  (triage.py → all three agents)
# ─────────────────────────────────────────────────────────

class TriageOutput(BaseModel):
    risk_level: RiskLevel | str
    confidence: float          = Field(..., ge=0.0, le=1.0)
    status: Literal["complete", "insufficient_information"] = "complete"
    normalized: NormalizedFeatures
    reasoning: Optional[ReasoningTrace] = Field(default_factory=ReasoningTrace)
    differentials: Optional[DifferentialDiagnosis] = None

# ─────────────────────────────────────────────────────────
# 4. Treatment Plan  (each agent produces one of these)
# ─────────────────────────────────────────────────────────

class TreatmentPlan(BaseModel):
    system: Literal["allopathy", "ayurveda", "homeopathy"]
    diagnosis: str
    recommendations: List[str]
    precautions: List[str]
    sources: List[str]         = Field(default_factory=list)
    warnings: List[str]        = Field(default_factory=list)
    evidence_links: List[EvidenceLink] = Field(default_factory=list)


# ─────────────────────────────────────────────────────────
# 5. Multi-System Output  (pipeline.py assembles all three)
# ─────────────────────────────────────────────────────────

class MultiSystemOutput(BaseModel):
    allopathy:  TreatmentPlan
    ayurveda:   TreatmentPlan
    homeopathy: TreatmentPlan

    def as_list(self) -> List[TreatmentPlan]:
        """Returns all three plans as a list — used by safety_validator.py."""
        return [self.allopathy, self.ayurveda, self.homeopathy]


# ─────────────────────────────────────────────────────────
# 6. Safety Validation  (safety_validator.py produces this)
# ─────────────────────────────────────────────────────────

class SafetyAlert(BaseModel):
    issue: str
    severity: Literal["low", "medium", "high"]
    affected_systems: List[Literal["allopathy", "ayurveda", "homeopathy"]] = Field(
        default_factory=list
    )

class SafetyReport(BaseModel):
    is_safe: bool
    alerts: List[SafetyAlert]  = Field(default_factory=list)
    # RULE: is_safe=False → show warnings, NEVER stop the pipeline


# ─────────────────────────────────────────────────────────
# 7. Final Response  (pipeline.py returns this to app.py)
# ─────────────────────────────────────────────────────────

class SynthesizedPlan(BaseModel):
    """
    Person B — Phase 3: Merged and ranked treatments.
    Designates the primary evidence-based path vs optional complementary paths.
    """
    primary_system: Literal["allopathy", "ayurveda", "homeopathy"]
    primary_plan: TreatmentPlan
    alternative_plans: List[TreatmentPlan]
    confidence_scores: Dict[str, float]
    recommended_specialist: Optional[str] = None

class FinalResponse(BaseModel):
    # Flattened Fields for "Top 1%" Traceability
    risk_level:         Optional[str] = None
    confidence:         Optional[float] = None
    uncertainty_score:  Optional[float] = None
    data_completeness:  Optional[float] = None
    
    signal_symptoms:    Optional[List[str]] = None
    contextual_noise:   Optional[List[str]] = None
    patterns_detected:  Optional[List[str]] = None
    triage_reasoning:   Optional[List[str]] = None
    risk_domains:       Optional[List[str]] = None
    user_bias_detected: Optional[List[str]] = None
    safety_rules_triggered: Optional[List[str]] = None
    constraints_applied: Optional[List[str]] = None
    escalation_conditions: Optional[List[str]] = None
    
    status:             Optional[str] = None

    pipeline:           PipelineState
    triage:             TriageOutput
    treatments:         Optional[MultiSystemOutput] = None
    synthesized:        Optional[SynthesizedPlan] = None
    safety:             Optional[SafetyReport] = None
    next_step:          Optional[Dict[str, Any]] = None
    next_action_plan:   Optional[str] = None
    fallback:           Optional[str] = None
    evidence_status:    Optional[str] = None
    safety_note:        Optional[str] = None
    translated_output:  str
    language:           str


# ─────────────────────────────────────────────────────────
# 8. V2 Pipeline Models  (pattern, uncertainty, firewall,
#    fusion, followup, trace, final response V2)
# ─────────────────────────────────────────────────────────

class DetectedPattern(BaseModel):
    name: str
    matched_symptoms: List[str]
    severity_weight: float = Field(..., ge=0.0, le=1.0)
    clinical_note: str

class PatternResult(BaseModel):
    patterns: List[DetectedPattern]
    highest_severity_weight: float
    dominant_pattern: Optional[str] = None
    has_red_flag: bool

class UncertaintyResult(BaseModel):
    uncertainty_score: float = Field(..., ge=0.0, le=1.0)
    data_completeness: float = Field(..., ge=0.0, le=1.0)
    diagnosis_allowed: bool
    uncertainty_factors: List[str]
    completeness_factors: List[str]

class FirewallResult(BaseModel):
    cleared: bool
    action: Literal[
        "PROCEED",
        "EMERGENCY_REDIRECT",
        "REQUEST_MORE_INFO",
        "CARDIAC_ESCALATION",
        "ELDERLY_ESCALATION",
        "PAEDIATRIC_ESCALATION"
    ]
    rule_triggered: Optional[str] = None
    message: str
    rules_evaluated: List[str]
    timestamp: str

class FusionResult(BaseModel):
    fused_score: float
    fused_risk_level: Literal["emergency", "monitor", "routine"]
    rule_score: float
    ml_score: float
    rag_score: float
    rule_weight: float
    ml_weight: float
    rag_weight: float
    dominant_signal: str
    fusion_reasoning: str

class FollowUpResult(BaseModel):
    questions: List[str]
    reason: str
    priority: Literal["immediate", "soon", "routine"]
    pattern_basis: Optional[str] = None

class PipelineTrace(BaseModel):
    step_normalization: str
    step_pattern_detection: str
    step_uncertainty: str
    step_firewall: str
    step_fusion: str
    step_agents: str
    step_safety: str
    step_translation: str

class FinalResponseV2(BaseModel):
    triage: TriageOutput
    treatments: Optional[MultiSystemOutput] = None
    safety: Optional[SafetyReport] = None
    translated_output: str
    language: str
    patterns: PatternResult
    uncertainty: UncertaintyResult
    firewall: FirewallResult
    fusion: FusionResult
    followup: Optional[FollowUpResult] = None
    trace: PipelineTrace


# ─────────────────────────────────────────────────────────
# SELF-TEST  (run: python shared_schema.py to verify)
# ─────────────────────────────────────────────────────────

if __name__ == "__main__":
    # Verify symptom list length
    assert len(SYMPTOM_LIST) == 15, f"SYMPTOM_LIST must have 15 items, got {len(SYMPTOM_LIST)}"

    # Verify feature vector builder
    vec = build_symptom_vector(["fever", "cough", "loss_of_smell"])
    assert vec[0]  == 1, "fever should be 1"
    assert vec[1]  == 1, "cough should be 1"
    assert vec[14] == 1, "loss_of_smell should be 1"
    assert vec[3]  == 0, "fatigue should be 0"
    assert len(vec) == 15

    # Verify full feature vector length
    nf = NormalizedFeatures(
        age=30, gender=0, symptom_vector=vec, symptom_names=["fever","cough"],
        duration_days=3, severity=1, comorbidity_flag=0,
        medication_flag=0, language="en"
    )
    full_vec = build_feature_vector(nf)
    assert len(full_vec) == FEATURE_VECTOR_LENGTH, \
        f"Expected {FEATURE_VECTOR_LENGTH} features, got {len(full_vec)}"

    print("shared_schema.py self-test passed.")
    print(f"  Symptom list : {len(SYMPTOM_LIST)} symptoms")
    print(f"  Feature vector: {FEATURE_VECTOR_LENGTH} total features")
    print(f"  Symptom vector sample: {vec}")
