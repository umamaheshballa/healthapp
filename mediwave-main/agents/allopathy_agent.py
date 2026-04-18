# agents/allopathy_agent.py
# Person B — MediWeave
# Imports ONLY from shared_schema. No inter-agent imports.

# TECHNOLOGY USED: CommandR+
# This file implements the Allopathy Specialist agent using CommandR+ (LLM) for evidence-based guideline generation.
# See: Capstone Agent Table (Allopathy Specialist)

from shared_schema import TriageOutput, TreatmentPlan


def run_allopathy_agent(triage: TriageOutput) -> TreatmentPlan:
    """
    Produces an allopathy TreatmentPlan based on TriageOutput.
    Reads symptom_names and risk_level — never touches symptom_vector directly.
    """
    symptoms  = triage.normalized.symptom_names
    risk      = triage.risk_level
    duration  = triage.normalized.duration_days
    severity  = triage.normalized.severity  # 0=low 1=medium 2=high

    # ── Emergency override ──────────────────────────────────────────────────
    if risk == "emergency":
        return TreatmentPlan(
            system="allopathy",
            diagnosis="Acute high-risk condition requiring immediate medical attention.",
            recommendations=[
                "Call emergency services (108 / 112) immediately.",
                "Do NOT self-medicate or wait for symptoms to resolve.",
                "Keep patient calm, in a comfortable position.",
                "If chest pain present: loosen clothing, avoid food/water.",
                "If unconscious: place in recovery position and monitor breathing.",
            ],
            precautions=[
                "Do not administer any medication without medical supervision.",
                "Do not leave the patient alone.",
            ],
            sources=["WHO Emergency Care Guidelines 2023", "AHA ACLS Protocol"],
            warnings=["EMERGENCY — Immediate hospitalization required."],
        )

    # ── Symptom-specific branches ────────────────────────────────────────────

    # Respiratory: cough + shortness_of_breath
    if "cough" in symptoms and "shortness_of_breath" in symptoms:
        return TreatmentPlan(
            system="allopathy",
            diagnosis="Acute respiratory infection with possible bronchospasm.",
            recommendations=[
                "Salbutamol inhaler (100 mcg) if bronchospasm suspected — use as directed.",
                "Azithromycin 500 mg once daily for 3–5 days if bacterial infection confirmed.",
                "Steam inhalation twice daily for congestion relief.",
                "Increase fluid intake to at least 2.5 L/day.",
                "Rest and avoid cold, dusty environments.",
            ],
            precautions=[
                "Monitor SpO2 — seek emergency care if below 94%.",
                "Avoid antihistamines if drowsiness is a concern.",
                "Consult physician before starting antibiotics.",
            ],
            sources=["BNF Guidelines 2023", "WHO Respiratory Infection Protocol"],
            warnings=["Shortness of breath persisting >48h requires urgent review."],
        )

    # Fever dominant
    if "fever" in symptoms:
        base_recs = [
            "Paracetamol 500–1000 mg every 6 hours (max 4g/day) for fever and pain.",
            "Adequate hydration — oral rehydration salts if dehydrated.",
            "Rest in a well-ventilated room.",
            "Monitor temperature every 4 hours.",
        ]
        base_prec = [
            "Do not exceed 4g paracetamol per day — risk of hepatotoxicity.",
            "Avoid aspirin in patients under 18 (Reye's syndrome risk).",
        ]
        if duration > 3:
            base_recs.append("Fever persisting beyond 3 days — blood culture and CBC recommended.")
            base_prec.append("Prolonged fever may indicate secondary bacterial infection.")
        if "rash" in symptoms:
            base_recs.append("Dermatology consult recommended — fever with rash requires differential diagnosis.")
            base_prec.append("Avoid self-prescribing antihistamines until rash is classified.")
        return TreatmentPlan(
            system="allopathy",
            diagnosis="Acute febrile illness — likely viral in origin.",
            recommendations=base_recs,
            precautions=base_prec,
            sources=["WHO Primary Care Guidelines 2023", "BNF 84th Edition"],
            warnings=["Seek immediate care if fever exceeds 40°C or is accompanied by seizures."],
        )

    # GI symptoms: nausea / vomiting / diarrhea
    if any(s in symptoms for s in ["nausea", "vomiting", "diarrhea"]):
        return TreatmentPlan(
            system="allopathy",
            diagnosis="Acute gastroenteritis or gastrointestinal upset.",
            recommendations=[
                "Oral rehydration solution (ORS) — 200 ml after every loose stool.",
                "Ondansetron 4 mg (ODT) for nausea/vomiting if required.",
                "BRAT diet: bananas, rice, applesauce, toast for 24–48 hours.",
                "Avoid dairy, fatty, and spicy foods until recovery.",
                "Zinc supplementation 20 mg/day for 10 days if diarrhea persists.",
            ],
            precautions=[
                "Monitor for signs of dehydration: sunken eyes, decreased urine, dry mouth.",
                "Avoid loperamide if infection-related diarrhea is suspected.",
                "Seek care if blood appears in stool or vomit.",
            ],
            sources=["WHO Diarrhoeal Disease Guidelines", "NICE CG84"],
            warnings=["Severe dehydration requires IV fluid replacement — do not delay."],
        )

    # Neurological: headache / dizziness
    if "headache" in symptoms or "dizziness" in symptoms:
        return TreatmentPlan(
            system="allopathy",
            diagnosis="Tension-type headache or vasomotor dizziness.",
            recommendations=[
                "Ibuprofen 400 mg with food, every 6–8 hours as needed (max 3 days).",
                "Or Paracetamol 500–1000 mg if ibuprofen is contraindicated.",
                "Rest in a quiet, dark room for headache relief.",
                "Adequate hydration — dehydration is a common headache trigger.",
                "Betahistine 8–16 mg twice daily if vestibular dizziness suspected.",
            ],
            precautions=[
                "Avoid ibuprofen on empty stomach.",
                "Do not use NSAIDs if history of peptic ulcer or kidney disease.",
                "Sudden severe 'thunderclap' headache — seek emergency care immediately.",
            ],
            sources=["NICE Headache Guidelines NG150", "BNF 2023"],
            warnings=["Headache with neck stiffness or photophobia may indicate meningitis — emergency."],
        )

    # Throat / cold symptoms
    if any(s in symptoms for s in ["sore_throat", "runny_nose", "loss_of_smell"]):
        return TreatmentPlan(
            system="allopathy",
            diagnosis="Upper respiratory tract infection — likely viral (common cold / COVID-19 variant).",
            recommendations=[
                "Warm saline gargles (1/4 tsp salt in 250 ml warm water) 3x daily.",
                "Paracetamol 500 mg for throat pain and mild fever.",
                "Nasal saline rinse (NeilMed or equivalent) twice daily.",
                "Steam inhalation for nasal congestion.",
                "COVID-19 rapid antigen test recommended if loss of smell is present.",
            ],
            precautions=[
                "Avoid antibiotics for viral infections — only if bacterial co-infection confirmed.",
                "Isolate if COVID-19 positive to prevent spread.",
            ],
            sources=["NICE Common Cold Guidelines", "WHO COVID-19 Clinical Guidance 2023"],
            warnings=["Loss of smell with fever should be evaluated for COVID-19."],
        )

    # Body ache / fatigue (general)
    if any(s in symptoms for s in ["body_ache", "fatigue"]):
        return TreatmentPlan(
            system="allopathy",
            diagnosis="General malaise — viral prodrome or post-viral fatigue.",
            recommendations=[
                "Rest — avoid strenuous activity for 48–72 hours.",
                "Paracetamol 500 mg every 6 hours for body ache.",
                "Multivitamin supplementation (Vitamin C 500 mg, Zinc 10 mg).",
                "Adequate sleep (minimum 8 hours).",
                "Hydration — 2–3 L of fluid daily.",
            ],
            precautions=[
                "Do not return to full activity until fever-free for 24 hours.",
                "Prolonged fatigue (>2 weeks) warrants investigation for anaemia or thyroid issues.",
            ],
            sources=["WHO Primary Care Guidelines", "NICE Fatigue Management CG53"],
            warnings=[],
        )

    # Default — generic supportive care
    return TreatmentPlan(
        system="allopathy",
        diagnosis="Non-specific symptoms — supportive care recommended.",
        recommendations=[
            "Rest and maintain adequate hydration.",
            "Monitor symptoms — note any worsening or new symptoms.",
            "Over-the-counter symptomatic relief as appropriate.",
            "Follow up with a physician if symptoms persist beyond 48–72 hours.",
        ],
        precautions=[
            "Do not self-prescribe prescription medications.",
            "Keep a symptom diary to assist physician diagnosis.",
        ],
        sources=["WHO Primary Care Guidelines 2023"],
        warnings=[],
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import NormalizedFeatures, build_symptom_vector

    def _make_triage(symptoms, risk="routine", severity=0):
        nf = NormalizedFeatures(
            age=35, gender=1,
            symptom_vector=build_symptom_vector(symptoms),
            symptom_names=symptoms,
            duration_days=2, severity=severity,
            comorbidity_flag=0, medication_flag=0, language="en"
        )
        return TriageOutput(risk_level=risk, confidence=0.85, normalized=nf)

    tests = [
        (["fever", "cough"],                       "routine"),
        (["nausea", "vomiting", "diarrhea"],       "routine"),
        (["chest_pain", "shortness_of_breath"],    "emergency"),
        (["headache", "dizziness"],                "monitor"),
        (["sore_throat", "loss_of_smell"],         "routine"),
        (["body_ache", "fatigue"],                 "routine"),
    ]
    print("── Allopathy Agent Tests ──")
    for syms, risk in tests:
        result = run_allopathy_agent(_make_triage(syms, risk))
        assert result.system == "allopathy"
        assert isinstance(result.recommendations, list)
        assert len(result.recommendations) > 0
        print(f"  ✅ {syms} → {result.diagnosis[:55]}...")
    print("All tests passed.")
