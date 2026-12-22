# Meeting Minutes Agent

Paste a meeting transcript and get a short summary, the decisions made, and a list of action items with owners.

## What it does

- Summarises a transcript with Claude into a summary, decisions and action items
- Stores meetings and action items in SQLite
- Lets you edit action items, change owners and tick them off
- Serves a web page and a REST API

## Stack

FastAPI, SQLAlchemy, SQLite, Anthropic API, plain JavaScript front end.

## Run it

```bash
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"
uvicorn backend.main:app --reload                 # http://localhost:8000
```

[sample_transcripts.md](sample_transcripts.md) has transcripts to try.

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` / `GET` | `/api/meetings` | Add or list meetings |
| `POST` | `/api/meetings/{id}/summarize` | Generate the minutes |
| `GET` / `POST` | `/api/action-items` | List (filter with `?meeting_id=`) or add |
| `PATCH` | `/api/action-items/{id}/toggle` | Mark done or not done |

## Tests

```bash
pytest tests/ -v
```

The app reads `ANTHROPIC_API_KEY` on import, so the tests need it set too. Set `ANTHROPIC_MODEL` to use a different Claude model.

## Status

Prototype. No authentication; CORS is open for local development.

## License

MIT
