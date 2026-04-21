from io import StringIO

from app.parsers.csv_parser import parse_transactions_csv


def test_parse_transactions_csv_handles_valid_row():
    file_obj = StringIO("date,description,amount,currency\n2025-01-01,STARBUCKS,-5.50,USD")
    result = parse_transactions_csv(file_obj)
    assert len(result["valid"]) == 1
    assert result["invalid_rows"] == []
