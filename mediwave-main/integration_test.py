#!/usr/bin/env python3
"""
Integration test - verify system works correctly end-to-end.
"""

from shared_schema import PatientInput
from pipeline import run_pipeline

print("=" * 70)
print("INTEGRATION TEST: End-to-End Pipeline")
print("=" * 70)
print()

# Test case: Patient with vague cardiac symptoms
patient = PatientInput(
    age=54,
    gender="male",
    symptoms=["general_malaise", "vague_chest_discomfort", "mild_dyspnea", "fatigue"],
    duration_days=2,
    severity="low",
    language="en"
)

print("INPUT:")
print(f"  Age: {patient.age}")
print(f"  Gender: {patient.gender}")
print(f"  Raw symptoms: {patient.symptoms}")
print(f"  Duration: {patient.duration_days} day(s)")
print(f"  Severity: {patient.severity}")
print()

# Run pipeline
print("RUNNING PIPELINE...")
result = run_pipeline(patient)

print()
print("TRIAGE PHASE:")
print(f"  ✓ Normalized symptoms: {result.triage.normalized.symptom_names}")
print(f"  ✓ Risk level: {result.triage.risk_level}")
print(f"  ✓ Confidence: {result.triage.confidence:.0%}")
print()

print("PATTERN DETECTION:")
print(f"  ✓ Dominant pattern: {result.patterns.dominant_pattern}")
print(f"  ✓ Red flag detected: {result.patterns.has_red_flag}")
for p in result.patterns.patterns:
    print(f"    - {p.name} (weight: {p.severity_weight:.2f})")
print()

print("UNCERTAINTY ASSESSMENT:")
print(f"  ✓ Uncertainty score: {result.uncertainty.uncertainty_score:.2f}")
print(f"  ✓ Data completeness: {result.uncertainty.data_completeness:.2f}")
print(f"  ✓ Diagnosis allowed: {result.uncertainty.diagnosis_allowed}")
print()

print("FIREWALL DECISION:")
print(f"  ✓ Status: {'BLOCKED' if not result.firewall.cleared else 'CLEARED'}")
print(f"  ✓ Rule triggered: {result.firewall.rule_triggered}")
print(f"  ✓ Action: {result.firewall.action}")
print(f"  ✓ Rules evaluated: {result.firewall.rules_evaluated}")
print()

print("DECISION FUSION:")
print(f"  ✓ Fused score: {result.fusion.fused_score:.2f}")
print(f"  ✓ Fused risk: {result.fusion.fused_risk_level}")
print()

print("DOWNSTREAM EFFECTS:")
print(f"  ✓ Treatments generated: {result.treatments is not None}")
print(f"  ✓ Follow-up generated: {result.followup is not None}")
if result.followup:
    print(f"  ✓ Follow-up questions: {len(result.followup.questions)}")
print()

print("=" * 70)
print("OUTPUT PREVIEW:")
print("=" * 70)
print(result.translated_output[:800])
print("...")
print()

# VALIDATION
print("=" * 70)
print("VALIDATION")
print("=" * 70)

checks = []

# Check 1: No phantom nausea
if 'nausea' not in result.triage.normalized.symptom_names:
    checks.append("✓ No phantom nausea in normalized symptoms")
else:
    checks.append("✗ PHANTOM NAUSEA DETECTED")

# Check 2: Correct firewall rule
if result.firewall.action == "CARDIAC_ESCALATION" and "Rule 3" in (result.firewall.rule_triggered or ""):
    checks.append("✓ Firewall correctly triggered Rule 3: CARDIAC_ESCALATION")
else:
    checks.append(f"✗ WRONG FIREWALL RULE: {result.firewall.rule_triggered}")

# Check 3: No UTF-8 garbage
if not any(g in result.translated_output for g in ['ΓÇö', 'ΓÜá', 'ΓÜò', 'Â']):
    checks.append("✓ No UTF-8 encoding garbage in output")
else:
    checks.append("✗ UTF-8 ENCODING GARBAGE IN OUTPUT")

# Check 4: System behavior
if result.firewall.cleared == False and result.treatments is None and result.followup is not None:
    checks.append("✓ System correctly blocked treatments and generated follow-up")
else:
    checks.append("✗ INCORRECT SYSTEM BEHAVIOR")

# Check 5: Pattern correctly detected
if "atypical_cardiac_silent" in result.patterns.dominant_pattern and result.patterns.has_red_flag:
    checks.append("✓ Silent cardiac pattern correctly detected with red flag")
else:
    checks.append("✗ PATTERN DETECTION ISSUE")

for check in checks:
    print(check)

print()

# Final verdict
if all("✓" in c for c in checks):
    print("=" * 70)
    print("INTEGRATION TEST: PASSED ✓")
    print("All systems working correctly")
    print("=" * 70)
else:
    print("=" * 70)
    print("INTEGRATION TEST: FAILED ✗")
    print("=" * 70)
