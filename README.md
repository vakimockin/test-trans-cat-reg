# Smart Transaction Categorization & Reconciliation

Backend foundation created from `technical_assessment.pdf` with clean architecture boundaries and Docker setup.

## Implemented Foundation

- Python Flask backend (`backend/app`)
- MongoDB persistence layer (repository pattern)
- LLM abstraction layer with mock provider
- Modular executor framework with registry
- CSV parser + pydantic validation contract
- Celery worker bootstrap for long-running jobs
- Minimal React frontend as separate service (`frontend/`)
- API endpoints:
  - `POST /upload`
  - `GET /transactions`
  - `DELETE /transactions/cleanup-invalid`
  - `POST /run-executor`
  - `GET /jobs/<job_id>`
  - `GET /insights`

## Project Structure

```bash
backend/
├── app/
│   ├── api/routes/
│   ├── config/
│   ├── domain/
│   ├── services/
│   ├── infrastructure/
│   ├── parsers/
│   └── common/
├── scripts/
├── tests/
├── run.py
└── requirements.txt
```

## Run with Docker

```bash
docker compose up --build
```

API will be available at `http://localhost:8000`.
Swagger UI: `http://localhost:8000/apidocs`.
Frontend UI: `http://localhost:3000`.

## Async Flow

- `POST /upload` returns `job_id` and processes CSV in Celery worker.
- `POST /run-executor` returns `job_id` and runs executor in Celery worker.
- `GET /jobs/<job_id>` provides job status/result for frontend polling.

## Tests

```bash
pytest backend/tests -q
```

Submission checklist: `SUBMISSION_CHECKLIST.md`.

## Local Run (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
python backend/run.py
```

## Notes / Assumptions

- Current implementation is a production-ready skeleton (interfaces + wiring).
- Required executors (`monthly_summary`, `anomaly_detection`, `reconciliation`) are implemented with baseline logic suitable for a test assignment.
- LLM provider is mocked but decoupled through factory + base interface.
- Celery worker is used for async upload and executor runs (non-blocking API contract).
- Trade-off: upload task currently sends CSV content through the broker as text for simplicity and speed of implementation.
- Production-oriented variant: store uploaded file in object storage/shared volume and pass only a file reference (`file_id`/path) to Celery tasks.
