# STUDYVERSE AI — Notification API Documentation (Planned)

**Version:** 0.1 (Part 20 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Base Prefix:** `/api/v1/notifications/`

---

## User Endpoints
- `GET /api/v1/notifications/` — Paginated notification list (`category`, `unread_only`, `page`, `page_size`)
- `GET /api/v1/notifications/{id}/` — Get notification details (verifies ownership & target accessibility)
- `POST /api/v1/notifications/{id}/read/` — Mark single read
- `POST /api/v1/notifications/read-all/` — Mark all read
- `DELETE /api/v1/notifications/{id}/` — Delete notification
- `GET/PATCH /api/v1/notifications/preferences/` — Category, email, push, timezone, quiet-hours prefs
- `POST/GET /api/v1/notifications/devices/` — Register/list push devices
- `PATCH/DELETE /api/v1/notifications/devices/{id}/` — Update/refresh token or remove device
- `GET/POST/PATCH/DELETE /api/v1/notifications/reminders/` — Manage personal scheduled reminders

## Admin Endpoints (`/api/v1/admin/notifications/`)
- `GET/POST/PATCH/DELETE templates/` — Multilingual template CRUD & safe preview
- `GET/POST/PATCH announcements/` & `POST announcements/{id}/approve/` & `cancel/`
- `GET/PATCH providers/` — Configurable provider metadata (no plaintext secrets returned)
- `GET deliveries/` & `GET analytics/` — Status monitoring & aggregated metrics
- `GET/PATCH retry-policies/` — Backoff/max-retry settings
