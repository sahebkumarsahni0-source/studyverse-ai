# STUDYVERSE AI — Multi-Language Localization, Translation & Accessibility Specification

**Version:** 0.1 (Part 27 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Application Code Written)  
**Status:** Design draft only — localization/translation/accessibility not yet implemented or tested.  
**Preserved Requirements:** Parts 1–26 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 28** before architecture sign-off/implementation.
2. Initial priority: **Hindi**, **English**, and **Hinglish**; architecture ready for Urdu (RTL), Bengali, Bhojpuri, Maithili, Marathi, Gujarati, Punjabi, Tamil, Telugu, Kannada, Malayalam, Odia, Assamese, Sanskrit, and other configurable languages.
3. Never claim a language or accessibility feature is fully supported until translation, rendering, and real-device tests pass.
4. Preserve mathematical formulas, chemical equations, code, units, legal/govt terminology, and canonical exam/question identities during translation.
5. Never send private student chats or personal documents to external translation providers without legal basis & consent.

---

## 1. Core Scope
- **Language Selection:** Onboarding, settings, default detection (never auto-switched without consent), manual override, preview, module-level availability, cross-device sync.
- **Centralized Translation:** Static UI keys (zero hardcoded visible UI text), dynamic educational content, AI + human review, version history, `Draft` → `Machine Translated` → `Human Review` → `Approved` → `Published`.
- **Module Integrations:** AI Teacher (Part 5 — language switching, bilingual & simple explanations), Question Bank (Part 12 — single canonical `Question` identity), Exams (Part 2 — official exam lang ≠ study lang), Voice STT/TTS (honest unsupported states + text fallback), Subtitles/Transcripts (Part 15 — machine vs. human labels), Mock Tests (Part 8 — never auto-alters official timing/scoring), Answer Checker (Part 9 — estimated ≠ official marks), Global Search (Part 19), Notifications (Part 20), Admin Localization Dashboard (Part 18).
- **Accessibility & Inclusion:** WCAG-aligned design (screen readers, semantic headings, keyboard nav, focus rings, contrast, reduced motion, non-color cues, image alt text), visual/reading prefs (font size/family, spacing, reading width, light/dark, orientation), learning accessibility (simple steps, audio, diagram descriptions, adjustable difficulty — kept strictly separate from scoring).

## 2. Database Entities (13 Planned #383–#395)
383. `supported_languages` (`SupportedLanguage`) · 384. `user_language_preferences` (`UserLanguagePreference`) · 385. `translation_keys` (`TranslationKey`) · 386. `translation_values` (`TranslationValue`) · 387. `localized_contents` (`LocalizedContent`) · 388. `translation_versions` (`TranslationVersion`) · 389. `translation_reviews` (`TranslationReview`) · 390. `translation_approvals` (`TranslationApproval`) · 391. `language_availabilities` (`LanguageAvailability`) · 392. `terminology_dictionaries` (`TerminologyDictionary`) · 393. `translation_providers` (`TranslationProvider`) · 394. `translation_quality_reports` (`TranslationQualityReport`) · 395. `accessibility_preferences` (`AccessibilityPreference`).
*(Reconcile `LocalizedContent` w/ Part 12 `QuestionTranslation` so one canonical translation layer serves Question Bank & beyond.)*

## 3. Parts 1–27 Totals & Unresolved Decisions
- **Planned DB Entities:** **395 canonical-numbered** (before final consolidation pass across Parts 5–27).
- **Planned Test Cases:** **695+ total** (19 new Part 27 tests; **0 executed**).
- **Unresolved Decisions:** External translation/STT/TTS provider selection per Indian language, RTL Urdu layout milestone, offline translation bundle size limits, regional-language human reviewer staffing, and WCAG target conformance level (AA baseline).

---

## Part 28 Cross-Reference — Language & Accessibility Preservation
- Personalization always respects `UserLanguagePreference` (HI/EN/Hinglish/regional) and `AccessibilityPreference` (text size, audio, reduced motion) and never overrides them automatically.
