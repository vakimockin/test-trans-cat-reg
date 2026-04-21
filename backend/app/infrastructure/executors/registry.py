from app.infrastructure.executors.implementations.anomaly_detection import (
    AnomalyDetectionExecutor,
)
from app.infrastructure.executors.implementations.monthly_summary import (
    MonthlySummaryExecutor,
)
from app.infrastructure.executors.implementations.reconciliation import (
    ReconciliationExecutor,
)


def get_executor_registry() -> dict:
    executors = [
        MonthlySummaryExecutor(),
        AnomalyDetectionExecutor(),
        ReconciliationExecutor(),
    ]
    return {executor.name: executor for executor in executors}
