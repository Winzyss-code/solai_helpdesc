from typing import Optional
from ..ai.model_loader import get_model_loader
from ..utils.lang_detect import detect_language


def summarize_text(text: str, language_hint: Optional[str] = None) -> str:
    language = language_hint or detect_language(text)
    loader = get_model_loader()
    if loader:
        return loader.summarize(text)
    # naive fallback
    sentences = text.split(".")
    if len(sentences) > 2:
        return ".".join(sentences[:2]).strip()
    return text[:300]




