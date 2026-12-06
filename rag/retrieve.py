"""
rag/retrieve.py

Given the damage report and the user's insurer, fetch the policy text the
LLM should read. Searching is always restricted to THAT insurer's documents.
"""
from __future__ import annotations

import re

from rag import ingest

# bge models work better when the *question* (not the documents) has this prefix
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

# Names a user (or a policy schedule) might use -> id used in data/manifest.csv
INSURER_ALIASES = {
    "bajaj general": "bajaj_general",
    "bajaj allianz": "bajaj_general",
    "bajaj": "bajaj_general",
    "tata aig": "tata_aig",
    "tataaig": "tata_aig",
    "shriram": "shriram_general",
    "shriram general": "shriram_general",
    "icici lombard": "icici_lombard",
    "icici": "icici_lombard",
    "iffco tokio": "iffco_tokio",
    "iffco": "iffco_tokio",
}

INSURER_DISPLAY = {
    "bajaj_general": "Bajaj General Insurance (formerly Bajaj Allianz)",
    "tata_aig": "Tata AIG General Insurance",
    "shriram_general": "Shriram General Insurance",
    "icici_lombard": "ICICI Lombard General Insurance",
    "iffco_tokio": "IFFCO-Tokio General Insurance",
}


def normalize_insurer(name: str) -> str | None:
    """'Bajaj Allianz General Insurance Co. Ltd.' -> 'bajaj_general' (or None)."""
    key = re.sub(r"[^a-z ]", " ", (name or "").lower())
    key = re.sub(r"\s+", " ", key).strip()
    for alias in sorted(INSURER_ALIASES, key=len, reverse=True):
        if alias in key:
            return INSURER_ALIASES[alias]
    return None


# ------------------------------------------------------------ query building
BASE_QUERIES = [
    "rate of depreciation on parts replaced rubber plastic fibre glass painting vehicle age",
    "deductible stated in the schedule for each and every claim own damage",
    "exclusions and general exceptions company shall not be liable",
    "notice of claim documents required and time to settle the claim",
    "total loss constructive total loss 75% of IDV",
]

DAMAGE_QUERIES = {
    "tire flat": "damage to tyres and tubes liability limited to 50% of replacement cost",
    "glass shatter": "glass parts depreciation windscreen replacement",
    "lamp broken": "headlamp tail lamp broken replacement plastic parts depreciation",
    "dent": "repair of body panel dent painting charges depreciation",
    "scratch": "repair of scratch painting charges material cost depreciation",
    "crack": "cracked part replacement plastic fibre glass depreciation",
}


def build_queries(damage_report: dict, schedule: dict | None = None) -> list[str]:
    queries = list(BASE_QUERIES)
    seen = set()
    for d in damage_report.get("damages", []):
        t = d.get("type")
        if t in DAMAGE_QUERIES and t not in seen:
            queries.append(DAMAGE_QUERIES[t])
            seen.add(t)
    for addon in (schedule or {}).get("addons", []) or []:
        queries.append(f"{addon} add-on cover benefit conditions exclusions")
    return queries


# --------------------------------------------------------------- retrieval
def retrieve(queries: list[str], insurer: str, doc_types: list[str] | None = None,
             k_per_query: int = 4, max_chunks: int = 12) -> list[dict]:
    """
    insurer   : id such as 'bajaj_general' (use normalize_insurer first).
    Returns   : [{'id','text','metadata','distance'}], best first (lower distance = closer).
    """
    col = ingest.get_collection()
    if col.count() == 0:
        raise RuntimeError("The policy library is empty. Run: python -m rag.ingest")

    where = {"insurer": insurer}
    if doc_types:
        where = {"$and": [{"insurer": insurer}, {"doc_type": {"$in": doc_types}}]}

    vectors = ingest.embed([QUERY_PREFIX + q for q in queries])
    res = col.query(query_embeddings=vectors, n_results=k_per_query, where=where)

    best: dict[str, dict] = {}
    for qi in range(len(queries)):
        for cid, doc, meta, dist in zip(res["ids"][qi], res["documents"][qi],
                                        res["metadatas"][qi], res["distances"][qi]):
            if cid not in best or dist < best[cid]["distance"]:
                best[cid] = {"id": cid, "text": doc, "metadata": meta, "distance": dist}
    return sorted(best.values(), key=lambda c: c["distance"])[:max_chunks]