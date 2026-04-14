# Research Intelligence System (Agentic AI Venues)

Serious weekly research-intelligence backend for discovering, scoring, deduplicating, and digesting agent-focused conferences/workshops/CFPs.

## What is implemented

- **FastAPI backend** with trigger endpoints
- **PostgreSQL-ready schema** for events, source records, digests, prefs, bookmarks
- **Modular source adapter registry** (`services/adapters`)
- **Discovery pipeline**: fetch -> parse -> normalize -> status -> rank -> dedup -> persist
- **Transparent relevance scoring** with score breakdown
- **Weekly digest generator** with sectioned HTML + plain text output
- **SMTP delivery service** (SendGrid/SES/SMTP)
- **Timezone-aware scheduler**
  - daily discovery run
  - weekly digest: Sunday 18:00 (configurable)

## Architecture

1. Source Registry: plug-in adapters + trust scores
2. Discovery Service: runs adapters and gets candidates
3. Parser Service: extracts structured fields; unknown stays unknown
4. Normalization Layer: canonical types, slugs, fields
5. Relevance Engine: explicit weighted scoring
6. Dedup Engine: URL + slug + fuzzy-title matching
7. Persistence Layer: canonical events + provenance records
8. Digest Generator: sectioned weekly research briefing
9. Delivery Service: sends HTML digest email
10. Scheduler: daily ingest + weekly digest jobs

## Data Model

Implemented in `app/models.py`:
- Event
- EventSourceRecord
- Digest
- DigestEvent
- UserPreference
- Bookmark

## Ranking logic (explicit)

Implemented in `app/services/ranking.py`:
- topical keyword score
- flagship venue bonus
- workshop-under-flagship bonus
- deadline proximity bonus
- source credibility bonus
- generic-event penalty
- expired-event penalty

The full per-event `score_breakdown` is stored for inspectability.

## Setup

```bash
cd research-intel-system
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Start DB:
```bash
docker compose up -d
```

Initialize DB + seed discovery:
```bash
PYTHONPATH=. python scripts/init_db.py
PYTHONPATH=. python scripts/run_discovery.py
PYTHONPATH=. python scripts/run_digest.py
```

Run API:
```bash
PYTHONPATH=. uvicorn app.main:app --reload --port 8080
```

## API surfaces

- `GET /health`
- `POST /jobs/discovery`
- `POST /jobs/weekly-digest`
- `GET /events`
- `GET /digests`

## Example weekly digest output

See `sample_output/example_digest.md`.

## Optional dashboard/event browser (lightweight)

Use the current API with a thin Next.js frontend:
- admin page: logs, source health, digest history
- event browser: search/filter/sort
- bookmarks/watchlist actions

This backend already exposes the required data model for that layer.

## Extending source adapters

Add adapters in `app/services/adapters/` implementing:
- `name`
- `trust_score`
- `fetch() -> list[RawCandidate]`

Recommended production adapters:
- OpenReview
- ACL/EMNLP workshop pages
- conference official CFP pages
- selected CFP aggregators with low trust bias

## Reliability constraints honored

- unknown fields preserved as unknown
- no fabricated dates/urls in extraction path
- source provenance stored in `EventSourceRecord`
- parser failures can be logged and retried (adapter-level extension)
