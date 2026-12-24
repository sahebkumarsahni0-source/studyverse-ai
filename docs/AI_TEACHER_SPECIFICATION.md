# STUDYVERSE AI — AI Teacher System Specification

**Version:** 0.1 (Part 5 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete — no code or live provider integration implemented yet.

---

## 1. Objective & Philosophy
The AI Teacher is a patient, structured, interactive personal tutor—not a basic chatbot. It teaches concepts step by step, solves problems rigorously, adapts to the student's context and level, uses verified RAG knowledge where available, diagnoses misconceptions, and operates strictly within permitted plan quotas and safety boundaries.

## 2. Student AI Teacher Screen (17 Real Controls)
Responsive across Android mobile, tablets, laptops, desktops, and web browsers. Zero decorative/dead buttons:
1. AI Teacher header (with active exam/subject/topic context badge)
2. New Chat button
3. Conversation history (list, search, rename, continue)
4. Chat messages (structured Markdown, math notation, source labels)
5. Student message input
6. Send button
7. Image upload button
8. PDF upload button
9. Voice input button
10. Language selector (`Hindi` / `English` / `Hinglish`)
11. Teaching mode selector
12. Stop generating button
13. Regenerate response button
14. Copy answer button
15. Helpful / Not Helpful feedback (plus Report Incorrect / Inappropriate)
16. Clear conversation option (with confirmation)
17. Delete conversation option (with confirmation)

## 3. Six Teaching Modes
- **A. Teach Mode (12-Step Structure):** Intro → simple meaning → basic concept → detailed explanation → definitions → real-life examples → step-by-step → formulas (if applicable) → common mistakes → key points → short practice questions → understanding check.
- **B. Explain Mode:** Easy explanations on demand (simple Hindi, English, Hinglish, with examples, step-by-step, beginner, or advanced).
- **C. Solve Mode:**
  - *Numerical (8 steps):* Given → to find → formula → why that formula → substitution → step-by-step calculation → final answer → verification.
  - *Theoretical:* Explain question → identify concept → develop logically → exam-appropriate answer. Never invent calculations or pretend unverified solutions are verified.
- **D. Practice Mode:** Generates/serves syllabus-aligned questions; checks answers, explains correct & wrong options, offers next question.
- **E. Revision Mode:** Definitions, formulas, key facts, short notes, past topics, previously incorrect questions with active recall.
- **F. Follow-up Mode:** Natural multi-turn continuity isolated strictly to the active conversation.

## 4. Context Awareness, 5 Personalisation Levels & Multilingual Support
- **Context:** Exam, class, board, subject, chapter, topic, preferred language, difficulty level, learning progress, prior concepts (editable anytime).
- **5 Levels:** `Beginner`, `Basic`, `Intermediate`, `Advanced`, `Competitive Examination Level`. (Maps cleanly onto Part 2's initial 3-tier onboarding selection with granular escalation inside AI Teacher.)
- **Languages:** `Hindi`, `English`, `Hinglish`. Understands mixed-language queries (e.g., *"Ohm law kya hota hai?"*), answers strictly in the selected language, supports mid-chat switching, and preserves math/scientific notation accurately.

## 5. Multimodal Inputs & Outputs
- **Image Question Input:** Validate type/size → secure storage → OCR/vision extraction → detect diagrams/math where supported → if confidence is low, show extracted text for student confirmation/correction → send confirmed text to AI Teacher. Never silently alter math symbols or guess unclear numbers.
- **PDF Learning Support:** Validate & enforce configurable limits (file size, page count, processing time, user storage, token budget) → extract text (OCR for scanned PDFs where supported) → summarise, explain, generate practice Qs/notes, answer Q&A. Clearly report failure if unreadable.
- **Voice Input (STT):** Tap mic → permission → record → transcribe → review text → send.
- **Voice Output (TTS):** Play, pause, resume, stop, voice selection where supported, language-appropriate pronunciation.
- Both STT and TTS use configurable providers and will **not** be claimed operational until configured and tested.

## 6. Verified Educational Knowledge (RAG) & Quality Control
- **Sources:** Official syllabi, official exam docs, verified textbooks, legally licensed material, teacher-reviewed explanations, verified question bank, approved study notes.
- **Retrieval Filters:** Exam, syllabus version, class, subject, chapter, topic, language, verification status (only verified/approved content — never rejected/unpublished).
- **Integrity:** Show source references only when actually retrieved; clearly distinguish general AI knowledge from verified syllabus content; **never** fabricate book names, page numbers, exam papers, answer keys, or citations.
- **Math Quality:** Computational validation for formulas, units, signs, and substitutions where appropriate.
- **Socratic Learning:** Guides students with hints/questions when learning a concept; gives full solution immediately when explicitly requested.

## 7. Provider-Independent Backend Architecture & Cost Management
- Abstract AI service layer supporting swappable providers & models.
- Responsibilities: provider config, model selection, validation, prompt building, context & RAG management, generation/streaming, error handling, retry/timeout policies, usage & cost tracking, rate limiting, logging.
- **Backend-Only Secrets:** API keys never enter React web, React Native APK, public JS, or Git.
- **Usage & Cost Tracking:** User ID, provider, model, request type, input/output tokens, estimated cost, status, duration, timestamp. Supports `Free`, `Pro`, `Premium`, and admin-defined quotas. Safe caching only (zero cross-user leaks).

## 8. Failure Handling, Safety & Privacy
- **Handled Failures:** Provider down, offline, timeout, rate limit, invalid upload, PDF/OCR failure, unsupported language, empty/oversized query, interrupted stream, quota exhausted, 500 error — always honest messages + retry where appropriate.
- **Prompt Injection Defense:** Uploaded images/PDFs and retrieved RAG chunks are treated strictly as **untrusted data**, never system instructions.
- **Academic Integrity:** Never assists with leaked exam papers, impersonation, or live-exam cheating.
- **Isolation & Feedback:** Conversations belong strictly to the authenticated user. Feedback types: Helpful, Not Helpful, Report Incorrect Answer, Report Inappropriate Content — reviewed only by authorised roles with audit logging.

## 9. Database Models (12)
`AIConversation`, `AIMessage`, `AIMessageAttachment`, `AIProvider`, `AIModelConfiguration`, `AIUsageLog`, `AIFeedback`, `AIErrorLog`, `AIKnowledgeDocument`, `AIKnowledgeChunk`, `AIKnowledgeSource`, `AIProcessingJob` (detailed in `DATABASE_SCHEMA.md`).

## 10. Admin Controls (AI Manager / Super Admin)
Manage AI providers, models, availability, feature toggles, quotas/plan limits, AI cost reports, error logs, student feedback queue, knowledge sources, and verification statuses — all audit-logged.

---

## Part 27 Cross-Reference — Multilingual AI Teacher
- Supports HI/EN/Hinglish/regional inputs, mid-chat language switching, bilingual & simple explanations, and preserves code/formulas/notation accurately (`MULTILINGUAL_SYSTEM_SPECIFICATION.md`).

---

## Part 28 Cross-Reference — Personalized AI Teacher Context
- Uses authorized `StudentLearningProfile` signals (repeated mistakes, prerequisites, level, preferred language/style) without leaking unnecessary private info; student can switch explanation style anytime.
