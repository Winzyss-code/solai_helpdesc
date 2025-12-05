import os
import glob
import faiss
import numpy as np
from typing import List
from app.config import get_settings
from app.ai.model_loader import get_model_loader
from app.utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


def load_kb_files(path: str) -> List[str]:
    files = glob.glob(os.path.join(path, "*.md"))
    docs = []
    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            docs.append(f.read())
    return docs


def chunk_text(text: str, chunk_size: int = 300) -> List[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i : i + chunk_size]))
    return chunks


def build_index():
    loader = get_model_loader()
    if not loader:
        raise RuntimeError("Model loader not available. Ensure embeddings are working.")
    docs_raw = load_kb_files(settings.kb_path)
    docs = []
    for doc in docs_raw:
        docs.extend(chunk_text(doc))
    vectors = np.array([loader.embed(d) for d in docs], dtype=np.float32)
    index = faiss.IndexFlatL2(vectors.shape[1])
    index.add(vectors)
    os.makedirs(os.path.dirname(settings.faiss_index_path), exist_ok=True)
    faiss.write_index(index, settings.faiss_index_path)
    docs_path = os.path.splitext(settings.faiss_index_path)[0] + ".docs"
    with open(docs_path, "w", encoding="utf-8") as f:
        for doc in docs:
            f.write(doc.replace("\n", " ") + "\n")
    logger.info("FAISS index built with %d chunks", len(docs))


if __name__ == "__main__":
    build_index()




