from fastapi import APIRouter, HTTPException
from ..schemas import ai as ai_schema
from ..services.classifier_service import classify_text
from ..services.summarizer_service import summarize_text
from ..services.rag_service import search_and_generate

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/classify", response_model=ai_schema.ClassifyResponse)
def classify(payload: ai_schema.TextRequest):
    result = classify_text(payload.text, language_hint=payload.language)
    return ai_schema.ClassifyResponse(**result)


@router.post("/summary", response_model=ai_schema.SummaryResponse)
def summary(payload: ai_schema.TextRequest):
    summary_text = summarize_text(payload.text, language_hint=payload.language)
    return ai_schema.SummaryResponse(summary=summary_text, language=payload.language or "auto")


@router.post("/resolve", response_model=ai_schema.ResolveResponse)
def resolve(payload: ai_schema.TextRequest):
    answer, confidence, sources = search_and_generate(payload.text)
    if not answer:
        raise HTTPException(status_code=500, detail="Unable to generate answer")
    return ai_schema.ResolveResponse(answer=answer, confidence=confidence, sources=sources)




