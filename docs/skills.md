# Portfolio skills evidence

| Skill | Evidence | Status |
|---|---|---|
| Python/FastAPI/REST | `app/main.py`, OpenAPI | Implemented |
| SQL/data design | `app/db.py`, parameterized queries, constraints | Implemented |
| Pandas/NumPy/scikit-learn | `app/analytics.py` | Implemented and tested |
| OpenCV | `app/vision.py` | Synthetic benchmark tested |
| LLM/RAG/prompt engineering | `app/knowledge.py` | Offline retrieval tested; remote LLM optional, not live-tested |
| AI evaluation | `app/knowledge.py`, `docs/evaluation.md` | Lexical proxy tested, human rubric documented |
| Frontend | `web/` | Implemented; JS syntax checked |
| Node.js | `integrations/healthcheck.mjs` | REST client |
| 1C/BSL | `integrations/erp_export.bsl` | Adapter example, runtime unverified |
| Telegram API | `integrations/telegram_alerts.py` | Dry-run available; live API unverified |
| n8n | `automation/stock-review.json` | Workflow example, runtime unverified |
| Docker and CI | `Dockerfile`, `compose.yaml`, `.github/workflows/ci.yml` | Configured, not executed locally |
| QA/requirements/engineering | `docs/`, `tests/`, inspection acceptance rules | Implemented |

The project is a technical demonstrator. Organizing events, team leadership, research publications and commercial experience should be evidenced separately with genuine résumé entries, not simulated in code.

## Release 1.1 additions

- Authentication: `app/auth.py`, signed expiring sessions, request protection and negative tests.
- Russian-language frontend: `web/index.html`, `web/app.js`.
- Browser-only interactive demo: `web/demo-api.js`, independent algorithm and API tests. GitHub Pages workflow configured; deployment requires Pages activation and confirmation of a successful run.
