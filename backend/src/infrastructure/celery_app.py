from celery import Celery
from src.core.config import settings

# Initialize Celery app
celery_app = Celery(
    "transcriber_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["src.infrastructure.worker"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    worker_prefetch_multiplier=1,  # Para procesos pesados es mejor 1
    task_acks_late=True,  # Asegura que la tarea solo se marque como completada al finalizar sin errores
)
