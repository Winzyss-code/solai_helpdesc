from ..utils.logger import get_logger

logger = get_logger(__name__)


def notify_department(department: str, ticket_id: int, message: str):
    logger.info("Notify %s about ticket %s: %s", department, ticket_id, message)




