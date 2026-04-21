from app.infrastructure.executors.base import BaseExecutor
from app.infrastructure.db.repositories.transaction_repository import TransactionRepository


class AnomalyDetectionExecutor(BaseExecutor):
    name = "anomaly_detection"

    def run(self) -> list[dict]:
        transactions = TransactionRepository().find_all()
        expenses = [abs(float(t["amount"])) for t in transactions if isinstance(t.get("amount"), (int, float)) and float(t["amount"]) < 0]
        threshold = self._percentile(expenses, 0.9) if expenses else 0.0

        large_expenses = []
        seen = {}
        monthly_by_category = {}
        for item in transactions:
            amount = item.get("amount")
            if isinstance(amount, (int, float)) and float(amount) < 0 and abs(float(amount)) >= threshold and threshold > 0:
                large_expenses.append(
                    {
                        "type": "large_expense",
                        "date": item.get("date"),
                        "description": item.get("description"),
                        "amount": amount,
                        "category": item.get("category", "Other"),
                    }
                )

            key = (
                item.get("date"),
                item.get("description"),
                item.get("amount"),
                item.get("currency"),
            )
            seen[key] = seen.get(key, 0) + 1

            if isinstance(amount, (int, float)) and float(amount) < 0:
                month = str(item.get("date", ""))[:7]
                category = item.get("category", "Other")
                monthly_by_category[(month, category)] = monthly_by_category.get((month, category), 0.0) + abs(float(amount))

        duplicates = [
            {"type": "duplicate_transaction", "signature": list(key), "count": count}
            for key, count in seen.items()
            if count > 1
        ]

        spikes = []
        by_category = {}
        for (month, category), total in monthly_by_category.items():
            by_category.setdefault(category, []).append((month, round(total, 2)))
        for category, points in by_category.items():
            points.sort()
            for index in range(1, len(points)):
                prev_month, prev_total = points[index - 1]
                month, total = points[index]
                if prev_total > 0 and total >= prev_total * 1.5 and (total - prev_total) >= 50:
                    spikes.append(
                        {
                            "type": "spending_spike",
                            "category": category,
                            "month": month,
                            "previous_month": prev_month,
                            "previous_total": prev_total,
                            "current_total": total,
                        }
                    )

        return large_expenses + duplicates + spikes

    def _percentile(self, values: list[float], quantile: float) -> float:
        sorted_values = sorted(values)
        if not sorted_values:
            return 0.0
        pos = int((len(sorted_values) - 1) * quantile)
        return sorted_values[pos]
