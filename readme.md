# Data Portal

A web app where you upload a spreadsheet or database, and an AI analyst reads it, picks the charts that fit the data, and writes a short commentary on the trends.

## Features

- **Upload Excel (`.xlsx`, `.xls`), CSV, or SQLite (`.db`, `.sqlite`, `.sqlite3`) files** with drag and drop
- **Automatic column profiling**: dates, numbers, categories, IDs, missing values
- **Automatic chart selection**:
  - date + number → line chart
  - category + number → bar chart
  - category with few values → doughnut chart
  - number → histogram
  - two correlated numbers → scatter plot
- **Rule-based insights under each chart**: trend %, peak period, top-category share, outliers, correlation
- **AI analyst note** written by Claude from the column profile and chart findings
- **Multi-sheet / multi-table support** with a selector
- **Privacy-minded**: Excel and CSV files are parsed in the browser; only a summary (never the raw rows) is sent to the AI

## How it works

```
Browser (static/index.html)
  ├─ Excel / CSV ──► parsed in the browser (SheetJS)
  ├─ SQLite file ──► POST /api/sqlite ──► FastAPI reads it read-only, returns tables as JSON
  ├─ Profiles columns, picks charts, draws them (Chart.js)
  └─ POST /api/insight (profile + findings) ──► FastAPI ──► Claude API ──► commentary
```

If the backend or the API key is unavailable, the page still works and shows the rule-based note.

## Project structure

```
data-portal-app/
├── main.py            # FastAPI app: /api/sqlite, /api/insight, serves the site
├── static/
│   └── index.html     # Front end (UI, profiling, charts)
├── requirements.txt
├── Dockerfile
├── .env               # Your secrets (never committed)
└── .gitignore
```

## Requirements

- Python 3.10+
- An Anthropic API key ([console.anthropic.com](https://console.anthropic.com))

## Getting started

```bash
git clone https://github.com/arthurito15/data-portal-app.git
cd data-portal-app

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Configure the API key

Create a file named `.env` in the project root:

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
CLAUDE_MODEL=claude-sonnet-5-5
```

No quotes and no spaces around `=`. To have Python load this file automatically, add `python-dotenv` to `requirements.txt`, install it, and put these two lines at the top of `main.py`:

```python
from dotenv import load_dotenv
load_dotenv()
```

> **Never commit `.env`.** It is listed in `.gitignore`. If a key is ever pushed by mistake, delete it in the Anthropic console and create a new one.

### Run

```bash
uvicorn main:app --reload
```

Open <http://localhost:8000> and click **Try sample sales data**, or drop in your own file.

## Docker

```bash
docker build -t data-portal .
docker run -p 8000:8000 --env-file .env data-portal
```

## Deploy

The app deploys as a single container on Render, Railway, or Fly.io.

1. Push the repo to GitHub (without `.env`).
2. Create a new Web Service from the repo; the platform detects the `Dockerfile`.
3. In the platform's **Environment** settings, add `ANTHROPIC_API_KEY` and, optionally, `CLAUDE_MODEL`.
4. Deploy. The platform provides an HTTPS URL and sets the `PORT` variable, which the Dockerfile already uses.

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/sqlite` | Multipart upload (`file`) of a SQLite database. Returns `{"tables": {name: [rows]}}`. Limits: 25 MB, 50,000 rows per table. |
| `POST` | `/api/insight` | JSON body `{columns, charts, summary}`. Returns `{"comment": "..."}` written by Claude. |

## Security notes

- SQLite files are opened in read-only mode and deleted right after reading.
- Upload size and row count are capped in `main.py` (`MAX_BYTES`, `MAX_ROWS`).
- The API key is read from the environment and never sent to the browser.
- Before opening the app to the public, add rate limiting (for example with `slowapi`) so nobody can run up your API bill.

## Roadmap

- [ ] Connect to PostgreSQL / MySQL servers
- [ ] Let Claude choose the charts, not only comment on them
- [ ] Chat box to ask follow-up questions about the data
- [ ] Export the analysis as PDF
- [ ] Rate limiting and basic authentication
- [ ] CI/CD pipeline with GitHub Actions (tests, build, deploy)

## Tech stack

FastAPI · Uvicorn · Anthropic API · SheetJS · Chart.js · Docker




