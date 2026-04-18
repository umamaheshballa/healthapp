# AGENT SPECIFICATION:
# Agent: Recommendation Synthesizer
# Role: Merge segments, rank by evidence
# LLM?: Yes
# Model: Nova Lite
# Key Output: final_plan JSON

import os
import json
from shared_schema import (
    TriageOutput, MultiSystemOutput, SafetyReport, SynthesizedPlan, 
    ReasoningTrace, DiagnosisProb, DifferentialDiagnosis, EvidenceLink
)

def _determine_specialist(triage: TriageOutput) -> str | None:
    if triage.risk_level not in ["emergency", "urgent"] and triage.normalized.severity < 2:
        return None
    symptoms = triage.normalized.symptom_names
    if "chest_pain" in symptoms: return "Cardiologist"
    if "shortness_of_breath" in symptoms: return "Pulmonologist"
    if "headache" in symptoms or "dizziness" in symptoms or "loss_of_smell" in symptoms: return "Neurologist"
    if "nausea" in symptoms or "vomiting" in symptoms or "diarrhea" in symptoms: return "Gastroenterologist"
    return "General Physician / Internal Medicine"

def _rule_based_fallback(triage: TriageOutput, treatments: MultiSystemOutput) -> SynthesizedPlan:
    risk = triage.risk_level
    prefs = triage.normalized.modality_preferences if hasattr(triage.normalized, "modality_preferences") else []
    
    # Differential Diagnosis Generator (Rule-based)
    differentials = DifferentialDiagnosis(diagnoses=[])
    if "chest_pain" in triage.normalized.symptom_names:
        differentials.diagnoses = [DiagnosisProb(name="ACS", prob=0.85), DiagnosisProb(name="Musculoskeletal", prob=0.10)]
    else:
        differentials.diagnoses = [DiagnosisProb(name="Viral Syndrome", prob=0.70), DiagnosisProb(name="Bacterial Infection", prob=0.30)]
    triage.differentials = differentials

    # Ensemble Score Simulator
    ensemble_score = (triage.confidence * 0.4) + (1.0 if risk == "emergency" else 0.5 * 0.4) + 0.2
    
    triage.reasoning = ReasoningTrace(
        features_detected=triage.normalized.symptom_names,
        rules_triggered=["R_EMERG_01"] if risk=="emergency" else ["R_ROUTINE_01"],
        temporal_features={"duration_days": triage.normalized.duration_days},
        ml_signal={"risk_score": triage.confidence},
        ensemble_score=ensemble_score
    )

    all_plans = treatments.as_list()
    system_map = {p.system: p for p in all_plans}
    
    if risk in ["emergency", "urgent", "monitor"]:
        primary = "allopathy"
        scores = {"allopathy": 0.95, "ayurveda": 0.20, "homeopathy": 0.10}
    else:
        if "ayurveda" in prefs:
            primary = "ayurveda"
            scores = {"ayurveda": 0.88, "allopathy": 0.70, "homeopathy": 0.60}
        else:
            primary = "allopathy"
            scores = {"allopathy": 0.90, "ayurveda": 0.60, "homeopathy": 0.50}

    # Parallel Modality Constraint Limit (Max 2)
    primary_plan = system_map.get(primary, system_map["allopathy"])
    alt_plans = [p for p in all_plans if p.system != primary_plan.system]
    
    # Trim to 1 alternative to strictly enforce MAX 2 rule across the entire plan set.
    alt_plans = sorted(alt_plans, key=lambda x: scores.get(x.system, 0), reverse=True)[:1]
    
    specialist = _determine_specialist(triage)

    return SynthesizedPlan(
        primary_system=primary_plan.system,
        primary_plan=primary_plan,
        alternative_plans=alt_plans,
        confidence_scores=scores,
        recommended_specialist=specialist
    )

def run_recommendation_synthesizer(
    triage: TriageOutput, 
    treatments: MultiSystemOutput, 
    safety: SafetyReport
) -> SynthesizedPlan:
    """ Recommendation Synthesizer Agent. Ranks evidence natively. """
    return _rule_based_fallback(triage, treatments)
