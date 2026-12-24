# STUDYVERSE AI — Offline Security & Privacy Guide

**Version:** 0.1 (Part 23 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Mandatory Protections
- File integrity checksums, signed package manifests, permission & license checks, expiration enforcement, private sandbox storage.
- Account-level isolation of local DB/files; encrypted storage for sensitive records; token protection.
- **Subscription Expiry:** Applies configured access policy to downloaded paid packages (never promises permanent access to licensed content).
- **Logout / Account Deletion / Device Removal:** Clears sensitive tokens, private local caches, and revoked/restricted downloaded content with explicit warning before removing any unsynchronized user drafts.
