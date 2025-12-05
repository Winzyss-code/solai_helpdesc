from fastapi import APIRouter
from ..schemas import ticket as ticket_schema
from ..routers import tickets

router = APIRouter(prefix="/ingest", tags=["ingest"])


@router.post("/email", response_model=ticket_schema.TicketRead)
def email_webhook(payload: ticket_schema.TicketCreate):
    # For hackathon purposes, reuse ticket creation pipeline
    return tickets.create_ticket(payload)


@router.post("/telegram", response_model=ticket_schema.TicketRead)
def telegram_webhook(payload: ticket_schema.TicketCreate):
    return tickets.create_ticket(payload)




