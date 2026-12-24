# STUDYVERSE AI — Global Search Engine, Smart Discovery & Personalized Recommendation Specification

**Version:** 0.1 (Part 19 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Phase:** Phase 0 — Specification Collection (No Application Code Written)  
**Status:** Design draft only — search engine not yet implemented or operational.  
**Preserved Requirements:** Parts 1–18 fully preserved without weakening privacy, security, consent, or verification rules.

---

## Critical Constraints
1. No application coding yet; wait for **Part 20** before implementation.
2. Never display fake search results, unavailable content, or invented snippets/metadata.
3. Enforce backend permissions, subscription access, and privacy before returning **any** result or suggestion.
4. Full Unicode support for Hindi, English, Hinglish, and mixed queries.
5. Keep architecture scalable and cost-efficient (PostgreSQL FTS + `pgvector` + Redis first; flexible for future search engine migration).

---

## 1. Main Objective & Searchable Scope
Unified Global Search across all authorized platform modules:
Examinations, Subjects, Chapters, Topics, Questions, Verified PYQs, Important Questions, Mock Tests, AI Teacher conversations (owner-only where permitted), Study Notes, Formulae, Current Affairs, Videos, Courses, Teachers, Live Classes, Doubts, Community discussions, Flashcards, and Study materials.

## 2. Global Search Interface
- Search input, search icon, clear button, optional voice search entry, recent searches, suggestions, loading indicator, history, category filters, result count where available.
- Responsive across mobile, tablet, laptop, and desktop; non-obstructive placement.

## 3. Multilingual Search (Hindi / English / Hinglish)
- Handles Devanagari, Latin, transliterated Hinglish, and mixed Hindi-English queries (e.g., `भारत का संविधान`, `Indian Constitution`, `Bharat ka samvidhan`, `गणित के महत्वपूर्ण प्रश्न`, `SSC GD reasoning practice`, `Bihar Police previous year question`).
- Full Unicode normalization, spelling/transliteration tolerance without silently changing query meaning.

## 4. Searchable Content Registry (16 Core Categories)
Exam Catalogue, Subjects/Syllabus, Question Bank, Verified PYQs, Important Questions, Mock Tests, Current Affairs, Video Courses, Video Lectures, Study Notes, Formula Book, Flashcards, Community Discussions, Doubt-Solving, Teacher Profiles, Live Class Listings. Each retains source module identity and original permission rules.

## 5. Suggestions, Autocomplete & Filters
- Debounced suggestions (exams, subjects, chapters, topics, questions, popular non-private searches, related resources); desktop keyboard navigation; zero private/restricted items leaked in suggestions.
- Dynamic category-specific filters:
  - **Questions:** Exam, Subject, Chapter, Topic, Difficulty, Type, PYQ Year, Verified vs. AI-generated.
  - **Videos:** Exam, Subject, Chapter, Teacher, Language, Free/Paid, Recorded/Live.
  - **Current Affairs:** Date, Category, Exam, Language.
  - **Mock Tests:** Exam, Subject, Difficulty, Test Type, Free/Paid.

## 6. Search Result Page & Intent Detection
- Displays title, short description, category, exam/subject/topic mapping, language, verification status, access status, and supported metadata only.
- Tabs: `All`, `Exams`, `Questions`, `Tests`, `Videos`, `Notes`, `Current Affairs`, `Community`. Helpful refinement suggestions on zero results.
- Intent detection (learn topic, definition, solve Q, PYQ, mock test, lecture, revision notes, current affairs, doubt, syllabus); falls back to standard results when uncertain.

## 7. Personalization, Module Search & Related Content
- Transparent personalization using permitted settings (exam, subjects, class, language, level, weak topics, study plan, saved items, learning activity); no unnecessary sensitive data.
- Reuses unified backend engine for module-specific searches (Question Bank, Notes, Current Affairs, Video Learning, Community, Mock Tests).
- Related-content recommendations only show existing, accessible items (never presenting locked paid content as immediately open).

## 8. Voice & Image Search
- **Voice Search:** Device/provider-supported Hindi & English STT; explicit mic permission; review/edit text before executing; handles denial/failure/unsupported device; no continuous recording or unnecessary uploads.
- **Image Search:** Textbook Q, math problem, diagram, handwritten topic, screenshot; OCR/image extraction with low-confidence confirmation/edit; upload validation, size limits, secure temporary storage.

## 9. Search History, Saved Searches & Alerts
- Private per-user history (`RecentSearch`): view, delete single, clear all, auto-retention expiry, disable history option. Never exposed to other students, teachers, or parents without valid permission.
- `SavedSearch` + `SearchAlert`: save, rename, remove, pause/resume alerts respecting notification prefs and anti-spam limits.

## 10. Content Freshness & Cross-Module Integration (22 Modules)
- Lifecycle-aware indexing: immediate/queued updates on publish, edit, delete, retire, syllabus version change, and Current Affairs corrections.
- Integrated with: Auth, Student Profiles, Exam Catalogue, Syllabus, AI Teacher, Question Bank, Exam Intelligence, Mock Tests, Answer Checker, Study Planner, Revision/Flashcards, Performance Analytics, Current Affairs, Notes/Formula Book, Video Learning, Live Classes, Community/Doubt Solving, Parent Dashboard, Teacher Portal, Admin Control Center, Notifications, and Subscriptions/Payments.

---

## Parts 1–19 Review & Unresolved Decisions
- **Schema Check:** Reuses canonical source tables; adds 10 planned search entities (#279–#288 → **288 canonical-numbered planned DB entities** before ~20 noted consolidations).
- **Planned Tests:** 33 planned search test cases added (**517+ total planned; 0 executed**).
- **Unresolved Technical Decisions:**
  1. Final embedding model & vector dimension for `pgvector` (multilingual Hindi/English/Hinglish quality vs. cost).
  2. Whether a dedicated search engine (OpenSearch/Meilisearch/Typesense) is deferred until concrete scale thresholds.
  3. On-device vs. cloud STT provider for voice search.
  4. Retention window for `RecentSearch` and anonymized `SearchQueryLog`.
  5. Image-search OCR reuse of Part 9/14 pipeline vs. lightweight dedicated endpoint.
  6. Exact cache TTL and permission-key segmentation strategy in Redis.
- **Conflicts Checked:** Zero contradictions with Parts 1–18; explicitly preserves private notes/chats/DMs exclusion, paid access enforcement, PYQ vs. AI-generated distinction, and zero fake data.

---

## Part 24 Cross-Reference — Help Center Search
- Indexes published, authorized Hindi/English/Hinglish Help Center articles & FAQs (`HelpArticle`) into Part 19 Global Search with category filters and zero leakage of drafts or internal notes.
