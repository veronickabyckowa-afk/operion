# Interview demonstration (8–10 minutes)

1. Launch the application, sign in and open the Overview. Explain that all data is fictional. Show the stock exception register and work orders.
2. Select P-102 in the forecast screen. Discuss chronological train/holdout separation, MAE, and the seasonal naive comparator.
3. Import `integrations/sample_inventory.json`. Observe the change in shortages and export CSV.
4. Create a procurement work order, move it to In progress and Done; show the audit log.
5. Run a quality inspection with needle 51, reference 50, tolerance 0.5. Explain red-channel segmentation and angle conversion; demonstrate failure then success.
6. Ask the assistant about calibration tolerance and inspect its source IDs. Ask an unrelated question to observe abstention. Explain the difference between retrieval-only and optional LLM mode.
7. Compare two answers in AI evaluation. Explain why similarity is not a factual quality score and how a reviewer would apply the rubric.
8. Open `/docs`, show the API, source structure and tests. Explain the integration examples and production limitations.

## Integration setup

- 1C: adapt `erp_export.bsl` to the target configuration and map catalog fields; the sample is not a compiled external processing file.
- n8n: import `automation/stock-review.json`. Set the HTTP URL to the address accessible from the n8n runtime (localhost inside Docker is the n8n container). Obtain the session cookie from the local login endpoint and configure the Cookie header without committing its value. Execute manually; review output before adding notifications or scheduling.
- Telegram: start the API and run `python integrations/telegram_alerts.py --dry-run`. For live send, set the bot token and target chat ID in the environment; the token is never committed.
- Node.js: `node integrations/healthcheck.mjs` against a running API.
