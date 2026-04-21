from app.infrastructure.executors.registry import get_executor_registry
from app.infrastructure.db.repositories.insight_repository import InsightRepository


class ExecutorService:
    def __init__(self) -> None:
        self.registry = get_executor_registry()
        self.insight_repo = InsightRepository()

    def run(self, executor_name: str) -> dict:
        executor = self.registry.get(executor_name)
        if executor is None:
            return {"status": "error", "message": f"Unknown executor: {executor_name}"}

        insights = executor.run()
        self.insight_repo.save_executor_result(executor_name, insights)
        return {"status": "accepted", "executor": executor_name}

    def get_latest_insights(self) -> list[dict]:
        return self.insight_repo.get_all()
