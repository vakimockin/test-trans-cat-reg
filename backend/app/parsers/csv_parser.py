from io import StringIO

import pandas as pd

from app.domain.schemas.transaction_schema import TransactionSchema


def parse_transactions_csv(file_storage) -> dict:
    try:
        df = pd.read_csv(file_storage)
    except Exception as exc:
        return {"valid": [], "invalid_rows": [{"row": None, "error": f"csv_parse_error: {exc}"}]}
    valid = []
    invalid_rows = []

    for idx, row in df.iterrows():
        date_value = row.get("date", "")
        description_value = row.get("description", "")
        currency_value = row.get("currency", "")
        amount_value = row.get("amount")

        raw = {
            "date": "" if pd.isna(date_value) else str(date_value).strip(),
            "description": "" if pd.isna(description_value) else str(description_value).strip(),
            "amount": amount_value,
            "currency": "" if pd.isna(currency_value) else str(currency_value).strip().upper(),
        }
        try:
            valid.append(TransactionSchema(**raw).model_dump())
        except Exception as exc:
            invalid_rows.append({"row": int(idx), "error": str(exc)})

    return {"valid": valid, "invalid_rows": invalid_rows}


def parse_transactions_csv_text(csv_text: str) -> dict:
    return parse_transactions_csv(StringIO(csv_text))
