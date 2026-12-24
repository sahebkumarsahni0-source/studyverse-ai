# STUDYVERSE AI — Master System Architecture

**Version:** 0.1 (Part 29 — Pre-Implementation Master Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Application Code Written; Waiting for Part 30)

---

## Approved Stack (Modular Monolith First)
- **Backend:** Python **Django** + **Django REST Framework** (modular apps with strict service interfaces; no premature microservices).
- **Web Frontend:** **React + TypeScript** (shared state/services, reusable UI kit, Design System tokens).
- **Android Mobile:** **React Native + TypeScript** (shared types/API clients, SQLite offline store, WorkManager sync).
- **Database:** **PostgreSQL** (+ **`pgvector`** where semantic retrieval is justified; full UTF-8 end-to-end).
- **Cache & Broker:** **Redis** (permission-segmented cache, rate limits, Celery broker).
- **Background Workers:** **Celery** (isolated priority queues so heavy jobs never starve critical tasks).
- **AI Layer:** Provider-independent AI adapter (LLM, OCR, STT/TTS, Embeddings, Moderation, Prompt Registry).
- **Storage:** Private S3-compatible object storage + expiring signed URLs.
- **Notifications:** Firebase Cloud Messaging (FCM) + Web Push + Email + DLT-compliant Indian SMS adapters.
- **Payments:** Razorpay India primary adapter (backend-verified + HMAC webhooks).
- **Deployment:** **Docker + Linux** (reverse proxy, HTTPS, env-driven secrets, reproducible Windows VS Code local setup).

## Frontend Shared State Slices
Auth, Session, Student Profile, Selected Exam, Language (HI/EN/Hinglish/regional), Theme, Accessibility, Subscription, Notifications, Offline/Sync, Global Error Handler. UI components never contain direct business logic or raw API plumbing.

## Backend App Pattern (Consistent Across All 26 Modules)
`models.py` · `serializers.py` · `services.py` (cross-module interface) · `views.py` · `permissions.py` · `urls.py` · `tasks.py` · `tests/`. Circular imports prohibited.
