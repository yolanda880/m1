# Production deployment

This project now has a baseline production layout for a single cloud VM:

- `backend/`: FastAPI app container
- `frontend/`: built Vue SPA served by Nginx
- `deploy/docker-compose.prod.yml`: compose stack for the VM

## Recommended server layout

1. Rent one Linux VM first, for example 2 vCPU / 4 GB RAM.
2. Install Docker and Docker Compose plugin.
3. Clone the repository onto the VM.
4. Copy `backend/.env.production.example` to `backend/.env.production` and fill the real values.
5. Point your domain to the VM IP.
6. Run the stack:

```bash
docker compose -f deploy/docker-compose.prod.yml up -d --build
```

## Recommended production additions

- Put Caddy or Nginx with HTTPS in front of this stack.
- Move from SQLite to managed PostgreSQL before public launch.
- Add backups for PostgreSQL.
- Add Sentry or another error monitor.
- Add rate limiting for auth and AI endpoints.

## AI planner notes

- The backend reads the current signed-in user's todos and sends them to DeepSeek using the OpenAI Python SDK with a custom `base_url`.
- The endpoint is `POST /api/v1/ai/plan`.
- Configure `OPENAI_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_MODEL` in `backend/.env.production`.
- The default model is `deepseek-v4-flash`.
