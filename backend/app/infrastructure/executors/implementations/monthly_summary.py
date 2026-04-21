from app.infrastructure.executors.base import BaseExecutor
from app.infrastructure.db.repositories.transaction_repository import TransactionRepository


class MonthlySummaryExecutor(BaseExecutor):
    name = "monthly_summary"

    def run(self) -> list[dict]:
        transactions = TransactionRepository().find_all()
        grouped = {}

        for item in transactions:
            date_value = str(item.get("date", ""))
            category = item.get("category", "Other")
            amount = item.get("amount")

            if not isinstance(amount, (int, float)):
                continue
            month = date_value[:7] if len(date_value) >= 7 else "unknown"
            key = (month, category)
            grouped[key] = round(grouped.get(key, 0.0) + float(amount), 2)

        summary = []
        for (month, category), total in sorted(grouped.items()):
            summary.append(
                {
                    "type": "monthly_summary",
                    "month": month,
                    "category": category,
                    "total_amount": total,
                }
            )
        return summary
