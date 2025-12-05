import os
from typing import List, Tuple
import faiss
import numpy as np
from ..config import get_settings
from ..ai.model_loader import get_model_loader
from ..utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()

INDEX = None
DOCS: List[str] = []


def load_index():
    global INDEX, DOCS
    if INDEX is not None:
        return INDEX
    index_path = settings.faiss_index_path
    docs_path = os.path.splitext(index_path)[0] + ".docs"
    if not os.path.exists(index_path) or not os.path.exists(docs_path):
        logger.warning("FAISS index not found; run scripts/build_faiss_index.py")
        return None
    INDEX = faiss.read_index(index_path)
    with open(docs_path, "r", encoding="utf-8") as f:
        DOCS = [line.strip() for line in f.readlines()]
    logger.info("FAISS index loaded with %d docs", len(DOCS))
    return INDEX


def search(query: str, top_k: int = 3) -> List[Tuple[str, float]]:
    index = load_index()
    loader = get_model_loader()
    if not index or not loader:
        return []
    query_vec = np.array([loader.embed(query)], dtype=np.float32)
    scores, ids = index.search(query_vec, top_k)
    results = []
    for idx, score in zip(ids[0], scores[0]):
        if idx == -1:
            continue
        results.append((DOCS[idx], float(score)))
    return results


def search_and_generate(query: str, top_k: int = 3):
    loader = get_model_loader()
    hits = search(query, top_k=top_k)
    contexts = [doc for doc, _ in hits]
    if loader and contexts:
        answer, confidence = loader.generate(query, contexts)
        sources = contexts
        return answer, confidence, sources
    return None, 0.0, []




