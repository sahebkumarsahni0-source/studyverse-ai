# STUDYVERSE AI — Support API Documentation (Planned)

**Version:** 0.1 (Part 24 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Base Prefix:** `/api/v1/support/`

---

## User Endpoints
- `GET /api/v1/support/articles/` & `GET articles/{id}/` & `GET articles/search/` (published HI/EN/Hinglish)
- `POST/GET /api/v1/support/ai-conversations/` (RAG assistant, rate-limited)
- `POST/GET /api/v1/support/tickets/` & `GET tickets/{id}/`
- `POST /api/v1/support/tickets/{id}/messages/` & `POST attachments/`
- `POST /api/v1/support/tickets/{id}/reopen/` & `POST feedback/`
- `GET/POST /api/v1/support/feature-requests/` & `POST {id}/vote/`

## Agent & Admin Endpoints (`/api/v1/admin/support/`)
- `GET tickets/`, `POST tickets/{id}/assign/`, `PATCH tickets/{id}/status/`, `POST tickets/{id}/internal-note/`, `POST tickets/{id}/escalate/`
- `GET/POST/PATCH articles/`, `categories/`, `teams/`, `agents/`, `sla-settings/`, `ai-config/`, `analytics/`
*(Strict ownership/RBAC checks; `is_internal` notes stripped from all user-facing responses.)*
