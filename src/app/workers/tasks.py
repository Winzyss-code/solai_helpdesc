from rq import Queue
from redis import Redis
from sqlmodel import select
from ..config import get_settings
from ..db import get_session
from ..models.ticket import Ticket
from ..services import classifier_service, auto_resolver, notification_service
from ..utils.lang_detect import detect_language
from ..utils.logger import get_logger

settings = get_settings()
redis_conn = Redis.from_url(settings.redis_url)
queue = Queue("tickets", connection=redis_conn)
logger = get_logger(__name__)


def enqueue_process_ticket(ticket_id: int):
    queue.enqueue(process_ticket, ticket_id)


def process_ticket(ticket_id: int):
    with get_session() as session:
        ticket = session.get(Ticket, ticket_id)
        if not ticket:
            logger.error("Ticket %s not found", ticket_id)
            return
        ticket.language = detect_language(ticket.description)
        cls = classifier_service.classify_text(ticket.description, language_hint=ticket.language)
        ticket.category = cls.get("category")
        ticket.priority = cls.get("priority")
        ticket.department = cls.get("department")
        ticket.confidence = cls.get("confidence")

        resolve_result = auto_resolver.attempt_auto_resolve(ticket.description)
        ticket.auto_resolved = resolve_result["resolved"]
        ticket.resolution = resolve_result["answer"]
        ticket.status = "closed" if resolve_result["resolved"] else "open"
        session.add(ticket)
        session.commit()
        notification_service.notify_department(ticket.department or "service-desk", ticket.id, "New ticket ready")


def enqueue_build_index():
    queue.enqueue(build_index)


def build_index():
    from scripts.build_faiss_index import build_index as script_build

    script_build()




