from celery import Celery

from app.config.settings import Settings
from app.services.executor_service import ExecutorService
from app.services.transaction_service import TransactionService

settings = Settings()
celery_app = Celery("transaction_worker", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="tasks.ping")
def ping():
    return {"status": "ok"}


@celery_app.task(name="tasks.run_executor")
def run_executor_task(executor_name: str):
    service = ExecutorService()
    return service.run(executor_name)


@celery_app.task(name="tasks.upload_csv")
def upload_csv_task(csv_text: str):
    service = TransactionService()
    return service.process_csv_text_upload(csv_text)
