# rag/retriever.py
# Person B — MediWeave
# Retrieves relevant medical documents for a given symptom query.
# Supports both FAISS vector search and keyword fallback (no faiss installed).

import os
import pickle
import json
import hashlib
from typing import List, Dict

RAG_DIR    = os.path.dirname(os.path.abspath(__file__))
INDEX_PATH = os.path.join(RAG_DIR, "faiss_index.bin")
DOCS_PATH  = os.path.join(RAG_DIR, "documents.pkl")
META_PATH  = os.path.join(RAG_DIR, "index_meta.json")

EMBEDDING_DIM = 128


def _check_index_exists():
    if not os.path.exists(DOCS_PATH):
        raise FileNotFoundError(
            f"RAG documents not found at '{DOCS_PATH}'.\n"
            "Run this command first:  python rag/build_index.py"
        )


def _mock_embedding(text: str, dim: int = EMBEDDING_DIM):
    """Must match build_index.py — same deterministic hash embedding."""
    import numpy as np
    seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**31)
    rng  = np.random.RandomState(seed)
    vec  = rng.randn(dim).astype("float32")
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def _keyword_retrieve(query: str, documents: List[Dict], top_k: int) -> List[Dict]:
    """
    Fallback retrieval when FAISS is not available.
    Ranks documents by keyword overlap with query.
    """
    query_words = set(query.lower().replace("_", " ").split())
    scored = []
    for doc in documents:
        doc_words = set(doc["text"].lower().split())
        # Also check symptom tags
        symptom_words = set(s.replace("_", " ") for s in doc.get("symptoms", []))
        overlap = len(query_words & (doc_words | symptom_words))
        if overlap > 0:
            scored.append((overlap, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def retrieve(
    query: str,
    symptoms: List[str] = None,
    system_filter: str = None,
    top_k: int = 3,
) -> List[Dict]:
    """
    Retrieve top-k relevant medical documents.

    Args:
        query         : free-text query string (e.g. "fever treatment ayurveda")
        symptoms      : list of symptom names to boost recall (optional)
        system_filter : "allopathy" | "ayurveda" | "homeopathy" | None (all)
        top_k         : number of results to return

    Returns:
        List of dicts with keys: id, text, source, system, symptoms
    """
    _check_index_exists()

    with open(DOCS_PATH, "rb") as f:
        documents: List[Dict] = pickle.load(f)

    # Apply system filter before retrieval
    if system_filter:
        filtered_docs = [d for d in documents if d.get("system") == system_filter]
        if not filtered_docs:
            filtered_docs = documents  # fallback to all if filter yields nothing
    else:
        filtered_docs = documents

    # Build enriched query — append symptom names for better matching
    enriched_query = query
    if symptoms:
        enriched_query += " " + " ".join(symptoms)

    # Try FAISS first, fall back to keyword search
    try:
        import faiss
        import numpy as np

        if not os.path.exists(INDEX_PATH):
            return _keyword_retrieve(enriched_query, filtered_docs, top_k)

        full_index = faiss.read_index(INDEX_PATH)

        # If system_filter applied, rebuild a sub-index on filtered docs
        if system_filter and len(filtered_docs) < len(documents):
            # Find original indices of filtered docs
            all_ids  = [d["id"] for d in documents]
            filt_ids = [d["id"] for d in filtered_docs]
            filt_idx = [all_ids.index(fid) for fid in filt_ids if fid in all_ids]

            if filt_idx:
                # Reconstruct vectors for filtered docs
                all_vecs  = np.zeros((full_index.ntotal, EMBEDDING_DIM), dtype="float32")
                full_index.reconstruct_n(0, full_index.ntotal, all_vecs)
                sub_vecs  = all_vecs[filt_idx]
                sub_index = faiss.IndexFlatIP(EMBEDDING_DIM)
                sub_index.add(sub_vecs)
                search_index = sub_index
                search_docs  = filtered_docs
            else:
                search_index = full_index
                search_docs  = documents
        else:
            search_index = full_index
            search_docs  = documents

        query_vec = _mock_embedding(enriched_query).reshape(1, -1)
        faiss.normalize_L2(query_vec)
        k = min(top_k, search_index.ntotal)
        distances, indices = search_index.search(query_vec, k)

        results = []
        for idx in indices[0]:
            if 0 <= idx < len(search_docs):
                results.append(search_docs[idx])
        return results

    except (ImportError, Exception):
        return _keyword_retrieve(enriched_query, filtered_docs, top_k)


def retrieve_for_agent(
    triage_risk: str,
    symptom_names: List[str],
    system: str,
    top_k: int = 2,
) -> List[Dict]:
    """
    Convenience wrapper — called by agents with triage context.
    Builds a natural query from triage data and filters by system.
    """
    query = f"{system} treatment {triage_risk} {' '.join(symptom_names)}"
    return retrieve(
        query=query,
        symptoms=symptom_names,
        system_filter=system,
        top_k=top_k,
    )


# ── Self-test ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(RAG_DIR))

    # Build index first if needed
    if not os.path.exists(DOCS_PATH):
        print("Index not found — building now...")
        from rag.build_index import build_index
        build_index()

    print("── RAG Retriever Tests ──")

    # Test 1: General fever query
    results = retrieve("fever treatment", symptoms=["fever", "fatigue"])
    assert len(results) > 0, "Should return results for fever"
    print(f"  ✅ fever query → {len(results)} results")
    for r in results:
        print(f"     [{r['system'].upper()}] {r['source']}")

    # Test 2: System filter
    allo_results = retrieve("cough", system_filter="allopathy")
    assert all(r["system"] == "allopathy" for r in allo_results), \
        "All results should be allopathy"
    print(f"  ✅ allopathy filter → {len(allo_results)} allopathy-only results")

    # Test 3: Convenience wrapper
    agent_results = retrieve_for_agent(
        triage_risk="routine",
        symptom_names=["nausea", "vomiting"],
        system="homeopathy",
    )
    print(f"  ✅ retrieve_for_agent → {len(agent_results)} results")
    for r in agent_results:
        print(f"     {r['id']}: {r['text'][:60]}...")

    print("\n✅ Retriever all tests passed.")
