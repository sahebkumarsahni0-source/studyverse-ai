# STUDYVERSE AI — Privacy & Consent Specification

**Version:** 0.1 (Part 22 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## User Rights & Controls
- Clear explanation of collected data & purpose; **unbundled** granular consent (`ConsentRecord`) requested only when a feature needs it.
- Consent withdrawal, privacy policy & Terms, data access/correction/export/deletion requests (`PrivacyRequest` / `DataDeletionRequest` unified with `DataRequest`).
- Active device/session list (category, login date, approximate lawful location, status) with single/all logout and token revocation.
- **AI Conversation Privacy:** Strict owner-only access, delete/export where supported, configurable retention; never exposed to parents, teachers, or admins by default without documented permission and legal basis.
