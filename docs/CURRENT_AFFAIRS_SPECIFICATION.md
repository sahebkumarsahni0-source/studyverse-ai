# STUDYVERSE AI — Current Affairs, Daily News & GK Specification

**Version:** 0.1 (Part 13, Sections 1–30 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete through Section 30 — **no code written and no live news feed connected yet.**

---

## 1. Objective & Integrity Rules
Delivers fact-checked, examination-oriented Current Affairs and General Knowledge integrated with Question Bank, AI Teacher, Mock Tests, Study Planner, Flashcards, and Performance Analytics.
- **Never** fabricate news, events, statistics, rankings, dates, sources, or government announcements.
- **Separate** publication date and event date (mark unavailable if unverified).
- **Separate** verified facts from AI-generated summaries and quiz questions.
- **Copyright & Licensing:** No unauthorized scraping or full reproduction of copyrighted news articles; preserve attribution & source links.

## 2. Dashboard, 25 Dynamic Categories & Exam Mapping
- **Dashboard:** Today's, Latest, National, International, Bihar Special, Govt Schemes, Economy & Banking, Science & Tech, Sports & Awards, Daily Quiz, Weekly Revision, Monthly Compilation, Saved, Recently Read + exam/subject/category/date/language filters (real counts only).
- **25 Admin-Extensible Categories:** National, International, Bihar State, Other State, Indian Economy, Banking & Finance, Government Schemes, Science & Tech, Space & Research, Environment & Climate, Sports, Awards & Honours, Important Appointments, Defence & Military Exercises, Reports & Rankings, Important Days & Themes, Summits & Conferences, Books & Authors, Art & Culture, Education & Employment, Health & Public Welfare, Agriculture & Rural Dev, Infrastructure & Transport, International Organizations, Legal & Constitutional Developments.
- **Exam Mapping:** Links items to relevant exams (UPSC, BPSC, Bihar Police, SSC, Railway, Banking, State PSC, Defence, Teaching) with a brief educational reason.

## 3. Trusted Sources & Controlled Ingestion Pipeline
- **Primary Sources First:** PIB, GoI ministries/departments, Bihar Govt portals, RBI, SEBI, ECI, ISRO, DRDO, Supreme Court/official courts, UN, World Bank, IMF; licensed reputable news publishers where secondary context is needed. Source reliability ratings documented.
- **Ingestion Methods:** Official RSS, authorised APIs, licensed data providers, official website publications, authorised manual entry, approved uploads.
- **12-Step Pipeline:** Collect → pub date → extract → language → classify → duplicate check → extract facts → map exams → AI summary → validate → editorial review → publish.

## 4. Special Sections
- **Daily / Weekly / Monthly Compilations:** Exact date ranges, missing-day disclosure, historical preservation on corrections, previewable **PDF exports** with proper Hindi & English fonts (legally permitted content only).
- **Bihar Current Affairs Special:** Official Bihar Govt schemes, budget, economy, education, employment, agriculture, infra, health, appointments, awards, verified district updates linked to BPSC/Bihar Police.
- **Government Schemes & Policies:** Name, ministry, launch date, objective, beneficiaries, eligibility, benefits, application, portal, funding, updates. Strictly distinguishes `proposed`, `approved`, and `implemented`.
- **Reports, Rankings & Indexes:** Clearly distinguishes publication year, data collection period, and release date; never mixes editions or invents rankings.

## 5. AI Summaries, 12 Quiz Modes, Flashcards & Personalization
- **9-Part AI Summary (Hindi/English/Hinglish):** Simple explanation, detailed explanation, important facts, background, exam relevance, concept links, terminology, quick revision points — strictly grounded in source material (clearly labelled AI-generated).
- **12 Practice Modes:** Daily, Weekly, Monthly, Category, Bihar, Banking/Economy, National, International, Exam-specific, Mixed, Revision, Weak-topic quizzes (AI Qs clearly labelled; never PYQs).
- **Flashcards & Spaced Repetition:** Integrates with Part 10 for people, orgs, schemes, awards, appointments, events, dates, reports, rankings, facts.
- **Relevance Labels:** `High Relevance`, `Medium Relevance`, `General Awareness` (with reason; zero guarantees or implied leaks).
- **Personalised Feed:** Exam, subjects, language, saved categories, reading history, quiz perf — includes **"Show All Categories"** toggle.
- **AI Teacher & Timelines:** Pass article context safely (prompt-injection hardened). Chronological verified timelines only (no speculation).
- **Bookmarks, Notes, Offline & Notifications:** Private notes, copyright-safe offline caching (never claimed for every article), quiet-hours/category/frequency/language notifications.

## 6. Editorial, Fact-Checking & Freshness Workflow
- **Workflow:** `Draft` → `Source Checked` → `AI Summary Generated` → `Editorial Review` → `Verified` → `Published` (+ `Needs Correction`, `Rejected`, `Archived`, `Withdrawn`).
- **Source Conflicts:** Log disagreement, compare dates, prefer primary authoritative source, route unresolved claims to human review.
- **Corrections & Freshness:** Preserve prior versions, record reviewer/date, display correction notice, notify affected students for significant edits. Flag outdated schemes/stats/appointments without deleting history.

## 7. Database Models (27)
`NewsArticle`, `NewsArticleVersion`, `NewsSource`, `NewsSourceReliability`, `NewsCategory`, `NewsTag`, `NewsExamMapping`, `NewsSubjectMapping`, `NewsSummary`, `NewsTranslation`, `NewsFact`, `NewsFactSource`, `NewsReview`, `NewsCorrection`, `NewsTimelineEvent`, `CurrentAffairsQuiz`, `CurrentAffairsQuestion`, `CurrentAffairsAttempt`, `NewsBookmark`, `NewsCollection`, `NewsCollectionItem`, `CurrentAffairsFlashcard`, `NewsReadingActivity`, `NewsNotificationPreference`, `NewsIngestionJob`, `NewsDuplicateRecord`, `NewsReport` (detailed in `DATABASE_SCHEMA.md`).


---

## 8. Security, Copyright & Scalability (Section 31)
- **Security & Copyright:** Backend RBAC, secure source management, safe doc processing, validation, rate limits, audit logs, private storage, prompt-injection defense (imported articles treated as untrusted data), student isolation, copyright/licensing checks. Ingestion & provider credentials stay backend-only.
- **Scalability:** Indexed news tables, pagination, background ingestion, duplicate detection, caching, scheduled updates, AI usage limits, PDF generation queues, monitoring, source failure handling.

## 9. Cross-Module Integration (15 Modules — Section 32)
Authentication · Student Profiles · Exam Catalogue · Syllabus · AI Teacher · Question Bank · Exam Intelligence · Mock Test · AI Answer Checker · Study Planner · Revision & Flashcards · Performance Analytics · Notifications · Admin Dashboard · Subscription System.

## 10. Parts 1–13 Final Quality Review
- **Aligned:** Zero contradictions on source reliability, factual verification, copyright/anti-scraping, AI labelling, multilingual support, privacy/RBAC, and versioning.
- **Schema Consolidation Items Before Migrations (8 total):**
  1. Unify `QuestionCollection`/`Item` (Parts 6, 12) + `ImportantQuestionCollection`/`Item` (Part 7).
  2. Reconcile `StudentTopicPerformance` (Part 7) + `TopicPerformanceSummary` (Part 11).
  3. Unify `QuestionLicense` (Part 12) + `QuestionSourcePermission` (Part 6).
  4. Consolidate `QuestionExamMapping`/`SubjectMapping`/`TopicMapping`.
  5. Share `AIProvider`/`AIModelConfiguration` across all AI modules.
  6. Share one private file-storage metadata abstraction (incl. compiled PDFs).
  7. Share one unified notification preference & delivery service (incl. `NewsNotificationPreference`).
  8. Reuse canonical `Question` bank references inside `CurrentAffairsQuestion` where shared.
- **Unresolved Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment providers, licensed news API/RSS feed providers, web cookie vs. header token auth, deletion grace period, minor/DPDP consent flow, Android offline scope, rank cohort minimum, descriptive confidence calibration, spaced-repetition parameters, aggregation cadences, and coding-question evaluation policy.
