import sys
sys.stdout.reconfigure(encoding='utf-8')

from shared_schema import PatientInput
from pipeline import run_pipeline

# ═══════════════════════════════════════════════════════════
# Patient scenario:
#   "I have been feeling really tired lately, like no energy
#    at all. Also some mild discomfort in my chest, nothing
#    major, probably just stress. Slight difficulty breathing
#    when I climb stairs. I am 54 years old. Started maybe
#    2-3 days ago."
# ═══════════════════════════════════════════════════════════

patient = PatientInput(
    age=54,
    gender="male",
    symptoms=[
        "general_malaise",          # "feeling really tired, no energy"
        "vague_chest_discomfort",   # "mild discomfort in my chest"
        "mild_dyspnea",            # "slight difficulty breathing"
        "fatigue",                  # "no energy at all"
    ],
    duration_days=2,
    severity="low",
    language="en",
)

result = run_pipeline(patient)

print("=" * 65)
print("   MEDIWEAVE V2 — PIPELINE PREVIEW")
print("=" * 65)

print("\n--- INPUT INTERPRETATION ---")
print(f"Age            : {patient.age}")
print(f"Gender         : {patient.gender}")
print(f"Raw symptoms   : {patient.symptoms}")
print(f"Mapped symptoms: {result.triage.normalized.symptom_names}")
print(f"Duration       : {patient.duration_days} days")
print(f"Severity       : {patient.severity}")

print("\n--- TRIAGE ---")
print(f"Risk level     : {result.triage.risk_level}")
print(f"Confidence     : {result.triage.confidence}")

print("\n--- PATTERN DETECTION ---")
for p in result.patterns.patterns:
    flag = " [RED FLAG]" if p.severity_weight >= 0.80 else ""
    print(f"  Pattern      : {p.name}{flag}")
    print(f"  Matched      : {p.matched_symptoms}")
    print(f"  Weight       : {p.severity_weight}")
    print(f"  Note         : {p.clinical_note}")
print(f"Dominant       : {result.patterns.dominant_pattern}")
print(f"Has red flag   : {result.patterns.has_red_flag}")

print("\n--- UNCERTAINTY ---")
print(f"Score          : {result.uncertainty.uncertainty_score}")
print(f"Completeness   : {result.uncertainty.data_completeness}")
print(f"Diagnosis OK   : {result.uncertainty.diagnosis_allowed}")
print("Factors:")
for f in result.uncertainty.uncertainty_factors:
    print(f"  - {f}")

print("\n--- SAFETY FIREWALL ---")
print(f"Cleared        : {result.firewall.cleared}")
print(f"Action         : {result.firewall.action}")
print(f"Rule triggered : {result.firewall.rule_triggered}")
print(f"Message        : {result.firewall.message}")
print("Rules evaluated:")
for r2 in result.firewall.rules_evaluated:
    print(f"  - {r2}")

print("\n--- DECISION FUSION ---")
print(f"Fused score    : {result.fusion.fused_score}")
print(f"Fused risk     : {result.fusion.fused_risk_level}")
print(f"Rule signal    : {result.fusion.rule_score} (w={result.fusion.rule_weight})")
print(f"ML signal      : {result.fusion.ml_score} (w={result.fusion.ml_weight})")
print(f"RAG signal     : {result.fusion.rag_score} (w={result.fusion.rag_weight})")
print(f"Dominant       : {result.fusion.dominant_signal}")
print(f"Reasoning      : {result.fusion.fusion_reasoning}")

print("\n--- TREATMENTS ---")
has_tx = "YES" if result.treatments else "NO (blocked by firewall)"
print(f"Generated      : {has_tx}")

if result.followup:
    print("\n--- FOLLOW-UP QUESTIONS ---")
    print(f"Priority       : {result.followup.priority}")
    print(f"Pattern basis  : {result.followup.pattern_basis}")
    for i, q in enumerate(result.followup.questions, 1):
        print(f"  Q{i}: {q}")

print("\n--- PIPELINE TRACE ---")
t = result.trace
print(f"Normalization  : {t.step_normalization}")
print(f"Pattern detect : {t.step_pattern_detection}")
print(f"Uncertainty    : {t.step_uncertainty}")
print(f"Firewall       : {t.step_firewall}")
print(f"Fusion         : {t.step_fusion}")
print(f"Agents         : {t.step_agents}")
print(f"Safety         : {t.step_safety}")
print(f"Translation    : {t.step_translation}")

print("\n" + "=" * 65)
print("   TRANSLATED OUTPUT (what the patient sees)")
print("=" * 65)
print(result.translated_output)
