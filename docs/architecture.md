# Architecture and design decisions

```mermaid
flowchart LR
    UI[Browser workspace] --> API[FastAPI REST]
    ERP[1C ERP adapter] --> API
    API --> DB[(SQLite)]
    API --> ML[Forecast / scikit-learn]
    API --> CV[OpenCV synthetic gauge]
    API --> RAG[TF-IDF retrieval]
    RAG --> LLM[Optional LLM provider]
    API --> EVAL[Lexical evaluation]
    N8N[n8n example] --> API
    TG[Telegram digest script] --> API
```

## Boundaries

`main.py` validates requests and coordinates the service modules. `db.py` owns schema, deterministic seed, transactions and audit helpers. `analytics.py` uses Pandas for aggregation and a scikit-learn model for forecasting. `knowledge.py` ranks procedures and separates extractive from remote generation. `vision.py` works with a known camera geometry. The browser uses the REST interface rather than reading database files.

SQLite keeps the setup portable and reproducible. Production migration would require authentication, authorization, concurrency strategy, migrations, PostgreSQL, backups, secret management, request limits, and monitoring. No production security claim is made.

## Data model

- `products` (SKU primary key) → `sales` (day + SKU composite key)
- `tickets` stores request, department, priority, status and creation time
- `inspections` stores reference, observed reading, tolerance and decision
- `evaluations` stores comparison examples and similarity results
- `audit` records mutation events in the same transaction as each write

## Decision records

**ADR-01:** Single application instead of microservices for reproducibility and modest scale. **ADR-02:** Offline retrieval by default to reduce cost and avoid secret exposure. **ADR-03:** Time-ordered model evaluation to avoid leakage from future observations. **ADR-04:** Audit events for traceability; not an immutable security log. **ADR-05:** Synthetic vision benchmark only; actual camera imagery needs a separate calibration and evaluation dataset.

## Authentication and browser deployment

The local API requires a signed, expiring HttpOnly SameSite=Strict session cookie and a custom request header on mutations. The server exposes no role model or revocation list. The Pages build swaps only the mode flag and uses the independent browser API adapter; it never contacts the Python backend. Browser login is a UX demonstration, not a security boundary.
