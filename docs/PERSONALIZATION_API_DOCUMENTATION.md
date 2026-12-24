# STUDYVERSE AI — Personalization API Documentation (Planned)

**Version:** 0.1 (Part 28 — Pre-Architecture Blueprint) · **Last Updated:** 2026-12-22 · **Base Prefix:** `/api/v1/personalization/`

---

## Endpoints
- **Student:** `GET/PATCH profile/`, `GET/PATCH journey-stage/`, `GET dashboard/`, `GET recommendations/{questions|topics|videos|revision|mocks}/`, `GET/PATCH study-plan/`, `GET/POST/PATCH goals/`, `POST recommendations/{id}/feedback/`, `GET/PATCH settings/`, `GET/POST consent/`, `POST export/`
- **Admin (`/api/v1/admin/personalization/`):** `rules/`, `models/`, `categories/`, `feature-flags/`, `fairness/`, `feedback/`, `cost/`, `rollback/`
*(Backend auth, user-level isolation, caching, and audit logging enforced.)*
