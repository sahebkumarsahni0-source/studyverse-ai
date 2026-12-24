# STUDYVERSE AI — AI Answer Checker & Handwritten Evaluation Specification

**Version:** 0.1 (Part 9, Sections 1–34 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete through Section 34 — **no code written and no live OCR/evaluation provider configured.**

---

## 1. Objective & Non-Negotiable Disclaimers
Evaluates handwritten images, typed answers, multi-page/scanned PDFs, and Q+A submissions across short/long descriptive, Math, Science, Hindi, and English answers for quality, accuracy, completeness, and relevance.

**Mandatory Disclaimer (shown on every evaluation result):**
> *"These marks are AI-generated estimates for learning purposes. Actual examination marks may differ."*

- Never claim AI-estimated marks are official marks.
- Never pretend unclear handwriting was read accurately.
- Never fabricate marking rubrics, answer keys, or confidence percentages without a documented calibration methodology.

## 2. Dashboard & 4 Submission Methods
- **Home Screen:** Start New Evaluation, Upload Answer Sheet, Upload Question Paper, Enter Manually, Previous Evaluations, Recent Feedback, History, Pending Processing, Recommended Improvements. Filters: exam, subject, chapter, date, status, answer type.
- **A. Handwritten Images:** Camera/gallery, multi-image, preview, crop, rotate, reorder, retake, remove.
- **B. Typed Answer:** Hindi, English, Hinglish, paragraphs, headings, math expressions, basic formatting.
- **C. PDF Answer Sheet:** Multi-page, scanned & text-based, page preview/selection, processing status.
- **D. Question + Answer Together:** Question image/text, answer, subject, exam, max marks. Never evaluates against an unrelated/missing question.

## 3. Handwriting OCR, Multi-Page & Question Matching
- **OCR Pipeline (10 steps):** Validate → quality check → page boundaries → deskew/rotate → enhance → detect handwriting → extract (Hindi, English, mixed, numbers, math/science symbols) → preserve structure → flag uncertain words/symbols → student confirmation/edit when low confidence.
- **Multi-Page Processing:** Preserves order, detects duplicates/blanks/rotation, tracks continuations across pages, asks student to confirm uncertain associations.
- **Question Matching:** Uses numbering, headings, question paper, similarity, layout, and student confirmation. Never confidently assigns an answer to the wrong question.

## 4. 5 Evaluation Modes, Rubric Engine & Step-Wise Marks
- **Modes:** `Basic`, `Detailed`, `Examination-Oriented` (verified rubric if available), `Practice Feedback`, `Mathematics Evaluation`.
- **Rubric Engine:** Configurable by subject, question type, exam, max marks, and official marking scheme (when available). Without an official scheme, explicitly label as *AI-generated general educational assessment*.
- **Step-Wise Marks:** Displays max marks, estimated marks, criteria-wise breakdown, missing points, incorrect points, and deduction reasons.
- **10 Quality Dimensions:** Accuracy, relevance, completeness, conceptual understanding, logical flow, clarity, examples, terminology, language quality, presentation.

## 5. Subject-Specific Checkers & Improved Answers
- **Mathematics:** Formula, substitution, steps, signs, units, notation, final answer; deterministic calculation verification where possible; accepts valid alternative methods and equivalent expressions.
- **Science:** Concepts, definitions, formulas, units, diagrams & visible labels (never claims to verify unreadable diagram details).
- **Language & Literature (Hindi/English):** Meaning, relevance, grammar, spelling, structure, vocabulary, literary understanding; separates language errors from conceptual errors.
- **Improved Answers:** Clearly labelled AI-suggested versions in 5 styles (`Simple`, `Short Exam`, `Detailed Exam`, `Point-wise`, `Beginner-friendly`), never replacing student's original answer.
- **Common Mistake Detection:** Feeds repeated errors into personal weak-topic analysis.

## 6. Low-Confidence Handling, History & Human Review
- **Low Confidence:** Explains cause (blur, missing Q, incomplete, poor OCR, missing rubric, complex math), highlights uncertain text, requests clarification/edit, avoids unreliable scores.
- **History & Improvement Tracking:** Private per user; re-evaluation never overwrites prior evaluations; compares only comparable rubrics/types.
- **Human Review:** Authorised reviewers can inspect OCR, fix matching/criteria, record revised marks and comments. Preserves **both** original AI evaluation and human-reviewed version with reviewer ID, timestamp, reason, and audit log.

## 7. Integrations (AI Teacher, Question Bank, Mock Test)
- **AI Teacher:** *"Understand My Mistake"* launches with question, student answer, extracted text, feedback, verified answer, subject/chapter/topic, and language (no unrelated private data).
- **Question Bank:** Uses verified answers/explanations where available; preserves source metadata; flags unverified keys.
- **Mock Test:** Supports subjective questions; keeps objective & subjective scores separate; shows provisional/pending vs. final states without blocking objective results.

## 8. Modular Architecture, Storage Security & Cost Controls
- Separated configurable providers: OCR, handwriting recognition, vision, text evaluation, deterministic calculation, rubric engine, file processing. Backend-only API keys.
- Private access-controlled storage (no public URLs), type/size/page/rate limits, malware scanning where supported, temp cleanup, retention & deletion policies, prompt-injection defense (uploads treated as untrusted data).
- Quotas for `Free`, `Pro`, `Premium` tracking evaluations, pages, images, OCR, tokens, cost, failures, retries; idempotency prevents double charges.

## 9. 13 Processing Statuses
`UPLOADED` · `UPLOAD_FAILED` · `PENDING_OCR` · `OCR_PROCESSING` · `OCR_COMPLETED` · `NEEDS_TEXT_CONFIRMATION` · `PENDING_EVALUATION` · `EVALUATING` · `EVALUATION_COMPLETED` · `LOW_CONFIDENCE` · `NEEDS_HUMAN_REVIEW` · `FAILED` · `CANCELLED`.


---

## 10. Cross-Module Integration & Data Ownership (Section 36)

| Module | Single-Source Ownership | How AI Answer Checker Integrates |
|---|---|---|
| Authentication | Users, sessions, account status | Enforces authenticated access & active status on every upload/eval API |
| Student Profile | Multi-exam profiles, language, level | Binds evaluation to `exam_profile_id` and preferred response language |
| Exam Catalogue | Exams, patterns, official schemes | Pulls exam metadata & verified rubric bindings |
| Syllabus Management | Versions, subjects, chapters, topics | Tags evaluations & detected mistakes to immutable syllabus versions |
| Question Bank | Questions, verified keys, explanations | Supplies verified reference answers & rubrics when linked |
| PYQ System | Genuine paper/year/source metadata | Preserves PYQ provenance during subjective evaluation |
| AI Teacher | Conversations, RAG, step-by-step help | *"Understand My Mistake"* passes scoped Q/answer/feedback/topic context |
| Mock Test | Test attempts, objective scores | Evaluates subjective answers asynchronously; keeps objective vs. subjective scores distinct |
| Student Performance | Aggregated weak topics & trends | Receives repeated mistake signals (separating estimated vs. objective scores) |
| Study Planner | Daily tasks & schedules | Offers opt-in revision/practice tasks from detected weak points |
| Notifications | Channels & user preferences | Sends OCR-needs-confirmation, evaluation-complete & failure alerts |
| Admin Dashboard | Rubrics, models, review queue, audit | RBAC-protected rubric versioning, quality monitoring & human review |
| Subscription System | Plans (`Free`/`Pro`/`Premium`), quotas | Enforces evaluation/page/image/OCR/token limits & prevents double charges |
| File Storage | Private object storage & lifecycle | Stores answer sheets privately (no public URLs), temp cleanup & retention |

## 11. Parts 1–9 Final Quality Review (Section 37)
- **Aligned Across Parts 1–9:** No contradictions on RBAC, multi-exam profile isolation, Hindi/English/Hinglish Unicode integrity, immutable syllabus/attempt/rubric versioning, honest uncertainty/disclaimers, or backend-only API keys.
- **Schema Consolidation Items Before Migrations:**
  1. Unify Part 6 `QuestionCollection`/`Item` and Part 7 `ImportantQuestionCollection`/`Item` into one canonical table pair.
  2. Share `AIProvider` / `AIModelConfiguration` (Part 5) across AI Teacher, Question Generation (Part 6), Exam Intelligence (Part 7), and Answer Checker OCR/Eval (Part 9) rather than duplicating provider tables.
  3. Share a single private file-storage metadata abstraction across AI attachments (Part 5) and answer sheet uploads (Part 9).
- **Expected Upcoming Specs:** Study Planner + Smart Timetable + Revision + Spaced Repetition (Part 10), Subscriptions/Payments, full Admin Dashboard UI, and Deployment/Windows Setup Guide.
- **Unresolved Technical Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector-store/object-storage/payment providers, web cookie vs. header token auth, deletion grace period, minor/DPDP consent flow, Android offline scope, rank minimum cohort threshold, and confidence calibration methodology for descriptive scoring.
