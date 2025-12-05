import os
from rq import Worker, Queue, Connection
from redis import Redis
from ..config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


def run_worker():
    redis_conn = Redis.from_url(settings.redis_url)
    with Connection(redis_conn):
        worker = Worker([Queue("tickets")])
        logger.info("Starting RQ worker...")
        worker.work(with_scheduler=True)


if __name__ == "__main__":
    run_worker()




