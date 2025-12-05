from typing import List, Optional
from pydantic import BaseModel


class TextRequest(BaseModel):
    text: str
    language: Optional[str] = None


class ClassifyResponse(BaseModel):
    category: str
    priority: str
    department: str
    confidence: float
    language: str
    explanation: str


class SummaryResponse(BaseModel):
    summary: str
    language: str


class ResolveResponse(BaseModel):
    answer: str
    confidence: float
    sources: List[str]




