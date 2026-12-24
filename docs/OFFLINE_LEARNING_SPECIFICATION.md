# STUDYVERSE AI — Offline Learning, Data Synchronization & Download Manager Specification

**Version:** 0.1 (Part 23 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Application Code Written)  
**Status:** Design draft only — offline learning/sync not yet implemented or claimed operational.  
**Preserved Requirements:** Parts 1–22 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 24** before architecture sign-off/implementation.
2. Never claim an online-only feature works offline.
3. Prevent data loss and synchronization conflicts (preserve unsynced work; never silently overwrite).
4. Respect course licensing, DRM, and subscription expiry on all downloads.
5. Protect locally stored student data across Android, web, laptop, and desktop.

---

## 1. Three-Tier Offline Feature Classification
- **Fully Offline:** Previously downloaded notes, saved flashcards, downloaded revision material, downloaded question sets, local study history, selected offline reading material.
- **Limited Offline:** Practice with downloaded questions (locally calculated results clearly labelled pending sync), draft answer writing, study session tracking, note editing, saved study-plan viewing & draft changes.
- **Online Required:** Live AI Teacher responses, real-time AI Answer Checking, payment processing, live classes, real-time community chat, server-authoritative mock test submission & official rankings, server-verified account authentication.

## 2. Offline Mode UI & Module Rules
- Shows real connectivity state (Wi-Fi ≠ backend reachable), offline indicator, downloaded content, pending sync count, last successful sync, storage usage, failed items, and manual retry in Hindi/English.
- **Notes:** Read, create, edit, drafts, local search; unsynced notes protected from accidental delete.
- **Question Bank & Practice:** Exam/subject/chapter/topic/difficulty/type filters; PYQ vs. AI-generated labels preserved; subscription-gated downloads; results marked *locally calculated* until synced; never fake AI evaluation.
- **Mock Tests:** Offline practice simulations only when package is authorized locally; official server-supervised exams preserve server-authoritative timer/submission and **never** show misleading official ranks/percentiles from unsynced attempts.
- **Flashcards & Planner:** Deduplicated review sync; timetable/task completion/session tracking synced safely with conflict handling.
- **Video/Audio:** Downloads only when licensed & provider-permitted; DRM respected; online-only clearly shown otherwise.
- **Offline Search:** Local-only label; searches notes, downloaded Qs, flashcards, saved revision items, and downloaded PDFs where text exists.

## 3. Storage Management & Network Controls
- Dashboard shows total app storage + breakdown (videos, PDFs, notes, question packages, cache, temp); selective delete, safe cache clear, expired package cleanup, warnings; never deletes unsynced work without explicit confirmation.
- Network settings: Wi-Fi only, mobile data allowed, charging only, pause all, auto-update toggle, estimated data size.

## 4. Planned Entities (11 — Canonical #322–#332)
322. `offline_content_packages` (`OfflineContentPackage`) · 323. `download_records` (`DownloadRecord`) · 324. `download_queues` (`DownloadQueue`) · 325. `sync_records` (`SyncRecord`) · 326. `sync_queues` (`SyncQueue`) · 327. `sync_conflicts` (`SyncConflict`) · 328. `device_registrations` (`DeviceRegistration` — *reconcile w/ Part 20 `NotificationDevice`*) · 329. `offline_practice_attempts` (`OfflinePracticeAttempt`) · 330. `local_content_versions` (`LocalContentVersion`) · 331. `content_manifests` (`ContentManifest`) · 332. `storage_usage_records` (`StorageUsageRecord`).

## 5. Planned APIs (`/api/v1/offline/`)
Download authorization, content manifest, version check, incremental sync push/pull, conflict resolution, offline attempt submission, download status, device sync status, and content revocation (all authenticated, RBAC/subscription-checked, idempotent).

## 6. Unresolved Decisions & Parts 1–23 Review
- **Totals:** **332 canonical-numbered planned DB entities** (before final consolidation pass) · **613+ planned tests** (23 in Part 23; **0 executed**).
- **Unresolved Decisions:** Android SQLite encryption library (e.g., SQLCipher vs. keystore-backed), web IndexedDB encryption scope, DRM/offline video provider licensing, max offline package retention & subscription-expiry grace window, and background sync behavior under OS battery restrictions (WorkManager / browser limits).
