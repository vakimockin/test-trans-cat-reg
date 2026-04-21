from app.infrastructure.executors.implementations.anomaly_detection import (
    AnomalyDetectionExecutor,
)
from app.infrastructure.executors.implementations.reconciliation import (
    ReconciliationExecutor,
)
from app.infrastructure.executors.registry import get_executor_registry
from app.infrastructure.db.repositories.transaction_repository import TransactionRepository


def test_registry_contains_required_executors():
    registry = get_executor_registry()
    assert "monthly_summary" in registry
    assert "anomaly_detection" in registry
    assert "reconciliation" in registry


def test_anomaly_executor_detects_duplicates(monkeypatch):
    monkeypatch.setattr(
        TransactionRepository,
        "find_all",
        lambda self: [
            {"date": "2025-01-01", "description": "COFFEE", "amount": -10.0, "currency": "USD", "category": "Other"},
            {"date": "2025-01-01", "description": "COFFEE", "amount": -10.0, "currency": "USD", "category": "Other"},
        ],
    )
    findings = AnomalyDetectionExecutor().run()
    assert any(item["type"] == "duplicate_transaction" for item in findings)


def test_reconciliation_executor_reports_balance():
    executor = ReconciliationExecutor()
    # Monkeypatch repository method directly on instance dependency.
    original = TransactionRepository.find_all
    TransactionRepository.find_all = lambda self: [
        {"date": "2025-01-01", "description": "A", "amount": 100.0, "currency": "USD", "category": "Salary"},
        {"date": "2025-01-03", "description": "B", "amount": -10.0, "currency": "USD", "category": "Other"},
    ]
    try:
        findings = executor.run()
        assert findings[0]["type"] == "balance_check"
        assert any(item["type"] == "date_gap" for item in findings[1:])
    finally:
        TransactionRepository.find_all = original
