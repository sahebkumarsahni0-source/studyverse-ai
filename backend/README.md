# STUDYVERSE AI — Backend

Django + Django REST Framework modular backend. The source tree contains account, exam, question-bank, AI, knowledge, study-planner, analytics, integration, billing, notifications, rewards, support, moderation, and related application modules.

## Important status note

The presence of a module or URL is not proof that every planned workflow is production complete. Use `docs/CLIENT_INTEGRATION_REPAIR_STATUS.md`, `docs/RELEASE_READINESS_CHECKLIST.md`, and the actual automated test/build results as the source of truth. Do not use demo data or mark a provider/payment integration live until it has been configured and verified.

## Setup

Install `requirements/base.txt` and `requirements/dev.txt`, configure a private environment file from `env/.env.backend.example`, provision PostgreSQL with pgvector and Redis, run migrations, then run Django checks and tests. Never commit real secrets.
