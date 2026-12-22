# Deployment guide

## Docker Compose (local smoke test)

```bash
docker compose up --build
```

- API: http://localhost:8000
- Interactive API docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

Stop with `docker compose down`. The named Docker volume retains SQLite data.

## Hosted deployment

1. Push the repository to GitHub.
2. Choose a container-capable host for the API (for example, a managed container service).
3. Provision managed PostgreSQL and copy its connection URL into the `DATABASE_URL` secret/environment variable.
4. Deploy the Dockerfile and expose port 8000.
5. Deploy the Streamlit dashboard as a separate service and set `API_BASE_URL` to the public API URL.
6. Set `CORS_ORIGINS` to the exact browser origins if browser-based clients are added.
7. Enable HTTPS, backups, logs, health checks, and resource monitoring.

The example Docker Compose configuration is intended for development and demonstration, not a hardened production environment.

## Production hardening checklist

- Add authentication and role-based permissions.
- Add rate limiting and request-size limits at the gateway.
- Use managed secrets; never commit credentials.
- Restrict CORS origins.
- Configure PostgreSQL backups and retention.
- Add structured logs, monitoring, and alerting.
- Establish a data-retention and deletion policy.
- Avoid submitting confidential prompts or personal data.
