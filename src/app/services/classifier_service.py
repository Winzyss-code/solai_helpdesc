from typing import Optional, Dict
from ..ai.model_loader import get_model_loader
from ..utils.lang_detect import detect_language


def heuristic_classify(text: str) -> Dict:
    lower = text.lower()
    if "vpn" in lower:
        return {"category": "vpn", "priority": "medium", "department": "network", "confidence": 0.65}
    if "password" in lower:
        return {"category": "password_reset", "priority": "high", "department": "it-support", "confidence": 0.7}
    if "printer" in lower:
        return {"category": "printer", "priority": "low", "department": "facilities", "confidence": 0.55}
    return {"category": "general", "priority": "medium", "department": "service-desk", "confidence": 0.4}


def classify_text(text: str, language_hint: Optional[str] = None) -> Dict:
    language = language_hint or detect_language(text)
    loader = get_model_loader()
    model_result = loader.classify(text) if loader else None
    if model_result:
        return {**model_result, "language": language, "explanation": "Model classification"}
    heuristic = heuristic_classify(text)
    return {**heuristic, "language": language, "explanation": "Heuristic fallback"}




