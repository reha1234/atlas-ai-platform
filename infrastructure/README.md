# Infrastructure

This directory contains production deployment configurations for the Atlas platform.

## Contents

- `docker-compose.prod.yml` — Production Docker Compose with Nginx reverse proxy, Celery worker, and internal networking
- `nginx/nginx.conf` — Nginx reverse proxy config routing `/api/` to backend and `/` to frontend
- `postgres/init.sql` — Database initialization script with dummy analytics data

## Production Deployment

```bash
cd infrastructure
docker compose -f docker-compose.prod.yml up -d --build
```

Access via `http://localhost` (port 80, Nginx routes traffic).
