import os
from datetime import datetime

from app.infrastructure.executors.base import BaseExecutor
from app.infrastructure.db.repositories.transaction_repository import TransactionRepository


class ReconciliationExecutor(BaseExecutor):
    name = "reconciliation"

    def run(self) -> list[dict]:
        transactions = TransactionRepository().find_all()
        net_total = round(
            sum(float(item["amount"]) for item in transactions if isinstance(item.get("amount"), (int, float))),
            2,
        )
        expected_balance = float(os.getenv("EXPECTED_BALANCE", "0"))
        balance_diff = round(net_total - expected_balance, 2)

        parsed_dates = []
        for item in transactions:
            try:
                parsed_dates.append(datetime.strptime(str(item.get("date", "")), "%Y-%m-%d").date())
            except ValueError:
                continue
        parsed_dates.sort()

        gaps = []
        for i in range(1, len(parsed_dates)):
            delta = (parsed_dates[i] - parsed_dates[i - 1]).days
            if delta > 1:
                gaps.append(
                    {
                        "type": "date_gap",
                        "from": parsed_dates[i - 1].isoformat(),
                        "to": parsed_dates[i].isoformat(),
                        "missing_days": delta - 1,
                    }
                )

        return [
            {
                "type": "balance_check",
                "expected_balance": expected_balance,
                "computed_total": net_total,
                "difference": balance_diff,
                "is_reconciled": balance_diff == 0,
            },
            *gaps,
        ]
