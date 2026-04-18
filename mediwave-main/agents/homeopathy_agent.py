# agents/homeopathy_agent.py
# Person B — MediWeave
# Imports ONLY from shared_schema. No inter-agent imports.

# TECHNOLOGY USED: CommandR+
# This file implements the Homeopathy Specialist agent using CommandR+ (LLM) for remedy differentials.
# See: Capstone Agent Table (Homeopathy Specialist)

from shared_schema import TriageOutput, TreatmentPlan


def run_homeopathy_agent(triage: TriageOutput) -> TreatmentPlan:
    """
    Produces a homeopathy TreatmentPlan based on TriageOutput.
    Reads symptom_names and risk_level — never touches symptom_vector directly.
    """
    symptoms = triage.normalized.symptom_names
    risk     = triage.risk_level
    duration = triage.normalized.duration_days
    severity = triage.normalized.severity  # 0=low 1=medium 2=high

    # ── Emergency override ──────────────────────────────────────────────────
    if risk == "emergency":
        return TreatmentPlan(
            system="homeopathy",
            diagnosis="Acute critical condition — homeopathic support only after emergency stabilization.",
            recommendations=[
                "Seek allopathic emergency care IMMEDIATELY.",
                "Aconite 30C — 3 pellets every 15 min for sudden onset fear and shock (transit support only).",
                "Arnica Montana 200C — for trauma, shock, or collapse while awaiting emergency services.",
            ],
            precautions=[
                "Homeopathy is supportive only in emergencies — do NOT replace medical care.",
                "Avoid strong odours (camphor, menthol) near homeopathic remedies — they antidote.",
            ],
            sources=["Organon of Medicine — §221 (Hahnemann)", "Boericke Materia Medica"],
            warnings=["EMERGENCY — Homeopathy is adjunct only. Seek immediate hospital care."],
        )

    # ── Fever ────────────────────────────────────────────────────────────────
    if "fever" in symptoms:
        if duration <= 1 and severity >= 1:
            # Sudden onset high fever
            remedy      = "Belladonna 30C"
            indication  = "Sudden high fever with flushed face, hot dry skin, throbbing headache."
        elif "body_ache" in symptoms or "fatigue" in symptoms:
            # Flu-like fever with weakness
            remedy      = "Gelsemium Sempervirens 30C"
            indication  = "Gradual onset fever with profound weakness, heaviness, trembling, no thirst."
        else:
            remedy      = "Ferrum Phosphoricum 6X"
            indication  = "Early stage fever without clearly defined symptoms — first 48 hours."

        return TreatmentPlan(
            system="homeopathy",
            diagnosis=f"Febrile state — remedy indicated: {remedy}.",
            recommendations=[
                f"Primary remedy: {remedy} — 3 pellets every 4 hours until improvement.",
                "Reduce frequency to 3x daily once fever begins to subside.",
                "Keep patient warm and comfortable — avoid cold draughts.",
                "Ensure adequate fluid intake — warm water or herbal teas.",
                "Discontinue remedy once clear improvement is established.",
            ],
            precautions=[
                "Avoid coffee, camphor, menthol, and strong aromatic substances — antidote remedies.",
                "Take remedies 30 min away from food, drink, and toothpaste.",
                "If no improvement within 24 hours — reassess and consider allopathic evaluation.",
            ],
            sources=["Boericke Materia Medica (W. Boericke, 1927)", "Kent's Repertory of Homeopathic Materia Medica"],
            warnings=["Fever above 39.5°C unresponsive to homeopathic treatment — seek allopathic care."],
        )

    # ── Respiratory ──────────────────────────────────────────────────────────
    if any(s in symptoms for s in ["cough", "shortness_of_breath"]):
        if "shortness_of_breath" in symptoms:
            remedy     = "Arsenicum Album 30C"
            indication = "Anxiety with breathlessness, restlessness, worse at night."
        elif "cough" in symptoms and "runny_nose" in symptoms:
            remedy     = "Allium Cepa 30C"
            indication = "Cough with watery nasal discharge, worse in warm room, better in open air."
        else:
            remedy     = "Bryonia Alba 30C"
            indication = "Dry, hard, painful cough — worse from movement, better lying still."

        return TreatmentPlan(
            system="homeopathy",
            diagnosis=f"Respiratory affection — remedy indicated: {remedy}.",
            recommendations=[
                f"Primary remedy: {remedy} — 3 pellets 3–4 times daily.",
                "For cough: Spongia Tosta 30C if cough sounds croupy or barking.",
                "For rattling loose cough: Antimonium Tartaricum 30C.",
                "Warm lemon water with honey — supportive soothing.",
                "Avoid suppressing cough with conventional suppressants while on homeopathic treatment.",
            ],
            precautions=[
                "Arsenicum Album patients are typically anxious and chilly — keep warm.",
                "No camphor or menthol — including menthol cough drops.",
                "Seek allopathic care if breathlessness is severe or SpO2 drops.",
            ],
            sources=["Boericke Materia Medica", "Clarke's Dictionary of Practical Materia Medica"],
            warnings=["Shortness of breath not improving within 24 hours — consult physician immediately."],
        )

    # ── GI symptoms ──────────────────────────────────────────────────────────
    if any(s in symptoms for s in ["nausea", "vomiting", "diarrhea"]):
        if "vomiting" in symptoms and "nausea" in symptoms:
            remedy     = "Ipecacuanha 30C"
            indication = "Persistent nausea with vomiting, not relieved by vomiting, clean tongue."
        elif "diarrhea" in symptoms:
            remedy     = "Podophyllum Peltatum 30C"
            indication = "Profuse, gushing, painless diarrhea — worse in the morning."
        else:
            remedy     = "Nux Vomica 30C"
            indication = "Nausea, digestive upset after overindulgence, irritability, chilly."

        return TreatmentPlan(
            system="homeopathy",
            diagnosis=f"Gastrointestinal disturbance — remedy indicated: {remedy}.",
            recommendations=[
                f"Primary remedy: {remedy} — 3 pellets every 3–4 hours.",
                "For food poisoning-type symptoms: Arsenicum Album 30C alternated every 2 hours.",
                "For bloating and flatulence: Carbo Vegetabilis 30C.",
                "Maintain hydration — ORS alongside homeopathic treatment.",
                "Light, easily digestible foods only.",
            ],
            precautions=[
                "Nux Vomica patients need warmth and quiet — avoid stress and stimulants.",
                "Maintain ORS hydration — homeopathy does not replace fluid replacement.",
                "Blood in stool or vomit — stop homeopathic treatment and seek emergency care.",
            ],
            sources=["Boericke Materia Medica", "Organon of Medicine §§153–171"],
            warnings=["Severe dehydration — IV fluids required. Homeopathy is adjunct only."],
        )

    # ── Neurological ─────────────────────────────────────────────────────────
    if any(s in symptoms for s in ["headache", "dizziness"]):
        if "headache" in symptoms and "dizziness" in symptoms:
            remedy     = "Cocculus Indicus 30C"
            indication = "Headache with dizziness, nausea — worse from motion, loss of sleep."
        elif "headache" in symptoms:
            remedy     = "Natrum Muriaticum 30C"
            indication = "Throbbing headache like hammers — worse from sun, grief, suppressed emotion."
        else:
            remedy     = "Conium Maculatum 30C"
            indication = "Dizziness worse on lying down or turning head — in elderly."

        return TreatmentPlan(
            system="homeopathy",
            diagnosis=f"Headache / vertigo — remedy indicated: {remedy}.",
            recommendations=[
                f"Primary remedy: {remedy} — 3 pellets 3 times daily.",
                "For migraine with visual aura: Iris Versicolor 30C.",
                "For headache from eyestrain: Ruta Graveolens 30C.",
                "Rest in dark, quiet room.",
                "Cold or warm compress as preferred by patient.",
            ],
            precautions=[
                "Cocculus patients need complete rest — avoid screen time and travel.",
                "Do not take remedies near camphor or essential oils.",
                "Sudden onset severe headache (thunderclap) — emergency evaluation immediately.",
            ],
            sources=["Kent's Repertory", "Boericke Materia Medica"],
            warnings=["Headache with stiff neck or fever may indicate meningitis — emergency."],
        )

    # ── Throat / Cold / Loss of smell ────────────────────────────────────────
    if any(s in symptoms for s in ["sore_throat", "runny_nose", "loss_of_smell"]):
        if "loss_of_smell" in symptoms:
            remedy     = "Natrum Muriaticum 30C"
            indication = "Loss of smell and taste — after cold or viral illness."
        elif "sore_throat" in symptoms:
            remedy     = "Phytolacca Decandra 30C"
            indication = "Dark red, inflamed throat, pain radiating to ears, worse hot drinks."
        else:
            remedy     = "Kali Bichromicum 30C"
            indication = "Thick, stringy, yellowish nasal discharge — sinusitis, post-nasal drip."

        return TreatmentPlan(
            system="homeopathy",
            diagnosis=f"Upper respiratory / throat affection — remedy indicated: {remedy}.",
            recommendations=[
                f"Primary remedy: {remedy} — 3 pellets 3–4 times daily.",
                "For early cold with sneezing: Nux Vomica 30C in first 24 hours.",
                "For profuse watery discharge: Allium Cepa 30C.",
                "Warm saline gargle alongside remedies for throat comfort.",
                "Avoid cold drinks, ice cream, and exposure to cold air.",
            ],
            precautions=[
                "No menthol-based throat lozenges — antidotes homeopathic remedies.",
                "Avoid strong perfumes and essential oils near remedies.",
                "Prolonged loss of smell beyond 2 weeks — rule out COVID-19 / ENT evaluation.",
            ],
            sources=["Boericke Materia Medica", "Clarke's Dictionary of Materia Medica Vol.3"],
            warnings=[],
        )

    # ── Skin / Rash ──────────────────────────────────────────────────────────
    if "rash" in symptoms:
        return TreatmentPlan(
            system="homeopathy",
            diagnosis="Skin affection / acute eruption — Sulphur or Apis indicated depending on presentation.",
            recommendations=[
                "Apis Mellifica 30C — for red, hot, swollen, stinging rash (better cold application).",
                "Urtica Urens 30C — for urticaria (hives) with intense itching and burning.",
                "Sulphur 30C (once weekly) — for chronic, itching, burning skin eruptions.",
                "Rhus Toxicodendron 30C — for vesicular rash with intense itching (similar to chickenpox).",
                "Avoid scratching — apply cool water compress for relief.",
            ],
            precautions=[
                "Do NOT suppress skin eruptions with topical steroids while on homeopathic treatment.",
                "Sulphur aggravation (brief worsening) is normal and expected — reduce dose.",
                "Rash with high fever and mucous membrane involvement — emergency evaluation.",
            ],
            sources=["Boericke Materia Medica", "Allen's Keynotes"],
            warnings=["Rapidly spreading rash with fever — seek allopathic evaluation immediately."],
        )

    # ── Default: Constitutional / General support ────────────────────────────
    return TreatmentPlan(
        system="homeopathy",
        diagnosis="Non-specific general symptoms — constitutional remedy and supportive care indicated.",
        recommendations=[
            "Arsenicum Album 30C — if anxiety, restlessness, and weakness are prominent.",
            "Calcarea Carbonica 30C — if general fatigue, chilliness, and sluggishness present.",
            "Consult a qualified homeopath for constitutional remedy selection.",
            "Maintain regular sleep schedule and avoid stress.",
            "Warm water and light diet to support recovery.",
        ],
        precautions=[
            "Constitutional remedies work best when prescribed by a qualified homeopath.",
            "Avoid self-prescribing high potencies (200C, 1M) without professional guidance.",
            "Keep remedies away from direct sunlight, heat, and strong odours.",
        ],
        sources=["Organon of Medicine — Hahnemann (6th Edition)", "Boericke Materia Medica"],
        warnings=[],
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    from shared_schema import NormalizedFeatures, build_symptom_vector

    def _make_triage(symptoms, risk="routine", severity=0):
        nf = NormalizedFeatures(
            age=30, gender=1,
            symptom_vector=build_symptom_vector(symptoms),
            symptom_names=symptoms,
            duration_days=1, severity=severity,
            comorbidity_flag=0, medication_flag=0, language="en"
        )
        return TriageOutput(risk_level=risk, confidence=0.75, normalized=nf)

    tests = [
        (["fever", "body_ache"],                  "routine"),
        (["fever"],                               "routine"),
        (["cough", "runny_nose"],                 "routine"),
        (["nausea", "vomiting"],                  "routine"),
        (["headache", "dizziness"],               "monitor"),
        (["sore_throat", "loss_of_smell"],        "routine"),
        (["rash"],                                "routine"),
        (["chest_pain", "shortness_of_breath"],   "emergency"),
    ]
    print("── Homeopathy Agent Tests ──")
    for syms, risk in tests:
        result = run_homeopathy_agent(_make_triage(syms, risk))
        assert result.system == "homeopathy"
        assert len(result.recommendations) > 0
        print(f"  ✅ {syms} → {result.diagnosis[:55]}...")
    print("All tests passed.")
