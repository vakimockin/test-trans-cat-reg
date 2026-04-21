from io import BytesIO


class _DummyTask:
    def __init__(self, task_id: str):
        self.id = task_id


class _DummyAsyncResult:
    def __init__(self, status: str, result=None):
        self.status = status
        self.result = result

    def successful(self):
        return self.status == "SUCCESS"

    def failed(self):
        return self.status == "FAILURE"


def test_upload_async_returns_job_id(client, monkeypatch):
    from app.api.routes import upload as upload_route

    monkeypatch.setattr(
        upload_route.upload_csv_task,
        "delay",
        lambda _: _DummyTask("upload-job-123"),
    )

    response = client.post(
        "/upload",
        data={"file": (BytesIO(b"date,description,amount,currency\n2025-01-01,COFFEE,-4.3,USD"), "sample.csv")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 202
    payload = response.get_json()
    assert payload["status"] == "accepted"
    assert payload["job_id"] == "upload-job-123"


def test_upload_requires_file(client):
    response = client.post("/upload", data={}, content_type="multipart/form-data")
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_jobs_endpoint_reports_success(client, monkeypatch):
    from app.api.routes import jobs as jobs_route

    monkeypatch.setattr(
        jobs_route.celery_app,
        "AsyncResult",
        lambda _: _DummyAsyncResult("SUCCESS", {"inserted": 5}),
    )

    response = client.get("/jobs/job-1")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "SUCCESS"
    assert payload["result"] == {"inserted": 5}


def test_jobs_endpoint_reports_failure(client, monkeypatch):
    from app.api.routes import jobs as jobs_route

    monkeypatch.setattr(
        jobs_route.celery_app,
        "AsyncResult",
        lambda _: _DummyAsyncResult("FAILURE", RuntimeError("boom")),
    )

    response = client.get("/jobs/job-2")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["status"] == "FAILURE"
    assert "boom" in payload["error"]


def test_cleanup_invalid_transactions_endpoint(client, monkeypatch):
    from app.api.routes import transactions as transactions_route

    monkeypatch.setattr(
        transactions_route.TransactionService,
        "cleanup_invalid_transactions",
        lambda _: {"scanned": 10, "deleted": 3},
    )

    response = client.delete("/transactions/cleanup-invalid")
    assert response.status_code == 200
    assert response.get_json() == {"scanned": 10, "deleted": 3}
