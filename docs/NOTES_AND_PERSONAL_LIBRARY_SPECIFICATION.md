# STUDYVERSE AI — Digital Notes, Smart Notebook & Personal Library Specification

**Version:** 0.1 (Part 14 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written and no Notes system claimed operational.**

---

## 1. Objective & Core Principles
A private-by-default Digital Notes and Personal Study Library covering typed notes, digital drawings, Formula Book, Definitions, Vocabulary, Quick Revision Facts, PDF/image storage, OCR extraction, AI-assisted notes, mind maps, offline-aware sync, export, and optional permissioned sharing.
- **Student-written vs. AI-generated** content is always clearly distinguished.
- **Original files & source references** are preserved intact (never silently overwritten).
- **No model training** on private student notes without explicit, valid consent.

## 2. Dashboard, Rich Text & Drawing Canvas
- **Notes Dashboard:** Recent, My Notes, Subject/Chapter-wise, Important, Pinned, Recently Edited, Offline Available, Formula Book, Definitions, Vocabulary, Uploaded Docs, AI-Generated, Archived (real counts only) + quick actions.
- **Rich Text Editor:** Headings, paragraphs, bold/italic/underline/strikethrough, bullet/numbered lists, checklists, alignment, tables, links, images, math formulas, scientific symbols, code blocks, accessible highlights/colors — **XSS-safe rendering** preserving formatting across saves.
- **Digital Handwriting & Drawing Canvas:** Finger/stylus/mouse, pen, eraser, sizes, colors, undo/redo, clear, basic shapes, freehand diagrams & annotations. Never claims pressure sensitivity or advanced handwriting recognition unless actually implemented and tested.

## 3. Organization, Formula, Definitions, Vocabulary & Quick Revision
- **Organization:** Folders/subfolders/subject/exam/chapter/personal collections; rename/move/copy/reorder/pin/archive/delete/restore; link one note to multiple topics without duplicating stored bytes; syllabus changes flag mapping for review without rewriting notes.
- **Formula Book:** Name, expression, subject, chapter, topic, explanation, variables/meanings, units, example, application, related Qs, personal notes, source, language (accurate math rendering; AI explanations labelled).
- **Definitions & Vocabulary:** Definitions (term, meaning, simple/detailed, example, subject, topic, source). Vocabulary (English word, Hindi meaning, Hinglish explanation, pronunciation guidance if available, example, synonyms/antonyms, related words, notes — no invented dictionary citations or fake audio).
- **Quick Revision Facts:** Dates, history, science, definitions, formulas, schemes, current affairs facts with source attribution preserved.

## 4. Uploads, OCR, PDF Reader, AI Notes & Mind Maps
- **Uploads:** PDF, JPG, JPEG, PNG, WEBP, TXT, DOCX (where supported) — configurable size/page/storage/quota limits, **file signature (magic byte) validation**, malware scan where supported, private storage (no public URLs).
- **OCR & Extraction:** Hindi/English where supported; headings/paragraphs/lists/tables/formulas; confidence flags & manual editing; original file & page refs preserved.
- **PDF Reader & Annotations:** Page nav, zoom, search extracted text, bookmarks, page-specific notes, highlights (where supported), reading progress; annotations stay private.
- **AI-Assisted Notes & Summaries:** Explain→notes, short/detailed/revision notes, summaries, formulas, definitions, flashcards, quizzes, Q&A, mind-map outline. Preview & edit before saving; never overwrites personal notes silently; never fabricates quotes/pages.
- **Interactive Mind Maps:** Manual create/edit (central topic, branches, sub-branches, labels, connections, color groups, node notes, export/preview) + editable AI-suggested structures. Never passes off a static image as an interactive map.

## 5. Search, Auto-Save, Versioning, Offline Sync & Exports
- **Unified Search:** Titles, content, folders, formulas, definitions, vocabulary, tags, extracted text + 13 filters, indexed pagination, strict owner isolation.
- **Auto-Save & Version History:** Save status, last saved timestamp, `NoteVersion` history, restore, undo/redo, safe conflict resolution (never overwrites newer edits with older saves).
- **Offline-Aware Sync:** Selective mark-for-offline, secure local storage, offline editing, pending queue, sync status, conflict detection, retries. Never promises offline access to undownloaded items.
- **Recycle Bin, Export & Backup:** Recovery period before permanent deletion; exports in PDF, TXT, DOCX (where supported), JSON backup (single note, folder, subject, Formula Book, revision notes) with preview and private authenticated downloads.

## 6. Private Sharing, Notifications, Admin & Integrations
- **Sharing (Private by Default):** Explicit student action only — `Private`, `View Only`, `Comment`, `Edit`, expiry, revoke, audit history. Parent/Teacher connections **never** automatically expose all student notes.
- **Notifications:** Revision due, pending review, sync completed, saved reminders — respects quiet hours & permissions; zero reminders for deleted/archived notes.
- **Admin Controls:** Templates, official material, shared approved resources, upload/storage/AI limits, health. Admins have **no** unrestricted access to private student notes (audited exceptional operational access only).
- **Cross-Module Integration (10 Modules):** AI Teacher, Question Bank, Exam Intelligence, Mock Tests, AI Answer Checker, Study Planner (opening a note never auto-completes revision — requires recall/quiz), Performance Analytics, Current Affairs, Flashcards, Student Profile.

## 7. Database Models (23) & APIs
`StudentNote`, `NoteVersion`, `NoteFolder`, `NoteFolderItem`, `NoteTag`, `NoteBookmark`, `NoteAttachment`, `NoteAnnotation`, `NoteShare`, `NoteSharePermission`, `FormulaEntry`, `DefinitionEntry`, `VocabularyEntry`, `QuickRevisionFact`, `MindMap`, `MindMapNode`, `MindMapConnection`, `DocumentExtractionJob`, `OCRResult`, `NoteRevisionSchedule`, `NoteSyncRecord`, `NoteExportJob`, `NoteAccessAudit`.

## 8. Parts 1–14 Final Quality Review
- **Totals:** **189 planned DB entities** and **314+ planned test cases** across Parts 1–14.
- **Schema Consolidation Items Before Migrations (10 total):**
  1. Unify `QuestionCollection`/`Item` (Parts 6, 12) + `ImportantQuestionCollection`/`Item` (Part 7).
  2. Reconcile `StudentTopicPerformance` (Part 7) + `TopicPerformanceSummary` (Part 11).
  3. Unify `QuestionLicense` (Part 12) + `QuestionSourcePermission` (Part 6).
  4. Consolidate `QuestionExamMapping`/`SubjectMapping`/`TopicMapping`.
  5. Share `AIProvider`/`AIModelConfiguration` across all AI modules.
  6. Share one private file-storage metadata abstraction across AI attachments, answer sheets, PDF reports, Current Affairs PDFs, and `NoteAttachment`.
  7. Share one unified notification preference & delivery service.
  8. Reuse canonical `Question` references inside `CurrentAffairsQuestion`.
  9. Reconcile `NoteRevisionSchedule` (Part 14) with `RevisionSchedule` (Part 10) via `linked_ref_type`/`id`.
  10. Reconcile `OCRResult` / `DocumentExtractionJob` (Part 14) with `OCRProcessingJob` / `ExtractedAnswerText` (Part 9) into a shared OCR pipeline where practical.
- **Unresolved Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment/news-API providers, web cookie vs. header token auth, deletion grace period, minor/DPDP consent flow, Android offline storage encryption & scope, rank cohort min size, descriptive confidence calibration, spaced-repetition params, aggregation cadences, coding-Q evaluation policy, and rich-text/canvas library choices.
