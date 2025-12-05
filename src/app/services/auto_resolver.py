from ..services.rag_service import search_and_generate


def attempt_auto_resolve(ticket_text: str):
    answer, confidence, sources = search_and_generate(ticket_text)
    if confidence >= 0.6:
        return {"resolved": True, "answer": answer, "confidence": confidence, "sources": sources}
    return {"resolved": False, "answer": answer, "confidence": confidence, "sources": sources}




