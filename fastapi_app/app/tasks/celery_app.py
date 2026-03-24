from celery import Celery
from app.config import Config

celery_app = Celery(
    "word_statistics",
    broker=Config.REDIS_URL,
    backend=Config.REDIS_URL,
    include=['app.tasks.word_task']
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=Config.TASK_TIMEOUT,
    task_soft_time_limit=Config.TASK_TIMEOUT - 60,
    result_expires=86400,
    broker_connection_retry_on_startup=True,
    worker_cancel_long_running_tasks_on_connection_loss=False,  # Добавь
)