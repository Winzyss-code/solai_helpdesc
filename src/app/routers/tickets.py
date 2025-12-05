from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select
from typing import Optional
from ..schemas import ticket as ticket_schema
from ..models.ticket import Ticket
from ..db import get_session
from ..workers import tasks
from ..utils.logger import get_logger

router = APIRouter(prefix="/tickets", tags=["tickets"])
logger = get_logger(__name__)


@router.post("", response_model=ticket_schema.TicketRead)
def create_ticket(payload: ticket_schema.TicketCreate, session=Depends(get_session)):
    ticket = Ticket(
        title=payload.title,
        description=payload.description,
        language=payload.language or "unknown",
    )
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    # enqueue background processing
    tasks.enqueue_process_ticket(ticket.id)
    return ticket


@router.get("", response_model=ticket_schema.TicketList)
def list_tickets(
    session=Depends(get_session),
    status: Optional[str] = None,
    department: Optional[str] = None,
    language: Optional[str] = None,
    offset: int = 0,
    limit: int = 20,
):
    statement = select(Ticket)
    if status:
        statement = statement.where(Ticket.status == status)
    if department:
        statement = statement.where(Ticket.department == department)
    if language:
        statement = statement.where(Ticket.language == language)
    total = session.exec(statement).count()
    items = session.exec(statement.offset(offset).limit(limit)).all()
    return ticket_schema.TicketList(total=total, items=items)


@router.get("/{ticket_id}", response_model=ticket_schema.TicketRead)
def get_ticket(ticket_id: int, session=Depends(get_session)):
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket


@router.patch("/{ticket_id}", response_model=ticket_schema.TicketRead)
def update_ticket(ticket_id: int, payload: ticket_schema.TicketUpdate, session=Depends(get_session)):
    ticket = session.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    update_data = payload.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)
    session.add(ticket)
    session.commit()
    session.refresh(ticket)
    return ticket




