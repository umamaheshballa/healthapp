# rag/build_index.py
# Person B — MediWeave
# Run ONCE before first pipeline execution to build FAISS index.
# Command: python rag/build_index.py  (from mediweave/ root)

import os
import json
import pickle
import hashlib
from typing import List, Dict

# ── Paths ────────────────────────────────────────────────────────────────────
RAG_DIR    = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(RAG_DIR, "faiss_index.bin")
DOCS_PATH  = os.path.join(RAG_DIR, "documents.pkl")
META_PATH  = os.path.join(RAG_DIR, "index_meta.json")

EMBEDDING_DIM = 128  # upgrade to 384 with sentence-transformers in production


# ─────────────────────────────────────────────────────────────────────────────
# KNOWLEDGE BASE
# Replace or extend with real WHO docs, textbooks, clinical guidelines.
# Format: { "id", "text", "source", "system", "symptoms" }
# ─────────────────────────────────────────────────────────────────────────────
KNOWLEDGE_BASE: List[Dict] = [
    # ── Allopathy ─────────────────────────────────────────────────────────────
    {
        "id": "ALLO-001",
        "text": "Fever management: Paracetamol 500–1000mg every 6 hours (max 4g/day). "
                "Ibuprofen 400mg with food as alternative. Adequate hydration essential. "
                "Seek care if fever exceeds 39.5°C or lasts more than 3 days.",
        "source": "WHO Primary Care Guidelines 2023",
        "system": "allopathy",
        "symptoms": ["fever", "headache", "body_ache"],
    },
    {
        "id": "ALLO-002",
        "text": "Acute respiratory infection: Azithromycin 500mg once daily for 3–5 days "
                "if bacterial cause confirmed. Salbutamol inhaler for bronchospasm. "
                "Monitor SpO2 — emergency if below 94%.",
        "source": "BNF Guidelines 84th Edition",
        "system": "allopathy",
        "symptoms": ["cough", "shortness_of_breath"],
    },
    {
        "id": "ALLO-003",
        "text": "Gastroenteritis treatment: Oral rehydration solution (ORS) 200ml after "
                "each loose stool. Ondansetron 4mg for vomiting. Zinc 20mg/day for 10 days. "
                "BRAT diet. Avoid dairy and fatty foods.",
        "source": "WHO Diarrhoeal Disease Guidelines",
        "system": "allopathy",
        "symptoms": ["nausea", "vomiting", "diarrhea"],
    },
    {
        "id": "ALLO-004",
        "text": "Tension headache: Ibuprofen 400mg or Paracetamol 500–1000mg. "
                "Rest in dark quiet room. Adequate hydration. "
                "Thunderclap headache — emergency evaluation.",
        "source": "NICE Headache Guidelines NG150",
        "system": "allopathy",
        "symptoms": ["headache", "dizziness"],
    },
    {
        "id": "ALLO-005",
        "text": "Upper respiratory tract infection (URTI): Warm saline gargles, "
                "nasal saline rinse. Paracetamol for symptom relief. "
                "COVID-19 test if loss of smell is present. Antibiotics not indicated for viral URTI.",
        "source": "NICE Common Cold Guidelines",
        "system": "allopathy",
        "symptoms": ["sore_throat", "runny_nose", "loss_of_smell", "cough"],
    },
    {
        "id": "ALLO-006",
        "text": "Chest pain emergency protocol: Call emergency services immediately. "
                "Aspirin 300mg chewed if cardiac cause suspected (not if allergy). "
                "ECG within 10 minutes of presentation. Do not leave patient alone.",
        "source": "AHA ACLS Protocol 2023",
        "system": "allopathy",
        "symptoms": ["chest_pain", "shortness_of_breath"],
    },
    # ── Ayurveda ──────────────────────────────────────────────────────────────
    {
        "id": "AYUR-001",
        "text": "Jwara (fever) Chikitsa: Tulsi-Ginger-Black pepper decoction 3x daily. "
                "Giloy (Tinospora cordifolia) kadha 30ml twice daily. "
                "Sudarshan Churna 3g twice daily. Light diet — moong dal khichdi.",
        "source": "Charaka Samhita — Jwara Chikitsa Chapter 3",
        "system": "ayurveda",
        "symptoms": ["fever", "fatigue"],
    },
    {
        "id": "AYUR-002",
        "text": "Kasa (cough) Chikitsa: Sitopaladi Churna 3g with honey twice daily. "
                "Trikatu Churna 500mg with honey. Nasya with Anu Taila. "
                "Avoid cold foods and drinks. Turmeric milk at bedtime.",
        "source": "Charaka Samhita — Kasa Chikitsa Chapter 18",
        "system": "ayurveda",
        "symptoms": ["cough", "runny_nose", "sore_throat"],
    },
    {
        "id": "AYUR-003",
        "text": "Atisara (diarrhea): Bilva Churna 3g with buttermilk. "
                "Kutaja bark decoction 30ml twice daily. Pomegranate (Dadimashtak Churna). "
                "Takra (medicated buttermilk) after meals. Avoid Triphala during acute diarrhea.",
        "source": "Charaka Samhita — Atisara Chikitsa Chapter 19",
        "system": "ayurveda",
        "symptoms": ["diarrhea", "nausea", "vomiting"],
    },
    {
        "id": "AYUR-004",
        "text": "Shirashoola (headache): Brahmi oil Shiro Abhyanga 3x/week. "
                "Brahmi capsule 300mg twice daily. Shankhpushpi syrup 10ml twice daily. "
                "Sarpagandha Ghan Vati at bedtime for stress headache. "
                "Anulom Vilom pranayama 10 min daily.",
        "source": "Ashtanga Hridayam — Shirashoola Chikitsa",
        "system": "ayurveda",
        "symptoms": ["headache", "dizziness"],
    },
    {
        "id": "AYUR-005",
        "text": "Rasayana (rejuvenation) general: Ashwagandha 500mg with warm milk at bedtime. "
                "Chyawanprash 1 tsp morning. Triphala 1 tsp warm water at bedtime. "
                "Dinacharya — oil pulling, tongue scraping. Sattvic diet.",
        "source": "Charaka Samhita — Rasayana Adhyaya Chapter 1",
        "system": "ayurveda",
        "symptoms": ["fatigue", "body_ache"],
    },
    # ── Homeopathy ────────────────────────────────────────────────────────────
    {
        "id": "HOMEO-001",
        "text": "Fever remedies: Belladonna 30C for sudden high fever with flushed face. "
                "Gelsemium 30C for gradual flu with weakness and no thirst. "
                "Ferrum Phos 6X for early stage fever. 3 pellets every 4 hours.",
        "source": "Boericke Materia Medica (W. Boericke 1927)",
        "system": "homeopathy",
        "symptoms": ["fever", "body_ache", "fatigue"],
    },
    {
        "id": "HOMEO-002",
        "text": "Cough and respiratory: Bryonia 30C for dry painful cough worse from movement. "
                "Allium Cepa 30C for cough with watery nasal discharge. "
                "Arsenicum Album 30C for anxiety with breathlessness worse at night.",
        "source": "Clarke's Dictionary of Practical Materia Medica Vol.1",
        "system": "homeopathy",
        "symptoms": ["cough", "shortness_of_breath", "runny_nose"],
    },
    {
        "id": "HOMEO-003",
        "text": "GI disturbances: Nux Vomica 30C for nausea after overindulgence. "
                "Ipecacuanha 30C for persistent nausea not relieved by vomiting. "
                "Podophyllum 30C for profuse painless morning diarrhea. "
                "Arsenicum Album 30C for food poisoning symptoms.",
        "source": "Boericke Materia Medica",
        "system": "homeopathy",
        "symptoms": ["nausea", "vomiting", "diarrhea"],
    },
    {
        "id": "HOMEO-004",
        "text": "Headache and dizziness: Natrum Muriaticum 30C for throbbing headache "
                "worse from sun and grief. Cocculus Indicus 30C for headache with dizziness "
                "and nausea worse from motion. Iris Versicolor 30C for migraine with visual aura.",
        "source": "Kent's Repertory of Homeopathic Materia Medica",
        "system": "homeopathy",
        "symptoms": ["headache", "dizziness"],
    },
    {
        "id": "HOMEO-005",
        "text": "Throat and cold: Phytolacca 30C for dark red throat with ear pain. "
                "Kali Bichromicum 30C for thick stringy nasal discharge. "
                "Natrum Mur 30C for loss of smell after viral illness. "
                "Avoid camphor and menthol — antidote remedies.",
        "source": "Clarke's Dictionary of Practical Materia Medica Vol.3",
        "system": "homeopathy",
        "symptoms": ["sore_throat", "runny_nose", "loss_of_smell"],
    },
    # ── Safety / Interaction ──────────────────────────────────────────────────
    {
        "id": "SAFE-001",
        "text": "Drug-herb interaction: NSAIDs (ibuprofen, aspirin) combined with Ayurvedic herbs "
                "like Tulsi and Giloy may affect hepatic cytochrome P450 enzyme metabolism. "
                "Monitor liver function if combining conventional and Ayurvedic treatments.",
        "source": "Journal of Ayurveda and Integrative Medicine 2022",
        "system": "allopathy",
        "symptoms": [],
    },
    {
        "id": "SAFE-002",
        "text": "Anticoagulant interaction: Warfarin combined with ginger, garlic or tulsi "
                "significantly potentiates anticoagulant effect with bleeding risk. "
                "INR must be closely monitored. Physician consultation mandatory.",
        "source": "WHO Drug-Herb Interaction Monograph 2021",
        "system": "allopathy",
        "symptoms": [],
    },
]


def _mock_embedding(text: str, dim: int = EMBEDDING_DIM):
    """
    Deterministic mock embedding using text hash.
    Replace with sentence-transformers in production:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        embedding = model.encode(text)
    """
    import numpy as np
    seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**31)
    rng  = np.random.RandomState(seed)
    vec  = rng.randn(dim).astype("float32")
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def build_index():
    """
    Builds FAISS index from KNOWLEDGE_BASE.
    Saves:
        rag/faiss_index.bin  — FAISS index
        rag/documents.pkl    — document records
        rag/index_meta.json  — metadata (count, dim, build time)
    """
    try:
        import faiss
        import numpy as np
    except ImportError:
        # Fallback: save documents only (retriever will use keyword search)
        print("⚠️  faiss not available — saving documents only (keyword fallback mode).")
        with open(DOCS_PATH, "wb") as f:
            pickle.dump(KNOWLEDGE_BASE, f)
        meta = {"mode": "keyword_fallback", "doc_count": len(KNOWLEDGE_BASE)}
        with open(META_PATH, "w") as f:
            json.dump(meta, f, indent=2)
        print(f"✅ Saved {len(KNOWLEDGE_BASE)} documents to {DOCS_PATH}")
        return

    import numpy as np
    import time

    print(f"Building FAISS index — {len(KNOWLEDGE_BASE)} documents, dim={EMBEDDING_DIM}...")

    embeddings = np.zeros((len(KNOWLEDGE_BASE), EMBEDDING_DIM), dtype="float32")
    for i, doc in enumerate(KNOWLEDGE_BASE):
        embeddings[i] = _mock_embedding(doc["text"])

    faiss.normalize_L2(embeddings)
    index = faiss.IndexFlatIP(EMBEDDING_DIM)  # Inner product = cosine on normalized vecs
    index.add(embeddings)

    faiss.write_index(index, INDEX_PATH)
    with open(DOCS_PATH, "wb") as f:
        pickle.dump(KNOWLEDGE_BASE, f)

    meta = {
        "doc_count":   len(KNOWLEDGE_BASE),
        "dim":         EMBEDDING_DIM,
        "index_type":  "IndexFlatIP",
        "built_at":    time.strftime("%Y-%m-%d %H:%M:%S"),
        "mode":        "faiss",
    }
    with open(META_PATH, "w") as f:
        json.dump(meta, f, indent=2)

    print(f"✅ FAISS index built — {index.ntotal} vectors")
    print(f"   Index : {INDEX_PATH}")
    print(f"   Docs  : {DOCS_PATH}")
    print(f"   Meta  : {META_PATH}")


if __name__ == "__main__":
    build_index()
