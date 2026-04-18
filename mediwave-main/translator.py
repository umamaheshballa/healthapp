# -*- coding: utf-8 -*-
import sys
import io
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from shared_schema import (
    FinalResponse, TriageOutput, MultiSystemOutput, SafetyReport,
    SynthesizedPlan, PipelineState, PatternResult, UncertaintyResult,
    FirewallResult, FusionResult, FollowUpResult,
)
from typing import Optional, Dict, Any, List

LANGUAGE_NAMES = {"en": "English", "hi": "Hindi", "te": "Telugu"}
RISK_EMOJI = {"emergent": "\U0001f534 EMERGENCY", "emergency": "\U0001f534 EMERGENCY", "urgent": "\U0001f7e0 URGENT", "monitor": "\U0001f7e1 MONITOR", "routine": "\U0001f7e2 ROUTINE", "self-care": "\U0001f7e2 SELF-CARE"}
SYSTEM_EMOJI = {"allopathy": "💊 Allopathy", "ayurveda": "🌿 Ayurveda", "homeopathy": "⚗️ Homeopathy"}
SEVERITY_EMOJI = {"high": "🔴", "medium": "🟠", "low": "🟡"}

def _append_plan_details(lines: list, plan) -> None:
    lines.append(f"Diagnosis : {plan.diagnosis}")
    lines.append("Recommendations:")
    for i, rec in enumerate(plan.recommendations, 1):
        lines.append(f"  {i}. {rec}")
    if plan.precautions:
        lines.append("Precautions:")
        for prec in plan.precautions: lines.append(f"  • {prec}")
    if plan.warnings:
        lines.append("Warnings:")
        for warn in plan.warnings: lines.append(f"  ⚠️  {warn}")
    if plan.sources:
        lines.append(f"Sources: {' | '.join(plan.sources)}")

def _format_english(
    triage: TriageOutput,
    synthesized: Optional[SynthesizedPlan],
    safety: Optional[SafetyReport],
    next_step: Optional[Dict[str, Any]] = None,
    safety_note: Optional[str] = None,
    fallback: Optional[str] = None,
    patterns: Optional[PatternResult] = None,
    uncertainty: Optional[UncertaintyResult] = None,
    firewall: Optional[FirewallResult] = None,
    fusion: Optional[FusionResult] = None,
    followup: Optional[FollowUpResult] = None,
) -> str:
    lines = ["=" * 60, "   MediWeave — AI Telehealth Recommendation", "=" * 60]

    risk_label = RISK_EMOJI.get(str(triage.risk_level).lower(), str(triage.risk_level).upper())
    lines.append(f"\nTRIAGE RESULT: {risk_label}")
    lines.append(f"Confidence   : {triage.confidence:.0%}")
    lines.append(f"Symptoms     : {', '.join(triage.normalized.symptom_names)}")
    lines.append(f"Duration     : {triage.normalized.duration_days} day(s)")

    if triage.status == "insufficient_information":
        lines.append("\n" + "!" * 60)
        lines.append("⚠️  INSUFFICIENT INFORMATION — DO NOT DIAGNOSE")
        lines.append("!" * 60)
        lines.append(f"\n{safety_note}")
        if next_step and next_step.get("type") == "follow_up_questions":
            lines.append("\n" + "?" * 60)
            lines.append("PLEASE ANSWER THE FOLLOWING FOLLOW-UP QUESTIONS:")
            for q in next_step.get("questions", []):
                lines.append(f"  • {q}")
            lines.append("?" * 60)
        if fallback:
            lines.append(f"\n[Fallback Plan] : {fallback}")
        lines.append("\n" + "=" * 60)
        lines.append("⚕️  This is AI-assisted guidance only.")
        lines.append("=" * 60)
        return "\n".join(lines)

    # Emergency short-circuit
    if str(triage.risk_level).lower() in ("emergent", "emergency"):
        lines.append("\n" + "!" * 60)
        lines.append("  ⚠️  EMERGENCY — Seek immediate medical care.")
        lines.append("  Call 108 / 112 now. Do not self-medicate.")
        lines.append("!" * 60)

    # ── V2 SECTIONS ──────────────────────────────────────────────────

    # PATTERN ANALYSIS
    if patterns is not None and len(patterns.patterns) > 0:
        lines.append("\n" + "-" * 60)
        lines.append("PATTERN ANALYSIS")
        lines.append("-" * 60)
        for pat in patterns.patterns:
            prefix = "⚠️  " if pat.severity_weight >= 0.80 else "    "
            lines.append(f"{prefix}{pat.name.replace('_', ' ').upper()}")
            lines.append(f"    Matched: {', '.join(pat.matched_symptoms)}")
            lines.append(f"    Weight: {pat.severity_weight:.2f}")
            lines.append(f"    Clinical basis: {pat.clinical_note}")

    # UNCERTAINTY ASSESSMENT
    if uncertainty is not None:
        lines.append("\n" + "-" * 60)
        lines.append("UNCERTAINTY ASSESSMENT")
        lines.append("-" * 60)
        if uncertainty.uncertainty_score > 0.55:
            u_label = "HIGH"
        elif uncertainty.uncertainty_score > 0.35:
            u_label = "MEDIUM"
        else:
            u_label = "LOW"
        lines.append(f"Uncertainty score : {uncertainty.uncertainty_score:.2f} ({u_label})")
        lines.append(f"Data completeness : {uncertainty.data_completeness:.2f}")
        lines.append(f"Diagnosis allowed : {'Yes' if uncertainty.diagnosis_allowed else 'No'}")
        for factor in uncertainty.uncertainty_factors:
            lines.append(f"  • {factor}")

    # SAFETY FIREWALL DECISION
    if firewall is not None:
        lines.append("\n" + "-" * 60)
        lines.append("SAFETY FIREWALL DECISION")
        lines.append("-" * 60)
        lines.append(f"Status  : {'BLOCKED' if not firewall.cleared else 'CLEARED'}")
        if firewall.rule_triggered:
            lines.append(f"Rule    : {firewall.rule_triggered}")
        lines.append(f"Action  : {firewall.action}")
        lines.append(f"Reason  : {firewall.message}")
        for i, rule in enumerate(firewall.rules_evaluated, 1):
            lines.append(f"  {i}. {rule}")

    # DECISION FUSION
    if fusion is not None:
        lines.append("\n" + "-" * 60)
        lines.append("DECISION FUSION")
        lines.append("-" * 60)
        lines.append(f"Fused score    : {fusion.fused_score}")
        lines.append(f"Fused risk     : {fusion.fused_risk_level.upper()}")
        lines.append(f"Rule signal    : {fusion.rule_score} (weight {fusion.rule_weight})")
        lines.append(f"ML signal      : {fusion.ml_score} (weight {fusion.ml_weight})")
        lines.append(f"RAG signal     : {fusion.rag_score} (weight {fusion.rag_weight})")
        lines.append(f"Dominant       : {fusion.dominant_signal}")
        lines.append(f"Reasoning      : {fusion.fusion_reasoning}")

    # FOLLOW-UP QUESTIONS
    if followup is not None and len(followup.questions) > 0:
        lines.append("\n" + "-" * 60)
        lines.append("FOLLOW-UP REQUIRED")
        lines.append("-" * 60)
        lines.append(f"Priority: {followup.priority.upper()}")
        for i, q in enumerate(followup.questions, 1):
            lines.append(f"  {i}. {q}")
        if followup.pattern_basis:
            lines.append(f"Basis: {followup.pattern_basis}")

    # Safety Report
    if safety and not safety.is_safe and safety.alerts:
        lines.append("\n" + "-" * 60)
        lines.append("⚠️  SAFETY ALERTS")
        lines.append("-" * 60)
        for alert in safety.alerts:
            emoji = SEVERITY_EMOJI.get(alert.severity, "⚠️")
            lines.append(f"{emoji} [{alert.severity.upper()}] {alert.issue}")

    # Specialist Referral
    if synthesized and synthesized.recommended_specialist:
        lines.append("\n" + "-" * 60)
        lines.append("🩺 SPECIALIST REFERRAL RECOMMENDED")
        lines.append("-" * 60)
        lines.append(f"Due to your symptoms and severity, a consultation with a {synthesized.recommended_specialist} is strongly recommended.")

    # Primary Treatment Plan
    if synthesized:
        ps = synthesized.primary_system
        p_conf = synthesized.confidence_scores.get(ps, 0.0)
        p_label = SYSTEM_EMOJI.get(ps, ps.capitalize())

        lines.append("\n" + "=" * 60)
        lines.append(f"🌟 PRIMARY RECOMMENDATION: {p_label}")
        lines.append(f"   Confidence Match: {p_conf:.0%}")
        lines.append("=" * 60)
        _append_plan_details(lines, synthesized.primary_plan)

        if synthesized.alternative_plans:
            lines.append("\n" + "-" * 60)
            lines.append("🔄 COMPLEMENTARY / ALTERNATIVE OPTIONS")
            lines.append("-" * 60)
            for alt_plan in synthesized.alternative_plans:
                sys_name = alt_plan.system
                sys_conf = synthesized.confidence_scores.get(sys_name, 0.0)
                sys_lbl = SYSTEM_EMOJI.get(sys_name, sys_name.capitalize())
                lines.append(f"\n[ {sys_lbl} ] (Confidence: {sys_conf:.0%})")
                _append_plan_details(lines, alt_plan)

    lines.append("\n" + "=" * 60)
    lines.append("⚕️  This is AI-assisted guidance only. Always consult a professional.")
    lines.append("=" * 60)
    return "\n".join(lines)

from deep_translator import GoogleTranslator

def translate_output(
    triage,
    treatments=None,
    safety=None,
    language="en",
    next_step=None,
    safety_note=None,
    fallback=None,
    patterns=None,
    uncertainty=None,
    firewall=None,
    fusion=None,
    followup=None,
    synthesized=None,
) -> str:
    eng_text = _format_english(
        triage, synthesized, safety, next_step, safety_note, fallback,
        patterns=patterns, uncertainty=uncertainty,
        firewall=firewall, fusion=fusion, followup=followup,
    )
    if language and language.strip().lower() != "en":
        try:
            translator = GoogleTranslator(source='auto', target=language.strip().lower())
            
            # GoogleTranslator has a text limit of 5000 chars, so chunk if needed
            if len(eng_text) <= 4500:
                return translator.translate(eng_text)
            else:
                chunks = [eng_text[i:i+4500] for i in range(0, len(eng_text), 4500)]
                return "".join([translator.translate(chunk) for chunk in chunks])
        except Exception as e:
            print(f"Translation failed: {e}")
            return eng_text
    return eng_text

def build_final_response(
    triage: TriageOutput,
    treatments: Optional[MultiSystemOutput],
    synthesized: Optional[SynthesizedPlan],
    safety: Optional[SafetyReport],
    language: str = "en",
    pipeline: Optional[PipelineState] = None,
    next_step: Optional[Dict[str, Any]] = None,
    safety_note: Optional[str] = None,
    next_action_plan: Optional[str] = None,
    fallback: Optional[str] = None,
    evidence_status: Optional[str] = None
) -> FinalResponse:
    if pipeline is None: pipeline = PipelineState()
    translated = translate_output(triage, treatments=treatments, safety=safety, language=language, next_step=next_step, safety_note=safety_note, fallback=fallback, synthesized=synthesized)
    
    # Flatten Fields for Top 1% Output
    kwargs = {
        "pipeline": pipeline,
        "triage": triage,
        "treatments": treatments,
        "synthesized": synthesized,
        "safety": safety,
        "next_step": next_step,
        "next_action_plan": next_action_plan,
        "fallback": fallback,
        "evidence_status": evidence_status,
        "safety_note": safety_note,
        "translated_output": translated,
        "language": language
    }
    
    if triage:
        kwargs["risk_level"] = str(triage.risk_level.value if hasattr(triage.risk_level, 'value') else triage.risk_level)
        kwargs["confidence"] = triage.confidence
        kwargs["status"] = triage.status
        
        if triage.normalized:
            if triage.normalized.interpreted_symptoms:
                kwargs["symptoms"] = triage.normalized.interpreted_symptoms
            else:
                kwargs["symptoms"] = triage.normalized.symptom_names
                
        if triage.reasoning:
            kwargs["uncertainty_score"] = triage.reasoning.uncertainty_score
            kwargs["data_completeness"] = triage.reasoning.data_completeness
            kwargs["triage_reasoning"] = triage.reasoning.triage_reasoning
            kwargs["risk_domains"] = triage.reasoning.risk_domains
            kwargs["safety_rules_triggered"] = triage.reasoning.safety_rules_triggered

    return FinalResponse(**kwargs)
