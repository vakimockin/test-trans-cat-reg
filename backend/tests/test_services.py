from app.services.categorization_service import CategorizationService


def test_categorization_returns_default_on_error(monkeypatch):
    service = CategorizationService()
    monkeypatch.setattr(service, "_categorize_with_retry", lambda _: (_ for _ in ()).throw(RuntimeError("fail")))
    result = service.categorize({"description": "unknown"})
    assert result["category"] == "Other"
