# decision_fusion.py
# MediWeave — Multi-Signal Decision Fusion Engine
# Fuses rule-based, ML, and RAG signals into a single risk score.

from shared_schema import (
    TriageOutput, PatternResult, UncertaintyResult, FusionResult,
)
from typing import List


# ── Fixed fusion weights ─────────────────────────────────────────────────────
RULE_WEIGHT = 0.45
ML_WEIGHT = 0.35
RAG_WEIGHT = 0.20


def run_fusion(
    triage: TriageOutput,
    patterns: PatternResult,
    uncertainty: UncertaintyResult,
    rag_docs: List[dict],
) -> FusionResult:
    """
    Fuses rule, ML, and RAG signals into a single risk assessment.
    Deterministic — same inputs always produce same outputs.
    """
    # ── RULE SCORE ────────────────────────────────────────────────────────
    rule_score = 1.0 - uncertainty.uncertainty_score
    if patterns.has_red_flag:
        rule_score = max(rule_score, 0.80)
    rule_score = round(max(0.0, min(1.0, rule_score)), 2)

    # ── ML SCORE ──────────────────────────────────────────────────────────
    ml_score = triage.confidence
    if str(triage.risk_level) == "emergency":
        ml_score = max(ml_score, 0.90)
    ml_score = round(ml_score, 2)

    # ── RAG SCORE ─────────────────────────────────────────────────────────
    doc_count = len(rag_docs)
    if doc_count == 0:
        rag_score = 0.10
    elif doc_count == 1:
        rag_score = 0.50
    elif doc_count == 2:
        rag_score = 0.70
    else:
        rag_score = 0.90

    active_symptoms = set(triage.normalized.symptom_names)
    overlap_count = sum(
        1 for doc in rag_docs
        if active_symptoms & set(doc.get("symptoms", []))
    )
    if overlap_count == 0:
        rag_score = 0.20
    rag_score = round(rag_score, 2)

    # ── FUSED SCORE ───────────────────────────────────────────────────────
    fused = round(
        RULE_WEIGHT * rule_score
        + ML_WEIGHT * ml_score
        + RAG_WEIGHT * rag_score,
        2,
    )

    # ── FUSED RISK LEVEL ──────────────────────────────────────────────────
    if fused >= 0.75:
        fused_risk = "emergency"
    elif fused >= 0.45:
        fused_risk = "monitor"
    else:
        fused_risk = "routine"

    # Never downgrade an ML emergency
    if str(triage.risk_level) == "emergency":
        fused_risk = "emergency"

    # ── DOMINANT SIGNAL ───────────────────────────────────────────────────
    contributions = {
        "rule": RULE_WEIGHT * rule_score,
        "ml": ML_WEIGHT * ml_score,
        "rag": RAG_WEIGHT * rag_score,
    }
    dominant = max(contributions, key=contributions.get)

    # ── FUSION REASONING ──────────────────────────────────────────────────
    fusion_reasoning = (
        f"Rule {rule_score}x{RULE_WEIGHT} + "
        f"ML {ml_score}x{ML_WEIGHT} + "
        f"RAG {rag_score}x{RAG_WEIGHT} = {fused} -> {fused_risk}. "
        f"Dominant signal: {dominant}."
    )

    return FusionResult(
        fused_score=fused,
        fused_risk_level=fused_risk,
        rule_score=rule_score,
        ml_score=ml_score,
        rag_score=rag_score,
        rule_weight=RULE_WEIGHT,
        ml_weight=ML_WEIGHT,
        rag_weight=RAG_WEIGHT,
        dominant_signal=dominant,
        fusion_reasoning=fusion_reasoning,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import (
        NormalizedFeatures, TriageOutput, build_symptom_vector,
    )
    from pattern_detector import detect_patterns
    from uncertainty_engine import compute_uncertainty

    syms = ["fever", "cough", "fatigue"]
    nf = NormalizedFeatures(
        age=35, gender=0,
        symptom_vector=build_symptom_vector(syms),
        symptom_names=syms, duration_days=2,
        severity=1, comorbidity_flag=0,
        medication_flag=0, language="en",
    )
    t = TriageOutput(
        risk_level="monitor", confidence=0.75, normalized=nf,
    )
    p = detect_patterns(syms)
    u = compute_uncertainty(nf, p)

    # Test with 2 relevant RAG docs
    docs = [
        {"id": "A", "text": "fever", "source": "WHO",
         "system": "allopathy", "symptoms": ["fever", "cough"]},
        {"id": "B", "text": "fatigue", "source": "BNF",
         "system": "ayurveda", "symptoms": ["fatigue"]},
    ]
    r = run_fusion(t, p, u, docs)
    assert 0.0 <= r.fused_score <= 1.0
    assert r.fused_risk_level in ["emergency", "monitor", "routine"]
    assert r.dominant_signal in ["rule", "ml", "rag"]
    assert len(r.fusion_reasoning) > 10

    # Test emergency is never downgraded
    te = TriageOutput(
        risk_level="emergency", confidence=0.95, normalized=nf,
    )
    re = run_fusion(te, p, u, docs)
    assert re.fused_risk_level == "emergency"

    print("decision_fusion: all tests passed")
