"""
MediWeave Agent Cross-Validation Engine

Implements consensus scoring and cross-validation between independent medical agents.

CRITICAL ARCHITECTURE REQUIREMENT:
  Agents (Allopathy, Ayurveda, Homeopathy) remain FULLY INDEPENDENT.
  No cross-imports. No shared state. No agent modifications.
  
This module ONLY:
  - Receives recommendations from each agent
  - Scores agreement/divergence
  - Calculates consensus strength
  - Flags areas of disagreement
  - Returns validation metric back to pipeline

Agent Independence Maintained:
  • Each agent makes recommendations independently
  • Pipeline orchestrates agent calls in parallel
  • This module validates AFTER agents complete
  • No feedback/influence on agent logic
  • agents/* files remain untouched

Output:
  Consensus Score (0-1): Strength of agreement across agents
  Divergence Report: Areas where agents disagree
  Confidence Modifier: Adjust final confidence based on consensus
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime


# ============================================================================
# ENUMS & DATA STRUCTURES
# ============================================================================

class ConsensusLevel(str, Enum):
    """Strength of agreement between agents."""
    STRONG = "strong"      # All 3 agents agree (0.8+)
    MODERATE = "moderate"  # 2 of 3 agents agree (0.6-0.8)
    WEAK = "weak"          # Significant divergence (< 0.6)


@dataclass
class AgentRecommendation:
    """Single recommendation from one agent."""
    agent_system: str  # "allopathy", "ayurveda", "homeopathy"
    recommendation: str
    confidence: float  # 0-1
    rationale: str
    treatment_type: str  # "medication", "herb", "lifestyle", etc.


@dataclass
class AgentConsensusScore:
    """Consensus scoring between all agents."""
    consensus_score: float  # 0-1, higher = stronger agreement
    consensus_level: ConsensusLevel
    
    # Detailed scoring
    agreement_count: int  # How many agents recommend similar approach (0-3)
    strongest_recommendation: str  # Most agreed-upon treatment
    agent_confidence_avg: float  # Average confidence across agents
    
    # Divergence analysis
    divergent_agents: List[str]  # Agents that disagree
    divergence_reason: str
    recommendation_categories: Dict[str, int]  # e.g., {"medication": 2, "herb": 1}
    
    # Confidence adjustment
    confidence_modifier: float  # Adjust final confidence based on consensus
                                # 1.0 = no change, 0.8-1.2 range
    
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CrossValidationReport:
    """Complete cross-validation report."""
    agent_recommendations: List[AgentRecommendation]
    consensus_score: AgentConsensusScore
    should_escalate: bool  # Flag if high divergence warrants escalation
    clinical_notes: str
    validation_pass: bool  # Can output with confidence to user
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "agent_count": len(self.agent_recommendations),
            "consensus_score": self.consensus_score.consensus_score,
            "consensus_level": self.consensus_score.consensus_level.value,
            "strongest_recommendation": self.consensus_score.strongest_recommendation,
            "divergent_agents": self.consensus_score.divergent_agents,
            "divergence_reason": self.consensus_score.divergence_reason,
            "confidence_modifier": self.consensus_score.confidence_modifier,
            "should_escalate": self.should_escalate,
            "clinical_notes": self.clinical_notes,
            "validation_pass": self.validation_pass,
            "timestamp": self.consensus_score.timestamp,
        }


# ============================================================================
# AGENT RECOMMENDATION EXTRACTION
# ============================================================================

def extract_agent_recommendations(
    agent_outputs: Dict[str, Any]
) -> List[AgentRecommendation]:
    """
    Extract recommendations from all agents into standardized format.
    
    Handles variable agent output schemas by converting to common format.
    
    Args:
        agent_outputs: Dict with keys "allopathy", "ayurveda", "homeopathy"
                      Values: agent output dicts with recommendations
    
    Returns:
        List[AgentRecommendation] standardized across systems
    """
    recommendations = []
    
    for system_name in ["allopathy", "ayurveda", "homeopathy"]:
        agent_output = agent_outputs.get(system_name, {})
        
        # Handle case where agent didn't output anything
        if not agent_output:
            continue
        
        # Extract recommendations (handling different output schemas)
        agent_recs = agent_output.get("recommendations", [])
        if isinstance(agent_recs, str):
            agent_recs = [agent_recs]
        
        # Iterate through recommendations
        for i, rec in enumerate(agent_recs):
            if isinstance(rec, str):
                # Simple string recommendation
                recommendation_str = rec
                confidence = 0.7  # Default if not specified
                rationale = f"Recommended by {system_name}"
                treatment_type = "general"
            elif isinstance(rec, dict):
                # Structured recommendation
                recommendation_str = rec.get("treatment", rec.get("recommendation", str(rec)))
                confidence = rec.get("confidence", 0.7)
                rationale = rec.get("rationale", f"Recommended by {system_name}")
                treatment_type = rec.get("type", "general")
            else:
                continue
            
            # Normalize confidence to 0-1 range
            if confidence > 1.0:
                confidence = min(confidence / 100.0, 1.0)
            
            recommendations.append(AgentRecommendation(
                agent_system=system_name,
                recommendation=str(recommendation_str).lower().strip(),
                confidence=confidence,
                rationale=str(rationale),
                treatment_type=str(treatment_type).lower(),
            ))
    
    return recommendations


# ============================================================================
# CONSENSUS CALCULATION
# ============================================================================

def _calculate_recommendation_similarity(
    rec1: str,
    rec2: str,
    similarity_threshold: float = 0.6
) -> float:
    """
    Calculate similarity between two recommendations (0-1).
    
    Uses word-overlap heuristic for quick comparison.
    
    Args:
        rec1, rec2: Recommendation strings
        similarity_threshold: Minimum overlap ratio to consider "similar"
    
    Returns:
        float: Similarity score 0-1 (1.0 = identical)
    """
    # Simple word-based similarity
    words1 = set(rec1.lower().split())
    words2 = set(rec2.lower().split())
    
    if not words1 or not words2:
        return 1.0 if rec1 == rec2 else 0.0
    
    overlap = len(words1 & words2)
    total = len(words1 | words2)
    
    return overlap / total if total > 0 else 0.0


def calculate_agent_consensus(
    recommendations: List[AgentRecommendation],
    similarity_threshold: float = 0.5
) -> AgentConsensusScore:
    """
    Calculate consensus score across agent recommendations.
    
    Algorithm:
    1. Group recommendations by similarity
    2. Find strongest agreement group
    3. Score agreement level (0-3 agents)
    4. Calculate confidence modifier
    5. Identify divergence
    
    Args:
        recommendations: List of AgentRecommendation from all agents
        similarity_threshold: Minimum overlap to consider recommendations similar
    
    Returns:
        AgentConsensusScore with detailed breakdown
    """
    if not recommendations:
        return AgentConsensusScore(
            consensus_score=0.5,
            consensus_level=ConsensusLevel.WEAK,
            agreement_count=0,
            strongest_recommendation="No recommendations provided",
            agent_confidence_avg=0.0,
            divergent_agents=[],
            divergence_reason="No agent recommendations available",
            recommendation_categories={},
            confidence_modifier=0.8,
        )
    
    # Calculate average confidence
    avg_confidence = sum(r.confidence for r in recommendations) / len(recommendations)
    
    # Group recommendations by similarity
    groups = []
    processed = set()
    
    for i, rec in enumerate(recommendations):
        if i in processed:
            continue
        
        group = [rec]
        processed.add(i)
        
        # Find similar recommendations
        for j, other in enumerate(recommendations[i+1:], i+1):
            if j in processed:
                continue
            
            similarity = _calculate_recommendation_similarity(
                rec.recommendation,
                other.recommendation,
                similarity_threshold
            )
            
            if similarity >= similarity_threshold:
                group.append(other)
                processed.add(j)
        
        groups.append(group)
    
    # Find strongest agreement group
    strongest_group = max(groups, key=len)
    agreement_count = len(strongest_group)
    strongest_recommendation = strongest_group[0].recommendation
    
    # Calculate consensus score (0-1)
    # 3 agents = 1.0, 2 agents = 0.7, 1 agent = 0.4
    consensus_mapping = {3: 1.0, 2: 0.7, 1: 0.4, 0: 0.0}
    consensus_score = consensus_mapping.get(agreement_count, 0.4)
    
    # Adjust for average confidence
    consensus_score = (consensus_score + avg_confidence) / 2.0
    
    # Determine consensus level
    if agreement_count == 3:
        consensus_level = ConsensusLevel.STRONG
    elif agreement_count == 2:
        consensus_level = ConsensusLevel.MODERATE
    else:
        consensus_level = ConsensusLevel.WEAK
    
    # Identify divergent agents
    divergent_agents = [
        r.agent_system for r in recommendations 
        if r not in strongest_group
    ]
    
    # Divergence reason
    if not divergent_agents:
        divergence_reason = "All agents recommend consistent approach"
    else:
        divergence_reason = f"{', '.join(divergent_agents)} recommend alternative approaches"
    
    # Track treatment categories
    categories = {}
    for rec in recommendations:
        categories[rec.treatment_type] = categories.get(rec.treatment_type, 0) + 1
    
    # Confidence modifier
    # STRONG consensus (0.8-1.2): Boost confidence
    # MODERATE (0.7-0.9): Slight modification
    # WEAK (0.5-0.8): Reduce confidence
    confidence_modifier_mapping = {
        ConsensusLevel.STRONG: 1.1,
        ConsensusLevel.MODERATE: 0.95,
        ConsensusLevel.WEAK: 0.75,
    }
    confidence_modifier = confidence_modifier_mapping.get(consensus_level, 0.9)
    
    return AgentConsensusScore(
        consensus_score=consensus_score,
        consensus_level=consensus_level,
        agreement_count=agreement_count,
        strongest_recommendation=strongest_recommendation,
        agent_confidence_avg=avg_confidence,
        divergent_agents=divergent_agents,
        divergence_reason=divergence_reason,
        recommendation_categories=categories,
        confidence_modifier=confidence_modifier,
    )


# ============================================================================
# CROSS-VALIDATION
# ============================================================================

def validate_agent_consensus(
    agent_outputs: Dict[str, Any],
    confidence_score: float = 0.5
) -> CrossValidationReport:
    """
    Validate and score agent consensus.
    
    MAIN ENTRY POINT FOR CROSS-VALIDATION
    
    Pipeline flow:
    1. All agents complete independently → outputs dict
    2. This function called with agent outputs + current confidence
    3. Extracts recommendations from each agent
    4. Calculates consensus score
    5. Returns validation report
    6. Pipeline applies confidence modifier to final output
    
    Args:
        agent_outputs: Dict with keys "allopathy", "ayurveda", "homeopathy"
                      Each value is agent output dict
        confidence_score: Current confidence score from earlier pipeline stage
    
    Returns:
        CrossValidationReport with consensus and validation metrics
    """
    # Extract recommendations from all agents
    recommendations = extract_agent_recommendations(agent_outputs)
    
    # Calculate consensus
    consensus = calculate_agent_consensus(recommendations)
    
    # Determine escalation flag
    should_escalate = (
        consensus.consensus_level == ConsensusLevel.WEAK 
        and len(recommendations) >= 2
    )
    
    # Clinical notes
    if consensus.consensus_level == ConsensusLevel.STRONG:
        clinical_notes = (
            f"Strong consensus: All agents recommend {consensus.strongest_recommendation}. "
            f"High confidence in unified approach."
        )
        validation_pass = True
    elif consensus.consensus_level == ConsensusLevel.MODERATE:
        clinical_notes = (
            f"Moderate consensus: Majority recommend {consensus.strongest_recommendation}. "
            f"Consider {consensus.divergence_reason}."
        )
        validation_pass = True
    else:  # WEAK
        clinical_notes = (
            f"Weak consensus: Recommendations diverge. {consensus.divergence_reason}. "
            f"Recommend specialist evaluation for final determination."
        )
        validation_pass = should_escalate is False  # Pass if not escalating
    
    return CrossValidationReport(
        agent_recommendations=recommendations,
        consensus_score=consensus,
        should_escalate=should_escalate,
        clinical_notes=clinical_notes,
        validation_pass=validation_pass,
    )


def score_recommendation_strength(
    pipeline_result: Dict[str, Any]
) -> float:
    """
    Score strength of recommendations considering consensus.
    
    Applies confidence modifier from consensus validation.
    
    Args:
        pipeline_result: Full pipeline result with agent outputs + consensus
    
    Returns:
        float: Modified confidence score (0-1)
    """
    agent_outputs = pipeline_result.get("agent_recommendations", {})
    original_confidence = pipeline_result.get("decision_fusion", {}).get("fused_score", 0.5)
    
    # Validate consensus
    cross_val = validate_agent_consensus(agent_outputs, original_confidence)
    
    # Apply modifier
    modified_confidence = original_confidence * cross_val.consensus_score.confidence_modifier
    
    # Clamp to valid range
    return max(0.0, min(1.0, modified_confidence))


# ============================================================================
# REPORTING
# ============================================================================

def generate_consensus_report(
    cross_val_report: CrossValidationReport
) -> str:
    """
    Generate human-readable consensus report.
    
    Args:
        cross_val_report: CrossValidationReport from validate_agent_consensus
    
    Returns:
        Formatted string for display or logging
    """
    consensus = cross_val_report.consensus_score
    
    lines = [
        "\n" + "="*70,
        "AGENT CROSS-VALIDATION REPORT",
        "="*70,
        f"\nConsensus Score: {consensus.consensus_score:.2f}",
        f"Consensus Level: {consensus.consensus_level.value.upper()}",
        f"Agents Agreeing: {consensus.agreement_count}/3",
        f"\nStrongest Recommendation: {consensus.strongest_recommendation}",
        f"Average Agent Confidence: {consensus.agent_confidence_avg:.2f}",
        f"\nDivergence: {consensus.divergence_reason}",
    ]
    
    if consensus.divergent_agents:
        lines.append(f"Divergent Agents: {', '.join(consensus.divergent_agents)}")
    
    lines.extend([
        f"\nConfidence Modifier: {consensus.confidence_modifier:.2f}x",
        f"Treatment Categories: {consensus.recommendation_categories}",
        f"\n{cross_val_report.clinical_notes}",
        f"\nValidation Pass: {'✓ YES' if cross_val_report.validation_pass else '✗ NO'}",
        f"Escalate to Specialist: {'✓ RECOMMENDED' if cross_val_report.should_escalate else '✗ No'}",
        "="*70 + "\n",
    ])
    
    return "\n".join(lines)


# ============================================================================
# TESTING & VALIDATION
# ============================================================================

if __name__ == "__main__":
    # Example agent outputs
    example_agent_outputs = {
        "allopathy": {
            "recommendations": [
                {
                    "treatment": "Antibiotic therapy (amoxicillin-clavulanate)",
                    "confidence": 0.85,
                    "type": "medication",
                    "rationale": "Bacterial infection suspected"
                },
                {
                    "treatment": "Rest and hydration",
                    "confidence": 0.9,
                    "type": "lifestyle"
                }
            ]
        },
        "ayurveda": {
            "recommendations": [
                {
                    "treatment": "Turmeric and ginger herbal remedy",
                    "confidence": 0.75,
                    "type": "herb",
                    "rationale": "Anti-inflammatory properties"
                },
                {
                    "treatment": "Rest and dietary adjustment",
                    "confidence": 0.8,
                    "type": "lifestyle"
                }
            ]
        },
        "homeopathy": {
            "recommendations": [
                {
                    "treatment": "Belladonna 30C",
                    "confidence": 0.6,
                    "type": "homeopathic"
                }
            ]
        }
    }
    
    # Test cross-validation
    print("TESTING AGENT CROSS-VALIDATION:")
    cross_val = validate_agent_consensus(example_agent_outputs, confidence_score=0.7)
    print(generate_consensus_report(cross_val))
    
    # Display individual recommendations
    print("\nEXTRACTED AGENT RECOMMENDATIONS:")
    for rec in cross_val.agent_recommendations:
        print(f"  [{rec.agent_system:12}] {rec.recommendation} (confidence: {rec.confidence:.2f})")
