# STUDYVERSE AI — UI/UX Testing Plan

**Version:** 0.1 (Part 4)  
**Last Updated:** 2026-12-22  
**Execution Status:** **0 tests executed** (no code written yet).

---

## Planned Functional & Visual UI Tests
- [ ] **Splash & Welcome:** Routes correctly (Login / Onboarding / Dashboard); no infinite hang; language switch works.
- [ ] **Login & Registration:** Validation messages, show/hide password, Google login button, error/suspension handling, terms checkbox.
- [ ] **Onboarding (11 Steps):** Forward/back editing, progress bar, saving & resuming incomplete onboarding, govt-exam-only skips school fields.
- [ ] **Home Dashboard:** All 11 sections render live backend data, exam switcher updates dashboard without leaking other profiles, empty state for brand-new user.
- [ ] **Bottom Nav & Desktop Sidebar:** All 5 tabs open correct screens, active state highlights, Android/browser back works cleanly without duplicate pushes.
- [ ] **Learn → Subject → Chapter → Topic:** Strict hierarchy, isolated to active profile, Mark Complete updates progress, Ask AI Teacher opens context.
- [ ] **Search:** Suggestions, recent searches, filters, empty/no-results states, respects exam permissions.
- [ ] **Notifications:** Unread badge, mark one read, mark all read, deep-link open, preference toggles.
- [ ] **Profile & Settings:** Edit profile validation, Theme persistence (Light/Dark/System), Language switch, Sessions, Logout confirmation, Account deletion request.
- [ ] **Bookmarks & Study History:** Save/search/filter/remove with confirmation; user isolation verified.
- [ ] **Responsive Layout:** No horizontal overflow on Android phone (`360px`), tablet (`768px`), laptop (`1280px`), desktop (`1440px+`).
- [ ] **Light & Dark Themes:** WCAG AA contrast verified across buttons, cards, inputs, modals, and Hindi Devanagari text.
- [ ] **Accessibility & Resilience:** Keyboard tab navigation, focus indicators, screen-reader labels, 6 UI states tested under simulated slow/offline APIs.

## Part 18 Cross-Reference — Admin UI Verification (Planned, 0 Executed)
- [ ] Unauthorized admin action buttons hidden + backend `403` verified; high-risk confirmation dialogs; keyboard navigation & WCAG AA contrast; mobile responsive essential admin ops.

## Part 19 Cross-Reference — Search UI Verification (Planned, 0 Executed)
- [ ] Debounced autocomplete, keyboard navigation, Hindi/Hinglish Unicode rendering, zero endless loaders, voice-permission denial handling, OCR low-conf confirmation, and accessible result cards.

## Part 23 Cross-Reference — Offline UI Verification (Planned, 0 Executed)
- [ ] Honest offline/online banner on real disconnects, pending sync badge, conflict side-by-side resolver, unsynced delete warnings, storage cleanup confirmations, and Hindi/English labels.
