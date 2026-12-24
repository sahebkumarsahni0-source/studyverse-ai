# STUDYVERSE AI — Moderation API Documentation (Planned)

**Version:** 0.1 (Part 25 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Base Prefix:** `/api/v1/moderation/`

---

## Endpoints
- **User:** `POST /api/v1/moderation/reports/`, `GET reports/mine/`, `POST appeals/`, `GET appeals/{id}/`
- **Internal Service:** `POST /api/v1/moderation/check/` (content submission), `GET status/{event_id}/`
- **Moderator / Admin (`/api/v1/admin/moderation/`):** `GET cases/`, `GET cases/{id}/`, `POST cases/{id}/decision/`, `POST content/{id}/restrict/`, `POST users/{id}/warn/`, `POST users/{id}/restrict/`, `GET appeals/`, `POST appeals/{id}/review/`, `GET analytics/`
*(Auth, RBAC, rate limits, redacted logs, and audit entries enforced on every mutation.)*
