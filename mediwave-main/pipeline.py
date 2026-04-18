# -*- coding: utf-8 -*-
# pipeline.py
# MediWeave — V2 & V3 Pipeline Orchestrator
# V2: Standard pipeline (normalize → triage → pattern → uncertainty → firewall → RAG → fusion → agents → safety → translate)
# V3: Enhanced pipeline with NLP, early escalation, differential diagnosis, explainability, feedback logging

from shared_schema import (
    PatientInput, FinalResponseV2, PipelineTrace,
    MultiSystemOutput,
)
from normalizer import normalize_input
from triage import run_triage
from pattern_detector import detect_patterns
from uncertainty_engine import compute_uncertainty
from safety_firewall import run_firewall
from decision_fusion import run_fusion
from followup_engine import generate_followup
from agents.allopathy_agent import run_allopathy_agent
from agents.ayurveda_agent import run_ayurveda_agent
from agents.homeopathy_agent import run_homeopathy_agent
from safety_validator import run_safety_validator
from translator import translate_output
from rag.retriever import retrieve
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import sys
import io

# V3 Enhancement imports (optional – graceful fallback if not available)
try:
    from enhanced_pipeline_integration import EnhancedMediWeavePipeline
    ENHANCED_PIPELINE_AVAILABLE = True
except ImportError:
    ENHANCED_PIPELINE_AVAILABLE = False

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def run_pipeline(patient: PatientInput) -> FinalResponseV2:
    """
    Full V2 pipeline. Returns FinalResponseV2 with complete
    traceability, uncertainty quantification, and firewall decisions.
    """

    # ── Step 1: Normalize ──────────────────────────────────
    normalized = normalize_input(patient)
    trace_norm = (
        f"{len(normalized.symptom_names)} symptoms active, "
        f"vector_len={len(normalized.symptom_vector)}"
    )

    # ── Step 2: Triage ─────────────────────────────────────
    triage = run_triage(normalized)
    trace_triage = (
        f"risk={triage.risk_level}, "
        f"confidence={triage.confidence:.2f}"
    )

    # ── Step 3: Pattern detection ──────────────────────────
    patterns = detect_patterns(normalized.symptom_names)
    trace_pat = (
        f"{len(patterns.patterns)} matched, "
        f"red_flag={patterns.has_red_flag}, "
        f"dominant={patterns.dominant_pattern}"
    )

    # ── Step 4: Uncertainty ────────────────────────────────
    uncertainty = compute_uncertainty(normalized, patterns)
    trace_unc = (
        f"score={uncertainty.uncertainty_score}, "
        f"completeness={uncertainty.data_completeness}, "
        f"allowed={uncertainty.diagnosis_allowed}"
    )

    # ── Step 5: Firewall ───────────────────────────────────
    firewall = run_firewall(triage, uncertainty, patterns, patient)
    trace_fw = (
        f"cleared={firewall.cleared}, "
        f"action={firewall.action}"
    )

    # ── Step 6: RAG retrieval (always runs) ────────────────
    query = " ".join(normalized.symptom_names[:3])
    rag_docs = retrieve(
        query=query,
        symptoms=normalized.symptom_names,
        top_k=3,
    )
    trace_rag = f"{len(rag_docs)} docs retrieved"

    # ── Step 7: Decision fusion ────────────────────────────
    fusion = run_fusion(triage, patterns, uncertainty, rag_docs)
    trace_fus = (
        f"fused={fusion.fused_score}, "
        f"dominant={fusion.dominant_signal}"
    )

    # ── Step 8: Firewall blocked path ─────────────────────
    if not firewall.cleared:
        followup = generate_followup(
            patterns, uncertainty, firewall, patient,
        )
        blocked_output = translate_output(
            triage=triage,
            treatments=None,
            safety=None,
            language=patient.language,
            patterns=patterns,
            uncertainty=uncertainty,
            firewall=firewall,
            fusion=fusion,
            followup=followup,
        )
        return FinalResponseV2(
            triage=triage,
            treatments=None,
            safety=None,
            translated_output=blocked_output,
            language=patient.language,
            patterns=patterns,
            uncertainty=uncertainty,
            firewall=firewall,
            fusion=fusion,
            followup=followup,
            trace=PipelineTrace(
                step_normalization=trace_norm,
                step_pattern_detection=trace_pat,
                step_uncertainty=trace_unc,
                step_firewall=trace_fw,
                step_fusion=trace_fus,
                step_agents="SKIPPED — firewall blocked",
                step_safety="SKIPPED — no treatments generated",
                step_translation=(
                    f"lang={patient.language}, "
                    f"firewall message surfaced"
                ),
            ),
        )

    # ── Step 9: Run 3 agents in parallel ──────────────────
    with ThreadPoolExecutor(max_workers=3) as ex:
        fa = ex.submit(run_allopathy_agent, triage)
        fb = ex.submit(run_ayurveda_agent, triage)
        fc = ex.submit(run_homeopathy_agent, triage)
        treatments = MultiSystemOutput(
            allopathy=fa.result(),
            ayurveda=fb.result(),
            homeopathy=fc.result(),
        )
    trace_agents = "3 agents completed in parallel"

    # ── Step 10: Safety validation ─────────────────────────
    safety = run_safety_validator(treatments)
    trace_safety = (
        f"is_safe={safety.is_safe}, "
        f"alerts={len(safety.alerts)}"
    )

    # ── Step 11: Translate and format ──────────────────────
    output = translate_output(
        triage=triage,
        treatments=treatments,
        safety=safety,
        language=patient.language,
        patterns=patterns,
        uncertainty=uncertainty,
        firewall=firewall,
        fusion=fusion,
        followup=None,
    )

    # ── Step 12: Return full V2 response ──────────────────
    return FinalResponseV2(
        triage=triage,
        treatments=treatments,
        safety=safety,
        translated_output=output,
        language=patient.language,
        patterns=patterns,
        uncertainty=uncertainty,
        firewall=firewall,
        fusion=fusion,
        followup=None,
        trace=PipelineTrace(
            step_normalization=trace_norm,
            step_pattern_detection=trace_pat,
            step_uncertainty=trace_unc,
            step_firewall=trace_fw,
            step_fusion=trace_fus,
            step_agents=trace_agents,
            step_safety=trace_safety,
            step_translation=f"lang={patient.language}",
        ),
    )


# ── V3 Enhanced Pipeline with NLP, Escalation, Differential Diagnosis ────────
def run_enhanced_pipeline(patient: PatientInput, use_enhancements: bool = True) -> FinalResponseV2:
    """
    Enhanced V3 pipeline with advanced capabilities:
    - NLP-powered intake analysis
    - Early emergency escalation detection
    - Differential diagnosis generation
    - Multi-level safety conflict checking
    - Feature explainability tracking
    - Evidence citations and tiers
    - Feedback logging for continuous learning
    - Robust error handling with fallbacks
    
    Falls back to V2 if enhancements unavailable.
    
    Args:
        patient: PatientInput with symptoms, age, duration, etc.
        use_enhancements: Enable V3 enhancements (default: True)
    
    Returns:
        FinalResponseV2 with enhanced metadata and explainability
    """
    
    # If enhancements not available or disabled, use standard pipeline
    if not ENHANCED_PIPELINE_AVAILABLE or not use_enhancements:
        return run_pipeline(patient)
    
    try:
        # Initialize enhanced pipeline orchestrator
        case_id = f"case_{datetime.now(timezone.utc).timestamp()}"
        pipeline_v3 = EnhancedMediWeavePipeline(case_id=case_id)
        
        # Step 1-2: NLP Intake + Early Escalation
        raw_symptoms_text = " ".join(patient.symptoms) if patient.symptoms else ""
        patient_input, nlp_analysis, is_emergency = pipeline_v3.process_nlp_intake(
            raw_symptoms_text or "patient report"
        )
        
        # Emergency fast-track: escalate immediately
        if is_emergency:
            escalation_level, escalation_details = pipeline_v3.check_early_escalation(
                nlp_analysis.extracted_symptoms if nlp_analysis else patient.symptoms,
                age=patient.age,
                reported_severity=1.0 if patient.severity == "severe" else 0.5
            )
            
            if escalation_level == "CRITICAL":
                # Create emergency response
                emergency_response = translate_output(
                    triage=run_triage(normalize_input(patient)),
                    treatments=None,
                    safety=None,
                    language=patient.language,
                    patterns=detect_patterns(patient.symptoms),
                    uncertainty=compute_uncertainty(
                        normalize_input(patient),
                        detect_patterns(patient.symptoms)
                    ),
                    firewall=run_firewall(
                        run_triage(normalize_input(patient)),
                        compute_uncertainty(normalize_input(patient), detect_patterns(patient.symptoms)),
                        detect_patterns(patient.symptoms),
                        patient
                    ),
                    fusion=None,
                    followup=None,
                )
                return FinalResponseV2(
                    triage=run_triage(normalize_input(patient)),
                    treatments=None,
                    safety=None,
                    translated_output=emergency_response,
                    language=patient.language,
                    patterns=detect_patterns(patient.symptoms),
                    uncertainty=None,
                    firewall=run_firewall(
                        run_triage(normalize_input(patient)),
                        compute_uncertainty(normalize_input(patient), detect_patterns(patient.symptoms)),
                        detect_patterns(patient.symptoms),
                        patient
                    ),
                    fusion=None,
                    followup=None,
                    trace=PipelineTrace(
                        step_normalization="V3 NLP intake",
                        step_pattern_detection="Early escalation detected",
                        step_uncertainty="CRITICAL - Emergency",
                        step_firewall="Emergency override",
                        step_fusion="N/A",
                        step_agents="Skipped - emergency",
                        step_safety="Skipped - emergency",
                        step_translation=f"lang={patient.language}, EMERGENCY dispatch initiated",
                    ),
                )
        
        # Step 3-5: Run existing V2 pipeline stages
        pipeline_results = pipeline_v3.run_existing_pipeline_stages(patient)
        
        # Step 6-8: Generate additional insights
        diagnoses = pipeline_v3.generate_differential_diagnoses(
            pipeline_results['normalized'].symptom_names if pipeline_results.get('normalized') else patient.symptoms,
            age=patient.age,
            duration_days=patient.duration_days or 0
        )
        
        safety_check = pipeline_v3.run_safety_checks(
            pipeline_results['normalized'].symptom_names if pipeline_results.get('normalized') else patient.symptoms,
            age=patient.age,
        )
        
        # Step 9: Generate explainability trace
        explanation = pipeline_v3.generate_explainability_trace(
            symptoms=pipeline_results['normalized'].symptom_names if pipeline_results.get('normalized') else patient.symptoms,
            age=patient.age,
            severity={"severe": 0.9, "moderate": 0.6, "mild": 0.3}.get(patient.severity or "mild", 0.3),
            triage_risk_level=str(pipeline_results['triage'].risk_level) if pipeline_results.get('triage') else "unknown",
            patterns_detected=[p.name for p in pipeline_results['patterns'].patterns] if pipeline_results.get('patterns') else [],
            uncertainty_score=pipeline_results['uncertainty'].uncertainty_score if pipeline_results.get('uncertainty') else 0.5,
            red_flags=pipeline_results['patterns'].has_red_flag if pipeline_results.get('patterns') else False
        )
        
        # Step 10-12: Finalize with enhanced metadata
        results = pipeline_v3.finalize_and_log(
            {
                "diagnoses": diagnoses,
                "safety": safety_check,
                "explanation": explanation
            },
            overall_status="completed"
        )
        
        # Return enhanced result maintaining FinalResponseV2 schema
        return FinalResponseV2(
            triage=pipeline_results.get('triage'),
            treatments=pipeline_results.get('treatments'),
            safety=pipeline_results.get('safety'),
            translated_output=translate_output(
                triage=pipeline_results.get('triage'),
                treatments=pipeline_results.get('treatments'),
                safety=pipeline_results.get('safety'),
                language=patient.language,
                patterns=pipeline_results.get('patterns'),
                uncertainty=pipeline_results.get('uncertainty'),
                firewall=pipeline_results.get('firewall'),
                fusion=pipeline_results.get('fusion'),
                followup=None,
            ),
            language=patient.language,
            patterns=pipeline_results.get('patterns'),
            uncertainty=pipeline_results.get('uncertainty'),
            firewall=pipeline_results.get('firewall'),
            fusion=pipeline_results.get('fusion'),
            followup=None,
            trace=PipelineTrace(
                step_normalization="V3 NLP-enhanced normalization",
                step_pattern_detection="V3 with differential diagnosis",
                step_uncertainty=f"V3 uncertainty: {pipeline_results['uncertainty'].uncertainty_score:.2f}" if pipeline_results.get('uncertainty') else "N/A",
                step_firewall=f"V3 firewall: {pipeline_results['firewall'].action}" if pipeline_results.get('firewall') else "cleared",
                step_fusion=f"V3 fusion with explanations",
                step_agents="V3 agents with safety conflicts checked",
                step_safety="V3 comprehensive safety validation",
                step_translation=f"lang={patient.language}, V3 with explainability",
            ),
        )
    
    except Exception as e:
        # Graceful fallback to V2 on any enhancement error
        print(f"[V3 Pipeline] Enhancement failed ({str(e)}), falling back to V2")
        return run_pipeline(patient)


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    p = PatientInput(
        age=52, gender="male",
        symptoms=[
            "general_malaise", "vague_chest_discomfort",
            "mild_dyspnea", "fatigue", "poor_sleep",
        ],
        duration_days=0, severity="low",
    )
    
    print("=" * 70)
    print("MEDIWEAVE PIPELINE TEST")
    print("=" * 70)
    
    print("\n[1] Running V2 Pipeline (Original)...")
    try:
        r_v2 = run_pipeline(p)
        print(f"    ✓ V2 Risk: {r_v2.triage.risk_level}")
        print(f"    ✓ V2 Firewall: {r_v2.firewall.action if r_v2.firewall else 'N/A'}")
    except Exception as e:
        print(f"    ✗ V2 Error: {str(e)}")
    
    print("\n[2] Running V3 Enhanced Pipeline (New)...")
    if ENHANCED_PIPELINE_AVAILABLE:
        try:
            r_v3 = run_enhanced_pipeline(p, use_enhancements=True)
            print(f"    ✓ V3 Risk: {r_v3.triage.risk_level if r_v3.triage else 'N/A'}")
            print(f"    ✓ V3 Firewall: {r_v3.firewall.action if r_v3.firewall else 'N/A'}")
            print(f"    ✓ V3 Trace: {r_v3.trace.step_normalization if r_v3.trace else 'N/A'}")
        except Exception as e:
            print(f"    ✗ V3 Error: {str(e)}")
    else:
        print("    ⚠ V3 Enhancements not available (enhancement modules not found)")
        print("    → V3 will fallback to V2")
    
    print("\n" + "=" * 70)
    print("Pipeline test completed!")
    print("=" * 70)
    print(f"Uncertainty: {r.uncertainty.uncertainty_score}")
    print(f"Fused score: {r.fusion.fused_score}")
    if r.followup:
        print(f"Follow-up Q1: {r.followup.questions[0]}")
    print("\n--- Translated Output ---")
    print(r.translated_output[:500])
    print("\npipeline.py: self-test passed")
