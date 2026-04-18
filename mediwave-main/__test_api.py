import sys
import json
sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient
from main import app
from shared_schema import NormalizedFeatures, TriageOutput, build_symptom_vector, RiskLevel

client = TestClient(app)

nf = NormalizedFeatures(
    age=30, gender=0,
    symptom_vector=build_symptom_vector(["fatigue", "body_ache", "shortness_of_breath"]),
    symptom_names=["fatigue", "body_ache", "shortness_of_breath"],
    raw_input="not sure what’s happening… feeling kind of off since afternoon… little heavy in body and slight discomfort somewhere upper side but not pain… also bit uneasy breathing sometimes but maybe just overthinking… didn’t sleep well yesterday",
    interpreted_symptoms=["general_malaise", "vague_chest_discomfort", "mild_dyspnea", "fatigue", "poor_sleep"],
    duration_days=0, severity=0,
    comorbidity_flag=0, medication_flag=0, language="en"
)
triage = TriageOutput(risk_level=RiskLevel.ROUTINE, confidence=0.50, normalized=nf)

print("Starting API test POST to /consult (Testing Vague Symptoms)...")
response = client.post("/consult", json=triage.model_dump())
print("STATUS CODE:", response.status_code)
if response.status_code == 200:
    print("SUCCESS! Checking output...\n")
    data = response.json()
    
    expected_fields = [
        "risk_level", "confidence", "uncertainty_score", "data_completeness",
        "symptoms", "triage_reasoning", "risk_domains", "safety_rules_triggered",
        "status", "next_step", "fallback", "evidence_status", "next_action_plan"
    ]
    
    top_1_output = {k: data.get(k) for k in expected_fields}
    with open('latest_run.json', 'w', encoding='utf-8') as f:
        f.write(json.dumps(top_1_output, indent=2))
        
    print("🔥 FINAL 'TOP 1% VERSION' OUTPUT written to latest_run.json")
    # print(data.get("translated_output", "MISSING"))
else:
    print("ERROR:", response.text)
