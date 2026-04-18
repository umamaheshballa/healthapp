# enhanced_pipeline_integration.py
# MediWeave — Enhanced Pipeline Integration
# Shows how all new components integrate with existing pipeline
# Maintains backward compatibility while adding new capabilities

from shared_schema import PatientInput, NormalizedFeatures, TriageOutput
from nlp_intake import analyze_intake, IntakeAnalysis
from pre_triage_escalation import run_early_escalation, EscalationLevel
from differential_diagnosis import generate_differential_diagnoses
from safety_conflict_engine import run_comprehensive_safety_check
from enhanced_rag import retrieve_with_evidence, rank_evidence, EvidenceDocument
from explainability_engine import create_full_explainability_trace, generate_explainability_narrative
from feedback_learning_system import (
    PipelineExecution, store_pipeline_execution, log_event
)
from robustness_logging import (
    PipelineTracer, PipelineLogger, LogLevel, FallbackHandler
)
from adaptive_response_formatter import (
    apply_adaptive_formatter, ResponseLevel, format_for_display
)
from agent_cross_validation import (
    validate_agent_consensus, generate_consensus_report
)

from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime


class EnhancedMediWeavePipeline:
    """
    Enhanced MediWeave pipeline with all new capabilities integrated.
    
    Architecture:
    1. NLP Intake → Parse semi-structured symptoms
    2. Pre-Triage Emergency Detection → Fast-track if critical
    3. Normalization → Convert to standard form (unchanged)
    4. Triage → ML + enhanced confidence (with fallback)
    5. Pattern Detection → Existing system
    6. Differential Diagnosis → New: top 3 conditions
    7. Safety & Conflicts → Enhanced checks
    8. Orchestrator → Existing routing
    9. Agents → Existing multi-system agents
    10. Explainability → Show reasoning & contributions
    11. Evidence Retrieval → With citations & tiers
    12. Rail Translation → With enhanced output
    13. Feedback Logging → Store for learning
    """
    
    def __init__(self, case_id: str = None):
        self.case_id = case_id or f"case_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.tracer = PipelineTracer(self.case_id)
        self.logger = PipelineLogger("EnhancedMediWeave")
        self.execution_record = None
        
        self.logger.log_stage(
            LogLevel.INFO,
            "initialization",
            f"Enhanced pipeline initialized for case {self.case_id}"
        )
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 1: ENHANCED NLP INTAKE
    # ──────────────────────────────────────────────────────────────────
    
    def process_nlp_intake(
        self,
        raw_description: str
    ) -> Tuple[PatientInput, IntakeAnalysis, bool]:
        """
        Process natural language symptom description.
        
        Returns:
            (patient_input, nlp_analysis, requires_escalation)
        """
        entry = self.tracer.start_stage("nlp_intake", {"input_length": len(raw_description)})
        
        try:
            # Analyze raw text
            nlp_analysis = analyze_intake(raw_description)
            
            self.logger.log_stage(
                LogLevel.DEBUG,
                "nlp_intake",
                "NLP extraction complete",
                {
                    "symptom_count": len(nlp_analysis.extracted_symptoms),
                    "confidence": nlp_analysis.confidence,
                    "emergency_detected": nlp_analysis.context_flags.get("emergency_detected", False)
                }
            )
            
            # Create PatientInput from NLP results
            # Note: age, gender would need to be extracted or provided separately
            patient_input = PatientInput(
                age=30,  # Would come from user input or NLP
                gender="unknown",
                symptoms=nlp_analysis.extracted_symptoms,
                duration_days=nlp_analysis.duration_extraction.get("value", 1) \
                    if nlp_analysis.duration_extraction else 1,
                severity=nlp_analysis.severity_indicators.get(
                    max(nlp_analysis.severity_indicators.values(), default=0.5)
                ) or "medium",
                language="en"
            )
            
            # Check for emergency
            is_emergency = nlp_analysis.context_flags.get("emergency_detected", False)
            
            self.tracer.end_stage(entry, status="completed", output_size=len(nlp_analysis.extracted_symptoms))
            
            return patient_input, nlp_analysis, is_emergency
        
        except Exception as e:
            self.tracer.end_stage(entry, status="failed", error=str(e))
            self.logger.log_stage(LogLevel.ERROR, "nlp_intake", f"Failed: {str(e)}")
            raise
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 2: PRE-TRIAGE EMERGENCY ESCALATION
    # ──────────────────────────────────────────────────────────────────
    
    def check_early_escalation(
        self,
        symptoms: List[str],
        age: int,
        reported_severity: float
    ) -> Tuple[EscalationLevel, Dict[str, Any]]:
        """
        Check for emergency signals before full triage.
        """
        entry = self.tracer.start_stage("pre_triage_escalation", {"symptom_count": len(symptoms)})
        
        try:
            escalation = run_early_escalation(symptoms, age, reported_severity)
            
            self.logger.log_stage(
                LogLevel.INFO,
                "pre_triage_escalation",
                f"Escalation level: {escalation.level}",
                {
                    "confidence": escalation.confidence,
                    "triggered_rules": len(escalation.triggered_rules)
                }
            )
            
            if escalation.level != EscalationLevel.NORMAL:
                self.tracer.record_fallback(f"escalation_{escalation.level}")
            
            self.tracer.end_stage(entry, status="completed")
            
            return escalation.level, {
                "reasoning": escalation.reasoning,
                "recommended_action": escalation.recommended_action,
                "confidence": escalation.confidence,
                "rules": escalation.triggered_rules
            }
        
        except Exception as e:
            self.tracer.end_stage(entry, status="failed", error=str(e))
            self.logger.log_stage(LogLevel.WARNING, "pre_triage_escalation", f"Failed: {str(e)}")
            return EscalationLevel.NORMAL, {}
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 3-5: EXISTING PIPELINE (unchanged)
    # ──────────────────────────────────────────────────────────────────
    
    def run_existing_pipeline_stages(
        self,
        patient_input: PatientInput
    ) -> Dict[str, Any]:
        """
        Run existing pipeline stages (normalize, triage, pattern, etc.)
        with fallback handling.
        """
        from normalizer import normalize_input
        from triage import run_triage
        from pattern_detector import detect_patterns
        from uncertainty_engine import compute_uncertainty
        
        results = {}
        
        # Normalization (always runs, should not fail)
        entry = self.tracer.start_stage("normalization")
        try:
            normalized = normalize_input(patient_input)
            results['normalized'] = normalized
            self.tracer.end_stage(entry, status="completed")
        except Exception as e:
            self.tracer.end_stage(entry, status="failed", error=str(e))
            self.logger.log_stage(LogLevel.ERROR, "normalization", str(e))
            raise
        
        # Triage with fallback
        entry = self.tracer.start_stage("triage")
        try:
            triage, is_fallback = FallbackHandler.try_with_fallback(
                primary_func=run_triage,
                fallback_func=self._triage_fallback,
                case_id=self.case_id,
                logger=self.logger,
                args=(normalized,)
            )
            results['triage'] = triage
            if is_fallback:
                self.tracer.record_fallback("rule_based_triage")
            self.tracer.end_stage(entry, status="completed")
        except Exception as e:
            self.tracer.end_stage(entry, status="failed", error=str(e))
            raise
        
        # Pattern detection
        entry = self.tracer.start_stage("pattern_detection")
        try:
            patterns = detect_patterns(normalized.symptom_names)
            results['patterns'] = patterns
            self.tracer.end_stage(entry, status="completed")
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
            self.tracer.record_fallback("keyword_patterns")
        
        # Uncertainty
        entry = self.tracer.start_stage("uncertainty_engine")
        try:
            uncertainty = compute_uncertainty(normalized, results.get('patterns'))
            results['uncertainty'] = uncertainty
            self.tracer.end_stage(entry, status="completed")
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
        
        return results
    
    def _triage_fallback(self, normalized: NormalizedFeatures) -> TriageOutput:
        """Fallback triage using rule-based system"""
        from triage import _rule_based_triage
        return _rule_based_triage(normalized)
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 6: DIFFERENTIAL DIAGNOSIS
    # ──────────────────────────────────────────────────────────────────
    
    def generate_differential_diagnoses(
        self,
        symptoms: List[str],
        age: int,
        duration_days: int
    ) -> List[Dict[str, Any]]:
        """
        Generate differential diagnosis candidates.
        """
        entry = self.tracer.start_stage("differential_diagnosis")
        
        try:
            diagnoses = generate_differential_diagnoses(symptoms, age, duration_days, top_n=3)
            
            result = [
                {
                    "name": dx.name,
                    "probability": dx.probability,
                    "key_features": dx.key_features,
                    "evidence": dx.supporting_evidence
                }
                for dx in diagnoses
            ]
            
            self.tracer.end_stage(entry, status="completed", output_size=len(result))
            
            return result
        
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
            self.logger.log_stage(LogLevel.WARNING, "differential_diagnosis", str(e))
            return []
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 7: ENHANCED SAFETY & CONFLICTS
    # ──────────────────────────────────────────────────────────────────
    
    def run_safety_checks(
        self,
        symptoms: List[str],
        age: int,
        medications: List[str] = None,
        comorbidities: List[str] = None
    ) -> Dict[str, Any]:
        """
        Run comprehensive safety checks.
        """
        entry = self.tracer.start_stage("safety_checks")
        
        try:
            verdict = run_comprehensive_safety_check(
                symptoms=symptoms,
                medications=medications or [],
                comorbidities=comorbidities or [],
                age=age
            )
            
            result = {
                "risk_grade": verdict.risk_grade.value,
                "conflicts": len(verdict.conflicts),
                "conflicts_detail": [
                    {
                        "drug1": c.drug1,
                        "drug2": c.drug2,
                        "severity": c.severity,
                        "interaction": c.interaction
                    }
                    for c in verdict.conflicts
                ],
                "physician_review_required": verdict.requires_physician_review,
                "comorbidity_warnings": verdict.comorbidity_flags
            }
            
            self.tracer.end_stage(entry, status="completed")
            
            return result
        
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
            self.logger.log_stage(LogLevel.WARNING, "safety_checks", str(e))
            return {"risk_grade": "unknown", "errors": [str(e)]}
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 10: EXPLAINABILITY
    # ──────────────────────────────────────────────────────────────────
    
    def generate_explainability_trace(
        self,
        symptoms: List[str],
        age: int,
        severity: float,
        triage_risk_level: str,
        patterns_detected: List[str],
        uncertainty_score: float,
        red_flags: bool
    ) -> str:
        """
        Generate explainability narrative.
        """
        entry = self.tracer.start_stage("explainability")
        
        try:
            trace = create_full_explainability_trace(
                symptoms=symptoms,
                age=age,
                severity=severity,
                triage_risk_level=triage_risk_level,
                patterns_detected=patterns_detected,
                uncertainty_score=uncertainty_score,
                red_flags=red_flags
            )
            
            narrative = generate_explainability_narrative(trace)
            
            self.tracer.end_stage(entry, status="completed")
            
            return narrative
        
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
            return f"Explainability generation failed: {str(e)}"
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 11: AGENT CROSS-VALIDATION (NEW - Phase 5)
    # ──────────────────────────────────────────────────────────────────
    
    def validate_agent_recommendations(
        self,
        agent_outputs: Dict[str, Any],
        current_confidence: float = 0.5
    ) -> Dict[str, Any]:
        """
        Cross-validate recommendations from all agents.
        
        Agents remain fully independent. This layer only scores agreement
        and provides confidence modifier based on consensus.
        
        Args:
            agent_outputs: Dict with allopathy, ayurveda, homeopathy outputs
            current_confidence: Current confidence score from fusion
        
        Returns:
            Dict with consensus score, divergence analysis, confidence modifier
        """
        entry = self.tracer.start_stage("agent_cross_validation")
        
        try:
            # Validate consensus
            cross_val = validate_agent_consensus(agent_outputs, current_confidence)
            
            consensus = cross_val.consensus_score
            
            self.logger.log_stage(
                LogLevel.DEBUG,
                "agent_cross_validation",
                "Agent consensus calculated",
                {
                    "consensus_score": consensus.consensus_score,
                    "consensus_level": consensus.consensus_level.value,
                    "agreement_count": consensus.agreement_count,
                    "confidence_modifier": consensus.confidence_modifier,
                    "divergent_agents": consensus.divergent_agents,
                }
            )
            
            # Generate report
            report_str = generate_consensus_report(cross_val)
            
            self.logger.log_stage(
                LogLevel.DEBUG,
                "agent_cross_validation",
                "Consensus report generated"
            )
            
            self.tracer.end_stage(entry, status="completed")
            
            return {
                "consensus_score": consensus.consensus_score,
                "consensus_level": consensus.consensus_level.value,
                "agreement_count": consensus.agreement_count,
                "strongest_recommendation": consensus.strongest_recommendation,
                "agent_confidence_avg": consensus.agent_confidence_avg,
                "divergent_agents": consensus.divergent_agents,
                "divergence_reason": consensus.divergence_reason,
                "confidence_modifier": consensus.confidence_modifier,
                "should_escalate": cross_val.should_escalate,
                "clinical_notes": cross_val.clinical_notes,
                "validation_pass": cross_val.validation_pass,
                "report": report_str,
            }
        
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
            self.logger.log_stage(
                LogLevel.WARNING,
                "agent_cross_validation",
                f"Cross-validation failed: {str(e)}"
            )
            # Return neutral consensus on error
            return {
                "consensus_score": 0.5,
                "consensus_level": "unknown",
                "agreement_count": 0,
                "confidence_modifier": 1.0,
                "should_escalate": False,
                "validation_pass": False,
                "error": str(e),
            }
    
    # ──────────────────────────────────────────────────────────────────
    # STAGE 12: ADAPTIVE RESPONSE FORMATTING (NEW - Phase 5)
    # ──────────────────────────────────────────────────────────────────
    
    def apply_adaptive_response_format(
        self,
        full_pipeline_result: Dict[str, Any],
        response_level: Optional[ResponseLevel] = None
    ) -> Dict[str, Any]:
        """
        Apply risk-adaptive output formatting.
        
        CRITICAL: Same pipeline runs for all cases. Only output verbosity changes
        based on risk level (EMERGENCY, MODERATE, MILD).
        
        This is a pure POST-PROCESSING layer that doesn't modify pipeline logic.
        
        Args:
            full_pipeline_result: Complete result dict from all previous stages
            response_level: Optional explicit level. If not provided, determined from fusion
        
        Returns:
            Dict with formatted output ready for user display
        """
        entry = self.tracer.start_stage("adaptive_response_formatting")
        
        try:
            # Apply adaptive formatter
            formatted = apply_adaptive_formatter(full_pipeline_result, response_level)
            
            self.logger.log_stage(
                LogLevel.DEBUG,
                "adaptive_response_formatting",
                "Output formatted to adaptive level",
                {
                    "response_level": formatted.get("response_level", "UNKNOWN"),
                    "verbosity_controlled": True,
                }
            )
            
            self.tracer.end_stage(entry, status="completed")
            
            return formatted
        
        except Exception as e:
            self.tracer.end_stage(entry, status="degraded", error=str(e))
            self.logger.log_stage(
                LogLevel.WARNING,
                "adaptive_response_formatting",
                f"Formatting failed: {str(e)}"
            )
            # Fallback: return unformatted result on error
            return {
                "response_level": "ERROR",
                "error": str(e),
                "raw_result": full_pipeline_result,
            }
    
    # ──────────────────────────────────────────────────────────────────
    # FINALIZATION & LOGGING
    # ──────────────────────────────────────────────────────────────────
    
    def finalize_and_log(self, pipeline_results: Dict[str, Any], overall_status: str = "completed"):
        """
        Finalize execution and store logs.
        """
        self.tracer.finalize(status=overall_status)
        
        self.logger.log_stage(
            LogLevel.INFO,
            "pipeline_complete",
            f"Case {self.case_id} completed",
            {
                "status": overall_status,
                "total_duration_ms": self.tracer.trace_log.total_duration_ms,
                "fallbacks_used": len(self.tracer.trace_log.fallbacks_triggered),
                "errors": len(self.tracer.trace_log.errors_encountered)
            }
        )
        
        # Log metrics
        if self.tracer.trace_log.total_duration_ms > 5000:
            self.logger.log_stage(
                LogLevel.WARNING,
                "performance",
                f"Slow execution: {self.tracer.trace_log.total_duration_ms:.0f}ms"
            )
        
        # Export trace for debugging
        trace_json = self.tracer.export_json()
        
        return {
            "case_id": self.case_id,
            "status": overall_status,
            "trace": trace_json,
            "trace_log": self.tracer.trace_log
        }


# Self-test
if __name__ == "__main__":
    pipeline = EnhancedMediWeavePipeline("test_enhanced_001")
    
    # Test NLP intake
    raw_description = "I've been having severe chest pain and difficulty breathing for 2 days"
    patient_input, nlp_analysis, is_emergency = pipeline.process_nlp_intake(raw_description)
    print(f"Extracted symptoms: {nlp_analysis.extracted_symptoms}")
    print(f"Emergency detected: {is_emergency}")
    
    # Test early escalation
    escalation_level, escalation_details = pipeline.check_early_escalation(
        nlp_analysis.extracted_symptoms,
        54,
        0.8
    )
    print(f"Escalation level: {escalation_level}")
    
    # Test agent cross-validation (new Phase 5 feature)
    example_agent_outputs = {
        "allopathy": {
            "recommendations": ["Antibiotic therapy", "Rest and hydration"]
        },
        "ayurveda": {
            "recommendations": ["Herbal remedy", "Rest and dietary adjustment"]
        },
        "homeopathy": {
            "recommendations": ["Homeopathic remedy"]
        }
    }
    
    consensus = pipeline.validate_agent_recommendations(example_agent_outputs, current_confidence=0.75)
    print(f"\n--- Agent Cross-Validation (Phase 5) ---")
    print(f"Consensus Score: {consensus.get('consensus_score', 0):.2f}")
    print(f"Consensus Level: {consensus.get('consensus_level', 'unknown')}")
    print(f"Confidence Modifier: {consensus.get('confidence_modifier', 1.0):.2f}x")
    
    # Test adaptive response formatting (new Phase 5 feature)
    example_pipeline_result = {
        "triage": {"risk_level": "MODERATE", "confidence": 0.75},
        "pattern_matching": {"matched_pattern": "respiratory_symptoms"},
        "decision_fusion": {"fused_score": 0.72},
        "safety": {"verdict": "APPROVED"},
        "follow_up_questions": ["Any fever?", "Recent travel?"],
    }
    
    formatted_output = pipeline.apply_adaptive_response_format(example_pipeline_result)
    print(f"\n--- Adaptive Response Formatting (Phase 5) ---")
    print(f"Response Level: {formatted_output.get('response_level', 'UNKNOWN')}")
    print(f"Verbosity Adapted: Yes (out of {len(formatted_output)} fields)")
    
    # Finalize
    results = pipeline.finalize_and_log({"test": "data"})
    print(f"\n--- Case Finalization ---")
    print(f"Case completed: {results['case_id']}, Status: {results['status']}")
