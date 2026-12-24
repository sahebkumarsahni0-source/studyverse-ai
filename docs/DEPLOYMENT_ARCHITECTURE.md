# STUDYVERSE AI — Deployment & Environment Architecture

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22

---

- **4 Environments:** `local` (reproducible Windows + VS Code setup), `testing`, `staging`, `production`.
- **Docker + Linux Stack:** Django/Gunicorn API, React static build behind reverse proxy (HTTPS/TLS), PostgreSQL (+ `pgvector`), Redis, Celery worker/beat pools, private S3-compatible media storage, automated migrations, health/readiness endpoints.
- **Secrets:** Environment/secret-manager injected only; zero production secrets in Git, Dockerfiles, or public ZIPs.
