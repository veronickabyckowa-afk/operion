# Deployment and authentication

## GitHub Pages (public demonstration)

1. Repository Settings → Pages → Build and deployment → Source: **GitHub Actions**.
2. Open Actions → Publish interactive demo → Run workflow → main.
3. Check the deployment result and open its reported Pages URL. Expected URL: https://veronickabyckowa-afk.github.io/operion/
4. Click «Попробовать демо». Review each of the seven sections and test ticket creation and CSV export.

The public demo contains synthetic data only. Its login is a UI example, not security. Changes are kept in memory and lost on reload. No remote LLM is used. Algorithms in the public version differ from the Python server: seasonal naive prediction, canvas needle segmentation and token-frequency cosine similarity. The workflow tests the JavaScript API adapter; the canvas and full browser interactions require a separate browser smoke test.

## Local backend

Start with the README instructions. Credentials default to demo / operion-demo. Set OPERION_USERNAME, OPERION_PASSWORD and OPERION_SESSION_SECRET in the environment for a non-default local configuration. Set OPERION_SECURE_COOKIE=1 only when serving over HTTPS. By default the application is intended to bind to localhost; Docker Compose binds the host port to 127.0.0.1.

The backend verifies an HMAC-signed session cookie valid for eight hours. HttpOnly and SameSite=Strict reduce cookie access and cross-site request risk. A custom X-Operion-Request: 1 header is required on mutations, including login. Login returns the cookie; logout removes it from the browser. It does not revoke an already stolen token. The signing secret is ephemeral unless configured. No public production deployment is configured, because this demo lacks user management, rate limiting, revocation, full RBAC and infrastructure security controls.

## API example (local)

```bash
curl -c /tmp/operion-cookie -H 'Content-Type: application/json' -H 'X-Operion-Request: 1' -d '{"username":"demo","password":"operion-demo"}' http://127.0.0.1:8000/api/auth/login
curl -b /tmp/operion-cookie http://127.0.0.1:8000/api/products
curl -b /tmp/operion-cookie -H 'X-Operion-Request: 1' -X POST http://127.0.0.1:8000/api/auth/logout
rm /tmp/operion-cookie
```

Use the returned cookie only with the local API. Never commit actual passwords or session tokens.
