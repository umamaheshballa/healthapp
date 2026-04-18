#!/usr/bin/env python3
"""
Quick test to verify all 3 bugs are fixed.
"""

from normalizer import normalize_input
from safety_firewall import run_firewall
from shared_schema import (
    PatientInput, NormalizedFeatures, TriageOutput, 
    build_symptom_vector
)
from pattern_detector import detect_patterns
from uncertainty_engine import compute_uncertainty

print("=" * 60)
print("TESTING ALL 3 BUG FIXES")
print("=" * 60)
print()

# ─────────────────────────────────────────────────────────
# BUG 3: Phantom Nausea
# ─────────────────────────────────────────────────────────
print("TEST 1: Bug 3 - Phantom Nausea")
print("─" * 60)

p1 = PatientInput(
    age=54, gender='male',
    symptoms=['general_malaise', 'vague_chest_discomfort', 'mild_dyspnea', 'fatigue'],
    duration_days=2, severity='low'
)
r1 = normalize_input(p1)

print(f"Input symptoms: {p1.symptoms}")
print(f"Output symptoms: {r1.symptom_names}")
has_nausea = 'nausea' in r1.symptom_names
print(f"Has phantom 'nausea': {has_nausea}")

if not has_nausea and set(r1.symptom_names) == {'fatigue', 'chest_pain', 'shortness_of_breath'}:
    print("✓ BUG 3 FIXED: No phantom nausea")
    bug3_fixed = True
else:
    print("✗ BUG 3 NOT FIXED")
    bug3_fixed = False

print()

# ─────────────────────────────────────────────────────────
# BUG 2: Rule Numbering  
# ─────────────────────────────────────────────────────────
print("TEST 2: Bug 2 - Rule Numbering")
print("─" * 60)

# Use symptoms that trigger atypical_cardiac_silent pattern
syms2 = ["fatigue", "nausea", "shortness_of_breath"]
nf2 = NormalizedFeatures(
    age=54, gender=0,
    symptom_vector=build_symptom_vector(syms2),
    symptom_names=syms2, duration_days=2,
    severity=0, comorbidity_flag=0,
    medication_flag=0, language="en",
)
t2 = TriageOutput(risk_level="monitor", confidence=0.65, normalized=nf2)
p2 = detect_patterns(syms2)
u2 = compute_uncertainty(nf2, p2)
pt2 = PatientInput(
    age=54, gender='male', 
    symptoms=syms2, duration_days=2, severity='low'
)
r2 = run_firewall(t2, u2, p2, pt2)

print(f"Trigger pattern: {p2.dominant_pattern}")
print(f"Firewall action: {r2.action}")
print(f"Rule triggered: {r2.rule_triggered}")

if r2.action == "CARDIAC_ESCALATION" and "Rule 3" in (r2.rule_triggered or ""):
    print("✓ BUG 2 FIXED: Rule 3 triggered correctly")
    bug2_fixed = True
else:
    print("✗ BUG 2 NOT FIXED")
    bug2_fixed = False

print()

# ─────────────────────────────────────────────────────────
# BUG 1: UTF-8 Encoding (Check translator)
# ─────────────────────────────────────────────────────────
print("TEST 3: Bug 1 - UTF-8 Encoding")
print("─" * 60)

from translator import translate_output

output = translate_output(
    triage=t2,
    treatments=None,
    safety=None,
    language="en",
    patterns=p2,
    uncertainty=u2,
    firewall=r2,
    fusion=None,
    followup=None,
)

garbage_chars = ['ΓÇö', 'ΓÜá', 'ΓÜò', 'Â', 'â€']
has_garbage = any(g in output for g in garbage_chars)

print(f"Output length: {len(output)} chars")
print(f"Has encoding garbage: {has_garbage}")

if not has_garbage:
    print("✓ BUG 1 FIXED: No UTF-8 encoding garbage")
    bug1_fixed = True
else:
    print("✗ BUG 1 NOT FIXED")
    bug1_fixed = False

print()
print("=" * 60)
if bug1_fixed and bug2_fixed and bug3_fixed:
    print("SUCCESS: ALL 3 BUGS FIXED ✓✓✓")
    print("=" * 60)
else:
    print("FAILURE: Some bugs not fixed")
    print("=" * 60)
    if not bug1_fixed:
        print("  - Bug 1 (UTF-8) NOT FIXED")
    if not bug2_fixed:
        print("  - Bug 2 (Rule numbering) NOT FIXED")
    if not bug3_fixed:
        print("  - Bug 3 (Phantom nausea) NOT FIXED")
