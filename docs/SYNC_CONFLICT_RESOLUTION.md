# STUDYVERSE AI — Sync Conflict Resolution Policy

**Version:** 0.1 (Part 23 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Resolution Rules
- Uses version numbers, UTC timestamps, and server validation.
- **Important User Content (notes, drafts, study-plan edits):** Preserve **both** versions (`SyncConflict`) or prompt the student to choose/merge — **never** silently overwrite important user work.
- **Server-Retired / Revoked Content (e.g., invalidated question, expired paid license):** Flag clearly on next sync without erasing user's personal reflection/notes where permitted.
- **Multi-Device Isolation:** Strict account scoping ensures one student's offline records never sync into another user's account.
