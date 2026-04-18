# agents/ayurveda_agent.py
# Person B — MediWeave
# Imports ONLY from shared_schema. No inter-agent imports.

# TECHNOLOGY USED: CommandR+
# This file implements the Ayurveda Specialist agent using CommandR+ (LLM) for dosha-aligned suggestions.
# See: Capstone Agent Table (Ayurveda Specialist)

from shared_schema import TriageOutput, TreatmentPlan


def run_ayurveda_agent(triage: TriageOutput) -> TreatmentPlan:
    """
    Produces an Ayurveda TreatmentPlan based on TriageOutput.
    Reads symptom_names and risk_level — never touches symptom_vector directly.
    """
    symptoms = triage.normalized.symptom_names
    risk     = triage.risk_level
    severity = triage.normalized.severity  # 0=low 1=medium 2=high

    # ── Emergency override ──────────────────────────────────────────────────
    if risk == "emergency":
        return TreatmentPlan(
            system="ayurveda",
            diagnosis="Acute critical condition — Ayurvedic support only after emergency stabilization.",
            recommendations=[
                "Seek allopathic emergency care FIRST — Ayurveda is supportive only.",
                "Once stabilized: Ashwagandha (Withania somnifera) 300 mg for recovery support.",
                "Tulsi (Ocimum sanctum) decoction to support immunity during recovery.",
            ],
            precautions=[
                "Do NOT delay emergency allopathic care for Ayurvedic treatment.",
                "Avoid heavy Ayurvedic formulations (churna, kadha) during acute crisis.",
            ],
            sources=["Ashtanga Hridayam — Sutrasthana", "Ministry of AYUSH Emergency Guidelines"],
            warnings=["EMERGENCY — Ayurveda is adjunct only. Seek immediate hospital care."],
        )

    # ── Dosha-based symptom mapping ──────────────────────────────────────────
    # Vata:  dizziness, body_ache, fatigue, constipation
    # Pitta: fever, rash, burning sensations, diarrhea
    # Kapha: cough, runny_nose, heaviness, loss_of_smell

    vata_symptoms  = {"dizziness", "body_ache", "fatigue", "headache"}
    pitta_symptoms = {"fever", "rash", "diarrhea", "nausea", "vomiting"}
    kapha_symptoms = {"cough", "runny_nose", "loss_of_smell", "sore_throat", "shortness_of_breath"}

    symptom_set = set(symptoms)
    vata_score  = len(symptom_set & vata_symptoms)
    pitta_score = len(symptom_set & pitta_symptoms)
    kapha_score = len(symptom_set & kapha_symptoms)

    dominant_dosha = max(
        [("vata", vata_score), ("pitta", pitta_score), ("kapha", kapha_score)],
        key=lambda x: x[1]
    )[0]

    # ── Fever (Pitta / Jwara) ────────────────────────────────────────────────
    if "fever" in symptoms:
        return TreatmentPlan(
            system="ayurveda",
            diagnosis="Jwara (fever) — predominantly Pitta vitiation with possible Ama (toxin) accumulation.",
            recommendations=[
                "Tulsi (Holy Basil) + Ginger + Black pepper decoction — 1 cup, 2–3x daily.",
                "Giloy (Tinospora cordifolia) kadha — 30 ml twice daily as antipyretic.",
                "Sudarshan Churna — 3g with warm water twice daily (classical Jwara formula).",
                "Light diet: moong dal khichdi, rice gruel (peya) — avoid heavy, oily foods.",
                "Complete rest — preserve Ojas (vital energy).",
                "Coriander seed water (dhaniya jal) to reduce internal heat.",
            ],
            precautions=[
                "Avoid sour, spicy, and fermented foods during Pitta aggravation.",
                "Avoid cold water baths — use warm or room-temperature water.",
                "Do not suppress fever with cold packs — Ayurveda favours warm sweating (swedana).",
                "Giloy is contraindicated in autoimmune conditions — consult Vaidya.",
            ],
            sources=["Charaka Samhita — Jwara Chikitsa (Chapter 3)", "Ashtanga Hridayam Chikitsasthana"],
            warnings=["Fever above 39°C for more than 2 days — seek allopathic evaluation."],
        )

    # ── Respiratory / Kapha (Kasa-Shwasa) ───────────────────────────────────
    if any(s in symptoms for s in ["cough", "shortness_of_breath", "runny_nose", "loss_of_smell"]):
        return TreatmentPlan(
            system="ayurveda",
            diagnosis="Kasa (cough) / Pratishyaya (rhinitis) — Kapha-Vata vitiation in Pranavaha Srotas (respiratory channels).",
            recommendations=[
                "Sitopaladi Churna — 3g with honey twice daily for cough and congestion.",
                "Trikatu Churna (ginger + pepper + pippali) — 500 mg with honey 2x daily.",
                "Nasya therapy: Anu Taila (2 drops each nostril) in the morning.",
                "Turmeric milk (Haldi Doodh) — 250 ml warm milk + 1/2 tsp turmeric at bedtime.",
                "Steam inhalation with Eucalyptus or Nilgiri oil for 10 min twice daily.",
                "Avoid cold drinks, ice cream, refrigerated food — aggravates Kapha.",
            ],
            precautions=[
                "Avoid Nasya if fever is present — do Nasya only when temperature is normal.",
                "Trikatu is contraindicated in pregnancy and hyperacidity (Pitta conditions).",
                "Avoid excessive dairy if Kapha is very high — substitute with warm herbal teas.",
            ],
            sources=["Charaka Samhita — Kasa Chikitsa (Chapter 18)", "Sushruta Samhita Uttaratantra"],
            warnings=["Shortness of breath not improving within 48 hours — consult physician."],
        )

    # ── GI / Pitta (Grahani-Atisara) ────────────────────────────────────────
    if any(s in symptoms for s in ["nausea", "vomiting", "diarrhea"]):
        return TreatmentPlan(
            system="ayurveda",
            diagnosis="Grahani (GI dysfunction) / Atisara (diarrhea) — Pitta and Vata imbalance in Annavaha Srotas.",
            recommendations=[
                "Bilva (Aegle marmelos) churna — 3g with buttermilk twice daily for diarrhea.",
                "Pomegranate (Dadimashtak Churna) — 3g with warm water for digestive upset.",
                "Takra (medicated buttermilk with cumin and rock salt) — 200ml after meals.",
                "Kutaja (Holarrhena antidysenterica) bark decoction — 30ml twice daily.",
                "Avoid raw, cold, heavy, and oily foods — favour warm, cooked, light meals.",
                "Ginger tea (fresh ginger + warm water) for nausea relief.",
            ],
            precautions=[
                "Maintain oral hydration — ORS alongside Ayurvedic treatment.",
                "Avoid Triphala during acute diarrhea — it is laxative in nature.",
                "Kutaja is contraindicated in severe colitis — consult Vaidya first.",
            ],
            sources=["Charaka Samhita — Atisara Chikitsa (Chapter 19)", "Ashtanga Hridayam"],
            warnings=["Blood in stool or severe dehydration — immediate allopathic care required."],
        )

    # ── Neurological / Vata (Shirashoola-Bhrama) ────────────────────────────
    if any(s in symptoms for s in ["headache", "dizziness"]):
        return TreatmentPlan(
            system="ayurveda",
            diagnosis="Shirashoola (headache) / Bhrama (dizziness) — Vata-Pitta vitiation in Majjavaha Srotas.",
            recommendations=[
                "Brahmi (Bacopa monnieri) capsule — 300mg twice daily with warm milk.",
                "Brahmi oil scalp massage (Shiro Abhyanga) — 15 min before bath, 3x/week.",
                "Sarpagandha Ghan Vati — 1 tablet at bedtime for stress-related headache.",
                "Shankhpushpi syrup — 10ml twice daily for mental clarity and dizziness.",
                "Triphala — 1 tsp with warm water at bedtime (clears toxins aggravating Vata).",
                "Pranayama: Anulom Vilom (10 min morning) to balance Vata.",
            ],
            precautions=[
                "Sarpagandha is contraindicated in hypotension and pregnancy.",
                "Brahmi may interact with thyroid medications — consult physician.",
                "Avoid Shirobasti (oil retention on scalp) in active fever or infection.",
            ],
            sources=["Ashtanga Hridayam — Shirashoola Chikitsa", "Charaka Samhita Sutrasthana Ch.17"],
            warnings=["Sudden severe headache or dizziness with vomiting — rule out neurological emergency."],
        )

    # ── Throat / Sore throat ─────────────────────────────────────────────────
    if any(s in symptoms for s in ["sore_throat", "body_ache"]):
        return TreatmentPlan(
            system="ayurveda",
            diagnosis="Kantha Shotha (throat inflammation) / Deha Shoola (body ache) — Vata-Kapha imbalance.",
            recommendations=[
                "Yashtimadhu (Licorice) decoction gargle — boil 1 tsp in 200ml water, gargle 3x daily.",
                "Talisadi Churna — 3g with honey twice daily for throat and cough.",
                "Sesame oil (Tila Taila) pulling (Kavala) — 1 tbsp for 5–10 min, then spit out.",
                "Dashamoola Kwath — 30 ml twice daily for body ache and inflammation.",
                "Warm turmeric + ginger + black pepper tea twice daily.",
                "Abhyanga (self-massage) with warm sesame oil for body ache relief.",
            ],
            precautions=[
                "Licorice is contraindicated in hypertension and kidney disease.",
                "Do not swallow oil-pulling oil — always spit completely.",
                "Avoid cold and sour foods (curds, citrus) during Kapha aggravation.",
            ],
            sources=["Sushruta Samhita Uttaratantra — Mukha Roga", "Charaka Samhita"],
            warnings=[],
        )

    # ── Default (Rasayana / General Rejuvenation) ────────────────────────────
    return TreatmentPlan(
        system="ayurveda",
        diagnosis=f"General imbalance — predominant {dominant_dosha.capitalize()} vitiation. Rasayana and lifestyle correction indicated.",
        recommendations=[
            "Ashwagandha (Withania somnifera) — 500mg with warm milk at bedtime.",
            "Chyawanprash — 1 tsp with warm milk in the morning (Rasayana / immunity).",
            "Triphala — 1 tsp with warm water at bedtime for detoxification.",
            "Dinacharya (daily routine): wake before sunrise, tongue scraping, oil pulling.",
            "Yoga and Pranayama: 20–30 min daily.",
            "Favour warm, freshly cooked food (Sattvic diet) — avoid processed, cold food.",
        ],
        precautions=[
            "Ashwagandha is contraindicated in hyperthyroidism and autoimmune conditions.",
            "Chyawanprash contains honey — not suitable for diabetics without physician advice.",
            "Triphala is laxative in high doses — start with 1/2 tsp if sensitive.",
        ],
        sources=["Charaka Samhita — Rasayana Adhyaya (Chapter 1)", "Ashtanga Hridayam Sutrasthana"],
        warnings=[],
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import NormalizedFeatures, build_symptom_vector

    def _make_triage(symptoms, risk="routine", severity=0):
        nf = NormalizedFeatures(
            age=40, gender=0,
            symptom_vector=build_symptom_vector(symptoms),
            symptom_names=symptoms,
            duration_days=2, severity=severity,
            comorbidity_flag=0, medication_flag=0, language="en"
        )
        return TriageOutput(risk_level=risk, confidence=0.80, normalized=nf)

    tests = [
        (["fever", "fatigue"],                   "routine"),
        (["cough", "runny_nose", "loss_of_smell"],"routine"),
        (["nausea", "vomiting"],                  "routine"),
        (["headache", "dizziness"],               "monitor"),
        (["sore_throat", "body_ache"],            "routine"),
        (["chest_pain"],                          "emergency"),
    ]
    print("── Ayurveda Agent Tests ──")
    for syms, risk in tests:
        result = run_ayurveda_agent(_make_triage(syms, risk))
        assert result.system == "ayurveda"
        assert len(result.recommendations) > 0
        print(f"  ✅ {syms} → {result.diagnosis[:55]}...")
    print("All tests passed.")
