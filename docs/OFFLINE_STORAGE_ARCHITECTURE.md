# STUDYVERSE AI — Offline Storage Architecture

**Version:** 0.1 (Part 23 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Platform Local Stores
- **Android / React Native:** **SQLite** (encrypted/keystore-backed for sensitive records) + private app sandbox filesystem for downloaded PDFs/videos/audio.
- **Web / Laptop / Desktop:** **IndexedDB** for structured metadata, notes, drafts, question packages, practice attempts, and sync queue (respecting browser storage quotas).
- **Never:** Plaintext sensitive tokens, keys, or unencrypted payment/auth secrets in local storage or shared external folders.
