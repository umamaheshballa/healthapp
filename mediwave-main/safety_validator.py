# safety_validator.py
# Person B — MediWeave
# RULE: Never raise exceptions. Always return SafetyReport.
# Pipeline continues regardless of is_safe value.

from shared_schema import MultiSystemOutput, SafetyAlert, SafetyReport
from typing import List


# ─────────────────────────────────────────────────────────────────────────────
# CONFLICT RULE ENGINE
# Each rule is a dict:
#   trigger_systems  : which agent outputs to scan
#   drug_keywords    : words to look for in allopathy recommendations
#   herb_keywords    : words to look for in ayurveda/homeopathy recommendations
#   alert_message    : human-readable conflict description
#   alert_severity   : "low" | "medium" | "high"
# ─────────────────────────────────────────────────────────────────────────────

CONFLICT_RULES = [
    {
        "id": "RULE-01",
        "drug_keywords":  ["paracetamol", "ibuprofen", "aspirin", "naproxen", "nsaid"],
        "herb_keywords":  ["tulsi", "ginger", "giloy", "tinospora"],
        "alert_message":  (
            "NSAIDs / analgesics combined with Tulsi or Giloy may affect "
            "hepatic metabolism. Monitor liver enzymes if used concurrently."
        ),
        "alert_severity": "medium",
        "affected":       ["allopathy", "ayurveda"],
    },
    {
        "id": "RULE-02",
        "drug_keywords":  ["warfarin", "heparin", "blood thinner", "anticoagulant",
                           "clopidogrel", "rivaroxaban"],
        "herb_keywords":  ["ginger", "tulsi", "garlic", "ashwagandha", "triphala"],
        "alert_message":  (
            "Anticoagulant drugs combined with blood-thinning herbs (ginger, tulsi, garlic) "
            "may potentiate bleeding risk. Physician review required before combining."
        ),
        "alert_severity": "high",
        "affected":       ["allopathy", "ayurveda"],
    },
    {
        "id": "RULE-03",
        "drug_keywords":  ["antidepressant", "ssri", "sertraline", "fluoxetine",
                           "escitalopram", "paroxetine"],
        "herb_keywords":  ["brahmi", "ashwagandha", "shankhpushpi", "sarpagandha"],
        "alert_message":  (
            "Adaptogenic herbs (Brahmi, Ashwagandha) may interact with SSRIs — "
            "risk of serotonin syndrome. Professional consultation required."
        ),
        "alert_severity": "high",
        "affected":       ["allopathy", "ayurveda"],
    },
    {
        "id": "RULE-04",
        "drug_keywords":  ["thyroid", "levothyroxine", "thyroxine", "hypothyroid"],
        "herb_keywords":  ["ashwagandha", "brahmi", "guggul"],
        "alert_message":  (
            "Ashwagandha and Guggul can affect thyroid hormone levels. "
            "Concurrent use with thyroid medication requires monitoring."
        ),
        "alert_severity": "medium",
        "affected":       ["allopathy", "ayurveda"],
    },
    {
        "id": "RULE-05",
        "drug_keywords":  ["steroid", "prednisolone", "dexamethasone",
                           "immunosuppressant", "corticosteroid"],
        "herb_keywords":  ["giloy", "tinospora", "ashwagandha", "chyawanprash"],
        "alert_message":  (
            "Immunomodulatory herbs (Giloy, Ashwagandha) may counteract "
            "immunosuppressive drugs. Concurrent use requires physician oversight."
        ),
        "alert_severity": "high",
        "affected":       ["allopathy", "ayurveda"],
    },
    {
        "id": "RULE-06",
        "drug_keywords":  ["paracetamol", "ibuprofen", "analgesic"],
        "herb_keywords":  ["nux vomica", "arsenicum", "belladonna"],
        "alert_message":  (
            "Conventional analgesics may antidote homeopathic remedies "
            "(Nux Vomica, Arsenicum Album). Allow 2-hour gap between doses."
        ),
        "alert_severity": "low",
        "affected":       ["allopathy", "homeopathy"],
    },
    {
        "id": "RULE-07",
        "drug_keywords":  ["antihypertensive", "amlodipine", "lisinopril",
                           "beta blocker", "atenolol", "metoprolol"],
        "herb_keywords":  ["sarpagandha", "rauwolfia", "brahmi"],
        "alert_message":  (
            "Sarpagandha (Rauwolfia) has intrinsic antihypertensive activity — "
            "combining with antihypertensive drugs risks hypotension."
        ),
        "alert_severity": "high",
        "affected":       ["allopathy", "ayurveda"],
    },
    {
        "id": "RULE-08",
        "drug_keywords":  ["diabetic", "metformin", "insulin", "glipizide",
                           "hypoglycaemic", "antidiabetic"],
        "herb_keywords":  ["bitter gourd", "karela", "fenugreek", "methi",
                           "gurmar", "gymnema"],
        "alert_message":  (
            "Hypoglycaemic herbs (Karela, Fenugreek, Gurmar) combined with "
            "antidiabetic drugs risk dangerous hypoglycaemia. Blood sugar monitoring essential."
        ),
        "alert_severity": "high",
        "affected":       ["allopathy", "ayurveda"],
    },
]


def _extract_text(treatment_system) -> str:
    """Flatten all text fields of a TreatmentPlan into a single lowercase string."""
    parts = (
        [treatment_system.diagnosis]
        + treatment_system.recommendations
        + treatment_system.precautions
        + treatment_system.warnings
        + treatment_system.sources
    )
    return " ".join(parts).lower()


def run_safety_validator(treatments: MultiSystemOutput) -> SafetyReport:
    """
    Checks cross-system treatment conflicts across all three agents.

    CRITICAL RULES:
    - Never raises exceptions.
    - Always returns SafetyReport.
    - is_safe=False → warnings shown to user, pipeline continues.
    - is_safe=True  → no actionable conflicts found.
    """
    alerts: List[SafetyAlert] = []

    # Extract full text per system
    allo_text  = _extract_text(treatments.allopathy)
    ayur_text  = _extract_text(treatments.ayurveda)
    homeo_text = _extract_text(treatments.homeopathy)

    combined_text = f"{allo_text} {ayur_text} {homeo_text}"

    for rule in CONFLICT_RULES:
        try:
            drug_hit = any(kw in combined_text for kw in rule["drug_keywords"])
            herb_hit = any(kw in combined_text for kw in rule["herb_keywords"])

            if drug_hit and herb_hit:
                alerts.append(SafetyAlert(
                    issue=rule["alert_message"],
                    severity=rule["alert_severity"],
                    affected_systems=rule["affected"],
                ))
        except Exception:
            # Silently skip malformed rules — never propagate exceptions
            continue

    # Emergency flag — if any agent flagged emergency in warnings
    try:
        all_warnings = (
            treatments.allopathy.warnings
            + treatments.ayurveda.warnings
            + treatments.homeopathy.warnings
        )
        for warning in all_warnings:
            if "emergency" in warning.lower():
                alerts.append(SafetyAlert(
                    issue=f"EMERGENCY FLAG: {warning}",
                    severity="high",
                    affected_systems=["allopathy", "ayurveda", "homeopathy"],
                ))
                break  # one emergency alert is enough
    except Exception:
        pass

    # Deduplicate alerts by issue text
    seen = set()
    unique_alerts = []
    for alert in alerts:
        if alert.issue not in seen:
            seen.add(alert.issue)
            unique_alerts.append(alert)

    return SafetyReport(
        is_safe=len(unique_alerts) == 0,
        alerts=unique_alerts,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import TreatmentPlan

    def _plan(system, recs, warnings=None):
        return TreatmentPlan(
            system=system,
            diagnosis=f"Test diagnosis for {system}",
            recommendations=recs,
            precautions=[],
            warnings=warnings or [],
        )

    # Test 1: No conflicts — should be safe
    safe_output = MultiSystemOutput(
        allopathy=_plan("allopathy",   ["Rest and hydration", "Paracetamol 500mg"]),
        ayurveda=_plan("ayurveda",     ["Tulsi tea", "Light diet"]),
        homeopathy=_plan("homeopathy", ["Gelsemium 30C", "Warm water"]),
    )
    result = run_safety_validator(safe_output)
    # Note: paracetamol + tulsi triggers RULE-01 (medium severity) — expected
    print(f"Test 1 — is_safe: {result.is_safe}, alerts: {len(result.alerts)}")
    for a in result.alerts:
        print(f"  ⚠️  [{a.severity.upper()}] {a.issue[:70]}...")

    # Test 2: High-risk combination — anticoagulant + ginger
    conflict_output = MultiSystemOutput(
        allopathy=_plan("allopathy",   ["Warfarin 5mg daily", "Monitor INR"]),
        ayurveda=_plan("ayurveda",     ["Ginger decoction twice daily", "Tulsi tea"]),
        homeopathy=_plan("homeopathy", ["Arnica 30C for bruising"]),
    )
    result2 = run_safety_validator(conflict_output)
    assert result2.is_safe == False, "Expected conflict detected"
    assert any("bleeding" in a.issue.lower() for a in result2.alerts)
    print(f"\nTest 2 — is_safe: {result2.is_safe}, alerts: {len(result2.alerts)}")
    for a in result2.alerts:
        print(f"  🔴 [{a.severity.upper()}] {a.issue[:70]}...")

    # Test 3: Emergency flag propagation
    emergency_output = MultiSystemOutput(
        allopathy=_plan("allopathy",   ["Call emergency services"],
                         ["EMERGENCY — Immediate hospitalization required."]),
        ayurveda=_plan("ayurveda",     ["Supportive care only"]),
        homeopathy=_plan("homeopathy", ["Aconite 30C for shock"]),
    )
    result3 = run_safety_validator(emergency_output)
    assert any("EMERGENCY" in a.issue for a in result3.alerts)
    print(f"\nTest 3 — Emergency flag: {result3.is_safe}, alerts: {len(result3.alerts)}")
    for a in result3.alerts:
        print(f"  🚨 [{a.severity.upper()}] {a.issue[:70]}...")

    print("\n✅ Safety validator all tests passed.")
