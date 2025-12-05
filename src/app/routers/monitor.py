from fastapi import APIRouter, Depends
from sqlmodel import select, func
from ..db import get_session
from ..models.ticket import Ticket
from ..utils.metrics import MetricsStore

router = APIRouter(prefix="/monitor", tags=["monitor"])
metrics_store = MetricsStore()


@router.get("/stats")
def stats(session=Depends(get_session)):
    try:
        total = session.exec(select(func.count(Ticket.id))).one() or 0
        auto_resolved = session.exec(select(func.count(Ticket.id)).where(Ticket.auto_resolved == True)).one() or 0  # noqa: E712
        lang_counts = session.exec(
            select(Ticket.language, func.count(Ticket.id)).group_by(Ticket.language)
        ).all()
        return {
            "total_tickets": total,
            "auto_resolved_count": auto_resolved,
            "avg_response_time": metrics_store.avg_response_time(),
            "wrong_routing_count": metrics_store.wrong_routing_count,
            "lang_distribution": {lang: count for lang, count in lang_counts} if lang_counts else {},
        }
    except Exception as e:
        # Return default values if there's an error
        return {
            "total_tickets": 0,
            "auto_resolved_count": 0,
            "avg_response_time": 0.0,
            "wrong_routing_count": 0,
            "lang_distribution": {},
            "error": str(e)
        }


