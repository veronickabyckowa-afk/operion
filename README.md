# Operion

**AI-assisted business operations workspace** — a full-stack portfolio case study for a fictional industrial equipment supplier.

Operion connects inventory, procurement requests, quality inspections, demand forecasting and source-grounded AI assistance through one interface. It uses synthetic data and runs locally without a paid API key. This is an AI-assisted portfolio demonstration, not a deployed client solution.

[Русская документация](docs/README.ru.md) · [Architecture](docs/architecture.md) · [Requirements](docs/requirements.md) · [Demo script](docs/demo.md) · [Evaluation protocol](docs/evaluation.md) · [Skills matrix](docs/skills.md)

## Interactive browser demo

[Open the GitHub Pages demo](https://veronickabyckowa-afk.github.io/operion/) (available once Pages is enabled and the deployment workflow succeeds).

The Russian-language demo uses an isolated in-memory JavaScript implementation of the REST-shaped interface. Click **Попробовать демо**, or sign in with login `demo` and password `operion-demo`. The credentials are public and do not protect sensitive data. Reloading resets changes. The browser version uses a seasonal naive forecast, canvas pixel segmentation and word-frequency cosine similarity; it does not execute the Python/FastAPI, scikit-learn, OpenCV, SQLite or LLM backend. To demonstrate those modules, run the local server.

[Deployment and authentication guide](docs/deployment.md)

## Run locally

Python 3.11 or 3.12 recommended. From the repository root:

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. Sign in with `demo` / `operion-demo`, or configure `OPERION_USERNAME` and `OPERION_PASSWORD` before starting. Interactive OpenAPI documentation: <http://127.0.0.1:8000/docs>. The initial SQLite database is seeded automatically with 6 SKUs, 504 daily sales rows, 4 work orders, 6 inspections and 7 procedures. Data is fictional; the dates are relative to the first run.

Docker alternative: `docker compose up --build`. Compose binds the published port to localhost. Use `docker compose down` to stop; `docker compose down -v` deletes demo data.

## Implemented modules

| Module | What to try |
|---|---|
| Overview | Aggregate sales, stock value, shortage count and pass rate |
| Inventory | Atomic validated ERP JSON import, stock exception report, CSV export |
| Forecast | Ridge regression with trend and weekly seasonality, seven-day prediction, chronological 14-day holdout and seasonal naive comparator |
| Work orders | Create tickets and update status; all mutations recorded in audit log |
| Quality | Generate a synthetic analogue dial, segment its red needle using OpenCV and estimate reading from geometry; compare with reference and tolerance |
| Knowledge | TF-IDF retrieval with document IDs and abstention; optional OpenAI-compatible external generation |
| AI evaluation | Transparent lexical comparison against a reference, persisted history and mandatory human review |
| Integrations | Telegram digest script, n8n workflow example, 1C BSL JSON adapter, Node.js REST smoke client |

## Verification

```bash
python -m pytest -q
node --check web/app.js
npm test
node integrations/healthcheck.mjs
python integrations/telegram_alerts.py --dry-run
```

The first two commands work without a running server; the last two require a running server. CI repeats the Python tests and JavaScript syntax check on pushes and pull requests.

## Optional LLM mode

Set `OPERION_LLM_KEY`, `OPERION_LLM_MODEL` and optionally `OPERION_LLM_URL` in your shell (or use `docker compose --env-file .env up --build` after creating `.env` from `.env.example`). Without a key, the assistant returns verbatim relevant passages. External generation sends the question and retrieved passages to the configured provider; enable it only for non-sensitive demo content. Generated citations are not independently verified and responses are labeled accordingly.

## Repository structure

```text
app/            FastAPI, database, analytics, retrieval, computer vision
web/            Responsive HTML/CSS/vanilla JavaScript workspace
tests/          API and algorithm regression tests
integrations/   1C BSL, Telegram, sample JSON and Node.js client
automation/     Importable n8n workflow example
docs/           Requirements, architecture, evaluation and demo guide
.github/        CI workflow
```

## Scope and limitations

Local server includes a signed session cookie, logout and request protection header. It is a single-account demo, without role-based access control, server-side session revocation, brute-force protection, HTTPS termination, real ERP database or real personal/customer data. Do not expose default credentials on a public backend. The gauge reader is validated only on controlled synthetic images. Forecasts are based on synthetic observations and cannot support real purchasing decisions. Lexical similarity is not factual correctness; human review remains necessary. The n8n and 1C examples require adaptation and execution in their respective runtimes. The Telegram script supports dry-run; a real message requires explicit credentials. This project demonstrates technical patterns, not previous commercial implementations.
