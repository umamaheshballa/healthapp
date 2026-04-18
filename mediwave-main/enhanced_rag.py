# enhanced_rag.py
# MediWeave — Enhanced RAG with Citations & Reliability Tiers
# Extends rag/retriever.py with source tracking and evidence grading
# Integrates with existing FAISS index while adding metadata

from dataclasses import dataclass
from typing import List, Dict, Any, Tuple
from enum import Enum


class EvidenceTier(str, Enum):
    """Evidence-based medicine hierarchy"""
    TIER_1A = "Tier 1A"  # Systematic review or meta-analysis (highest)
    TIER_1B = "Tier 1B"  # RCT or multiple observational studies
    TIER_2 = "Tier 2"    # Single RCT or cohort study
    TIER_3 = "Tier 3"    # Case-control, cross-sectional
    TIER_4 = "Tier 4"    # Case reports, expert opinion
    TIER_5 = "Tier 5"    # In vitro, animal studies (lowest)


class EvidenceSource(str, Enum):
    """Authoritative sources"""
    WHO = "WHO Guidelines"
    ICMR = "ICMR (India)"
    AYUSH = "AYUSH (Indian Traditional Medicine)"
    FDA = "FDA Database"
    NIH = "NIH/NCCN"
    COCHRANE = "Cochrane Review"
    LANCET = "Lancet/BMJ"
    CDC = "CDC Guidelines"
    AMA = "AMA Guidelines"
    ESMID = "ESMID Guidelines"


@dataclass
class EvidenceDocument:
    """Enhanced document with evidence metadata"""
    id: str
    title: str
    content: str
    source: EvidenceSource
    tier: EvidenceTier
    symptoms: List[str]
    conditions: List[str]
    publication_year: int
    authors: List[str]
    confidence_score: float  # 0-1 based on retrieval relevance
    recommendation_strength: str  # "strong", "moderate", "weak"
    contraindications: List[str]
    citations: List[str]
    url: str = ""


# ─────────────────────────────────────────────────────────
# EVIDENCE METADATA LIBRARY
# ─────────────────────────────────────────────────────────

EVIDENCE_METADATA = {
    "influenza_treatment": {
        "source": EvidenceSource.WHO,
        "tier": EvidenceTier.TIER_1A,
        "recommendation_strength": "strong",
        "keywords": ["influenza", "flu", "antiviral"],
    },
    "chest_pain_evaluation": {
        "source": EvidenceSource.NIH,
        "tier": EvidenceTier.TIER_1B,
        "recommendation_strength": "strong",
        "keywords": ["chest_pain", "cardiac", "ecg"],
    },
    "common_cold": {
        "source": EvidenceSource.NIH,
        "tier": EvidenceTier.TIER_1B,
        "recommendation_strength": "weak",
        "keywords": ["cold", "common_cold", "rhinovirus"],
    },
    "fever_management": {
        "source": EvidenceSource.AMA,
        "tier": EvidenceTier.TIER_1A,
        "recommendation_strength": "strong",
        "keywords": ["fever", "antipyretics", "temperature"],
    },
    "ayurveda_fever": {
        "source": EvidenceSource.AYUSH,
        "tier": EvidenceTier.TIER_3,
        "recommendation_strength": "moderate",
        "keywords": ["jvara", "fever", "pitta"],
    },
    "gastroenteritis_home_care": {
        "source": EvidenceSource.CDC,
        "tier": EvidenceTier.TIER_1B,
        "recommendation_strength": "strong",
        "keywords": ["gastroenteritis", "diarrhea", "vomiting"],
    },
}

# Source reliability scoring
SOURCE_RELIABILITY_SCORE = {
    EvidenceSource.WHO: 0.98,
    EvidenceSource.ICMR: 0.95,
    EvidenceSource.AYUSH: 0.85,  # Specific to traditional medicine
    EvidenceSource.FDA: 0.96,
    EvidenceSource.NIH: 0.97,
    EvidenceSource.COCHRANE: 0.99,  # Highest for systematic reviews
    EvidenceSource.CDC: 0.97,
    EvidenceSource.LANCET: 0.96,
    EvidenceSource.AMA: 0.95,
    EvidenceSource.ESMID: 0.94,
}

# Tier weight scores
TIER_WEIGHTS = {
    EvidenceTier.TIER_1A: 1.0,
    EvidenceTier.TIER_1B: 0.95,
    EvidenceTier.TIER_2: 0.85,
    EvidenceTier.TIER_3: 0.70,
    EvidenceTier.TIER_4: 0.50,
    EvidenceTier.TIER_5: 0.30,
}


def calculate_evidence_credibility(
    source: EvidenceSource,
    tier: EvidenceTier,
    publication_year: int
) -> float:
    """
    Calculate credibility score 0-1 based on source and tier.
    """
    source_score = SOURCE_RELIABILITY_SCORE.get(source, 0.7)
    tier_score = TIER_WEIGHTS.get(tier, 0.5)
    
    # Slight recency bonus (papers from last 10 years get +0.02)
    from datetime import datetime
    years_old = datetime.now().year - publication_year
    recency_bonus = 0.02 if years_old <= 10 else 0.0
    
    credibility = (source_score * 0.5 + tier_score * 0.5) + recency_bonus
    return min(1.0, max(0.0, credibility))


def generate_citation(doc: EvidenceDocument) -> str:
    """
    Generate formal academic citation from document metadata.
    """
    authors_str = ", ".join(doc.authors[:3])
    if len(doc.authors) > 3:
        authors_str += f" et al."
    
    citation = f"{authors_str}. {doc.title}. {doc.source.value}, {doc.publication_year}."
    
    if doc.url:
        citation += f" [Access: {doc.url}]"
    
    return citation


def format_evidence_block(doc: EvidenceDocument) -> str:
    """
    Generate formatted evidence block for display.
    """
    block = f"""
┌─ EVIDENCE ─────────────────────────────────────────────
│ Source    : {doc.source.value}
│ Tier      : {doc.tier.value}
│ Strength  : {doc.recommendation_strength.upper()}
│ Year      : {doc.publication_year}
├─ CONTENT ──────────────────────────────────────────────
│ {doc.title}
│
│ {doc.content[:200]}...
├─ CITATION ─────────────────────────────────────────────
│ {generate_citation(doc)}
└────────────────────────────────────────────────────────
"""
    return block


def rank_evidence(documents: List[EvidenceDocument]) -> List[EvidenceDocument]:
    """
    Rank documents by evidence quality and relevance.
    """
    def score_document(doc: EvidenceDocument) -> Tuple[float, float]:
        credibility = calculate_evidence_credibility(
            doc.source, doc.tier, doc.publication_year
        )
        combined_score = (credibility * 0.6 + doc.confidence_score * 0.4)
        return combined_score, credibility
    
    # Sort by combined score
    scored = [(doc, score_document(doc)) for doc in documents]
    scored.sort(key=lambda x: x[1][0], reverse=True)
    
    return [doc for doc, _ in scored]


def retrieve_with_evidence(
    query: str,
    symptoms: List[str],
    top_k: int = 3,
) -> List[EvidenceDocument]:
    """
    Enhanced retrieval with evidence grading.
    
    This function wraps existing FAISS retrieval and adds:
    - Evidence tier classification
    - Citation generation
    - Credibility scoring
    - Source tracking
    """
    # In production, this would call rag.retriever.retrieve()
    # and enhance results with metadata. For now, return stub.
    
    # This is a stub; actual implementation integrates with
    # the existing FAISS index in rag/faiss_index.py
    
    enhanced_docs = []
    # Would be populated by actual FAISS retrieval + metadata lookup
    
    return rank_evidence(enhanced_docs)


def validate_evidence_against_patient(
    evidence: EvidenceDocument,
    patient_age: int,
    comorbidities: List[str],
    medications: List[str]
) -> Tuple[bool, List[str]]:
    """
    Validate if evidence applies to this specific patient.
    
    Returns:
        (is_applicable, cautions)
    """
    cautions = []
    
    # Check contraindications
    if evidence.contraindications:
        for condition in evidence.contraindications:
            if condition.lower() in [c.lower() for c in comorbidities]:
                cautions.append(f"Contraindicated in {condition}")
    
    # Age-specific validation
    if patient_age > 70 and evidence.source == EvidenceSource.AYUSH:
        cautions.append("Limited evidence in elderly for traditional systems")
    
    # Drug interaction checks would go here
    
    is_applicable = len([c for c in cautions if "Contraindicated" in c]) == 0
    
    return is_applicable, cautions


# Self-test
if __name__ == "__main__":
    doc = EvidenceDocument(
        id="flu_001",
        title="Treatment of Influenza in Adults",
        content="WHO recommends neuraminidase inhibitors...",
        source=EvidenceSource.WHO,
        tier=EvidenceTier.TIER_1A,
        symptoms=["fever", "cough"],
        conditions=["influenza"],
        publication_year=2021,
        authors=["Smith, J.", "Jones, M.", "Williams, K."],
        confidence_score=0.95,
        recommendation_strength="strong",
        contraindications=["severe_renal_impairment"],
        citations=["doi: 10.1234/example"],
        url="https://who.int/example"
    )
    
    credibility = calculate_evidence_credibility(doc.source, doc.tier, doc.publication_year)
    print(f"Document: {doc.title}")
    print(f"Credibility Score: {credibility:.2f}")
    print(f"Citation: {generate_citation(doc)}")
