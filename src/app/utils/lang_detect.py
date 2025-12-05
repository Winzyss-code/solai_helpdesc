from langdetect import detect


def detect_language(text: str) -> str:
    try:
        return detect(text)
    except Exception:  # noqa: BLE001
        return "unknown"




