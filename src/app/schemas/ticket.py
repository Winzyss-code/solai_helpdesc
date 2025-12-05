from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class TicketCreate(BaseModel):
    title: str
    description: str
    language: Optional[str] = None


class TicketUpdate(BaseModel):
    status: Optional[str] = None
    resolution: Optional[str] = None
    priority: Optional[str] = None
    department: Optional[str] = None
    category: Optional[str] = None
    auto_resolved: Optional[bool] = None
    confidence: Optional[float] = None


class TicketRead(BaseModel):
    id: int
    title: str
    description: str
    language: str
    category: Optional[str]
    priority: Optional[str]
    department: Optional[str]
    status: str
    auto_resolved: bool
    resolution: Optional[str]
    confidence: Optional[float]
    routing_reason: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TicketList(BaseModel):
    total: int
    items: List[TicketRead]


