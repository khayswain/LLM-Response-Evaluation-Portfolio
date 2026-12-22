# LLM Response Evaluation Platform

A small, cloud-ready platform for recording, reviewing, and analysing structured evaluations of LLM responses.

> **Honest scope:** This project stores human-provided rubric scores. It does not claim to independently verify factual accuracy or use an automated AI judge. The included CSV examples are synthetic practice data.

## Features

- REST API built with FastAPI.
- Four-dimension evaluation rubric: instruction following, accuracy, relevance, and clarity.
- SQLite persistence locally; configurable PostgreSQL support for hosted deployments.
- Streamlit dashboard for submitting and reviewing evaluations.
- Aggregate score summaries by category and dimension.
- Input validation, automated tests, Docker deployment, and GitHub Actions CI.

## Architecture

```text
Reviewer / Client
       |
       +---- Streamlit dashboard
       |
       +---- REST API (FastAPI)
                    |
              Evaluation service
                    |
              SQL database
          (SQLite / PostgreSQL)
```

## Run locally

Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

In a second terminal, start the dashboard:

```bash
streamlit run dashboard/Home.py
```

The dashboard expects the API at `http://127.0.0.1:8000`. Set `API_BASE_URL` if it is hosted elsewhere.

## Run the sample data and tests

```bash
python scripts/import_csv.py
pytest
```

The importer skips records already present by ID. Sample records are loaded with IDs prefixed `sample-` to keep them separate from new records.

## API quick start

Create an evaluation:

```bash
curl -X POST http://127.0.0.1:8000/evaluations \
  -H "Content-Type: application/json" \
  -d '{
    "category": "general",
    "prompt": "Return only the word blue.",
    "response": "blue",
    "instruction_following": 5,
    "accuracy": 5,
    "relevance": 5,
    "clarity": 5,
    "rationale": "The response follows the exact-output instruction."
  }'
```

List evaluations:

```bash
curl "http://127.0.0.1:8000/evaluations?limit=50"
```

Get aggregate metrics:

```bash
curl http://127.0.0.1:8000/metrics
```

Delete an evaluation:

```bash
curl -X DELETE http://127.0.0.1:8000/evaluations/EVALUATION_ID
```

## Evaluation rubric

Each dimension is scored independently from 1 (poor) to 5 (excellent).

| Dimension | What it measures |
|---|---|
| Instruction following | Whether explicit format, scope, and constraints are followed |
| Accuracy | Whether factual or mathematical claims are correct and summaries are faithful |
| Relevance | Whether the response directly addresses the prompt |
| Clarity | Whether the response is understandable and well organised |

The overall score is the arithmetic mean of the four dimension scores. A score is a structured reviewer judgement, not an objective truth label.

See [`docs/rubric.md`](docs/rubric.md) and [`docs/deployment.md`](docs/deployment.md).

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./evaluations.db` | SQLAlchemy database connection; PostgreSQL URLs are supported |
| `API_BASE_URL` | `http://127.0.0.1:8000` | Dashboard API endpoint |
| `CORS_ORIGINS` | `*` | Comma-separated allowed browser origins |

For production, use a managed PostgreSQL database, set a restricted `CORS_ORIGINS`, enable HTTPS at the hosting layer, and configure backups. Do not expose a development database or store sensitive personal data in example evaluations.

## Current limitations and roadmap

- Scores are entered by human reviewers; no model-as-judge integration is included.
- The starter dataset is small and synthetic.
- Authentication, role-based access, audit history, and multi-reviewer agreement analysis are future work.
- A production deployment should add authentication, rate limiting, managed secrets, monitoring, and database backups.

## Project impact

The platform provides a reproducible way for students, researchers, developers, and AI quality reviewers to record response assessments using a consistent rubric. It can help organise evaluation evidence and highlight recurring quality issues. Its current reach is limited to the project repository and any users who choose to deploy it; no download, user, or production-usage figures are claimed.

## License

MIT. See [`LICENSE`](LICENSE).
