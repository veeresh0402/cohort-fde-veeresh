# Local Deployment Guide

This project runs locally on Python 3.11 or newer.

## Installation

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

For OpenAI, set `LITELLM_MODEL=gpt-4o-mini` and `OPENAI_API_KEY` in `.env`.
Run `python -m src.complete_pipeline`; generated artifacts stay under `data/`.

## Scheduling

Example macOS/Linux cron entry for 09:00 daily:

```cron
0 9 * * * cd /absolute/path/to/project && ./venv/bin/python -m src.complete_pipeline
```

On Windows, schedule `venv\Scripts\python.exe -m src.complete_pipeline` with
the project directory as its working directory.

## Operations

- Run `pytest -q` before scheduling.
- Inspect `data/output/newsletter.md` for the latest output.
- Query record count with `sqlite3 data/news_agent.db 'SELECT COUNT(*) FROM articles;'`.
- Reduce source limits if APIs throttle requests.
- For LLM failures, verify model, matching key, account quota, and connectivity.

Back up `data/` if generated artifacts must be retained. Never share `.env`.
