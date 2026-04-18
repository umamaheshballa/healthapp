# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')

from shared_schema import PatientInput
from pipeline import run_pipeline

p = PatientInput(
    age=54, gender='male',
    symptoms=['general_malaise',
              'vague_chest_discomfort',
              'mild_dyspnea', 'fatigue'],
    duration_days=2, severity='low'
)
r = run_pipeline(p)

print('=== INTEGRATION TEST RESULTS ===')
print('Symptoms mapped  :', r.triage.normalized.symptom_names)
print('Risk level       :', r.triage.risk_level)
print('Pattern dominant :', r.patterns.dominant_pattern)
print('Has red flag     :', r.patterns.has_red_flag)
print('Uncertainty      :', r.uncertainty.uncertainty_score)
print('Diagnosis allowed:', r.uncertainty.diagnosis_allowed)
print('Firewall action  :', r.firewall.action)
print('Rule triggered   :', r.firewall.rule_triggered)
print('Rules evaluated  :', r.firewall.rules_evaluated)
print('Treatments       :', r.treatments)
print('Follow-up exists :', r.followup is not None)
if r.followup:
    print('Follow-up Q1     :', r.followup.questions[0])
print()

# Fix 1 checks
assert 'Rule 3' in (r.firewall.rule_triggered or ''), (
    f'Bug 2 not fixed. Got: {r.firewall.rule_triggered}'
)
assert r.firewall.action == 'CARDIAC_ESCALATION', (
    f'Wrong action: {r.firewall.action}'
)

# Fix 2 checks
assert 'nausea' not in r.triage.normalized.symptom_names, (
    f'Bug 3 not fixed. Phantom nausea in: '
    f'{r.triage.normalized.symptom_names}'
)

# Fix 3 checks
garbage = ['\u0393\u00c7\u00f6', '\u0393\u00dca', '\u0393\u00dco', '\u00e2\u20ac\u201c', '\u00c2']
for g in garbage:
    assert g not in r.translated_output, (
        f'Bug 1 not fixed. Garbage: {g}'
    )

# System behaviour checks
assert r.firewall.cleared == False
assert r.treatments is None
assert r.followup is not None
assert len(r.followup.questions) > 0
assert r.patterns.has_red_flag == True

print('ALL 3 BUGS FIXED')
print()
print('--- OUTPUT PREVIEW ---')
print(r.translated_output[:600])
