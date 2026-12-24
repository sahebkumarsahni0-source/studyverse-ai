# STUDYVERSE AI — Video Learning, Recorded Courses & Live Classes Specification

**Version:** 0.1 (Part 15, Sections 1–31 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete through Section 31 — **no code written, no videos hosted, and no live streaming provider connected.**

---

## 1. Objective & Honesty Rules
Provides recorded lectures, structured courses, live online classes, revision videos, and video-linked quizzes across Class 9–12 (BSEB, CBSE, ICSE) and Indian competitive exams.
- **Zero fake videos, fake teachers, fake live statuses, fake ratings, or unsupported quality options.**
- Clearly distinguishes **free**, **paid**, **recorded**, and **live** content.
- Copyright, licensing, and instructor permissions enforced strictly.

## 2. Hierarchy, Dashboard & Courses
- **Hierarchy:** `Examination → Subject → Chapter → Topic → Course → Section → Lecture` (admin-extensible without frontend code changes).
- **Dashboard:** Continue Watching, Recommended, Recently Added, Popular Courses, Live Classes, Upcoming Classes, Subject/Chapter Videos, Exam Prep Courses, Revision Videos, Saved Videos, My Enrolled Courses (honest empty states when no content exists).
- **Course Structure:** Title, desc, exam/subject/chapter/topics, instructor, thumbnail, intro video, sections, lectures, total duration, difficulty, language, access type, publication status, requirements, outcomes. Never marks incomplete courses complete.
- **Instructors:** Admin-verified profiles (photo, qualification, expertise, experience, bio, languages, courses, live classes, verified feedback) — never fabricated.

## 3. Video Player, Adaptive Streaming & Progress
- **Player Controls:** Play/pause, seek, timeline, volume, full-screen, PiP (where supported), speed (`0.5x–2x`), available quality options only, subtitles, language, keyboard shortcuts, resume, prev/next lecture.
- **Streaming:** Configurable provider supporting **HLS / MPEG-DASH** adaptive bitrate, mobile optimization, buffering recovery, expiring signed playback URLs, and CDN (never relying on local app-server file serving at scale).
- **Progress & Notes:** Last position, watched duration, completion %, transparent completion rule (opening ≠ complete), multi-device sync, private timestamp bookmarks/notes, personal video collections.
- **Subtitles, Transcripts & Chapters:** Hindi/English/other subtitles, searchable timestamped transcripts (AI-generated labelled until reviewed; low confidence disclosed), multilingual audio/dubbing (original vs human vs AI labelled; never alters instructor voice without consent), instructor-verified chapter markers (never invented timestamps).

## 4. Live Classes, Moderation, Attendance & Recording
- **Lifecycle:** `Upcoming`, `Registration Open`, `Registration Closed`, `Live`, `Completed`, `Cancelled`, `Rescheduled` — shown in student local timezone; schedule conflict checks; notifications on major changes.
- **Classroom Interface:** Video/audio (permissions requested only when needed with explanation), screen share, whiteboard, presentation share, moderated chat, Q&A, polls, participant list, raise hand, leave, connection status.
- **Moderation:** Instructor mute/remove/restrict chat, reporting, spam/harassment prevention, audit logs.
- **Attendance:** Tracks join, leave, rejoin, total connected duration (registration ≠ present; handles disconnects fairly; audited corrections).
- **Recording:** Consent-based, clear participant notice, privacy/retention/deletion controls; explicitly states if no replay is available.

## 5. Enrollment, Quizzes, AI Assistant & Offline
- **Access Control (Backend-Verified):** Free, subscription, paid course, admin-granted, time-limited, promotional. Protects paid URLs, materials, live links, and restricted recordings.
- **Video Quizzes & Activities:** Post-lecture / timestamp quizzes, assignments, revision tasks integrated with Question Bank & Mock Tests (instructor vs verified vs AI labelled).
- **AI Video Assistant:** Uses authorised transcripts/notes/metadata (never claims it "watched" the video without them; states when transcript is unavailable; prompt-injection hardened).
- **Offline Downloads:** Strictly where licensing & provider allow; expiring access, storage controls, never bypasses DRM.

## 6. Upload Pipeline, Review, Copyright & Cost Control
- **Pipeline (Background Jobs):** Upload init → validate → temp secure store → resume support → malware scan → transcode → thumbnails → subtitles → metadata → approval.
- **Publishing Workflow:** `Draft` → `Upload Complete` → `Processing` → `Content Review` → `Approved` → `Published` (+ `Processing Failed`, `Needs Revision`, `Rejected`, `Archived`, `Removed`). Tracks rights holder, licence type, permission evidence, expiry, and takedown process.
- **Cost & Scalability:** Configurable provider tracking storage, transcoding, bandwidth, CDN, live charges, concurrent viewers, lifecycle policies, and playback error monitoring.

## 7. Database Models (28)
`InstructorProfile`, `InstructorVerification`, `VideoCourse`, `CourseSection`, `VideoLecture`, `VideoAsset`, `VideoProcessingJob`, `VideoSubtitle`, `VideoTranscript`, `VideoChapter`, `CourseEnrollment`, `VideoProgress`, `VideoBookmark`, `VideoNote`, `VideoCollection`, `VideoCollectionItem`, `LiveClass`, `LiveClassRegistration`, `LiveClassAttendance`, `LiveClassRecording`, `LiveClassInteraction`, `LiveClassPoll`, `VideoQuiz`, `VideoAssignment`, `VideoReview`, `VideoReport`, `VideoLicense`, `VideoPublicationHistory`.


---

## 8. Cross-Module Integration (15 Modules — Section 32)
Canonical UUID references across: Authentication · Student Profiles · Exam Catalogue · Syllabus · AI Teacher · Question Bank · Exam Intelligence · Mock Test · AI Answer Checker · Study Planner · Revision & Flashcards · Performance Analytics · Notifications · Admin Dashboard · Subscription & Payment System.

## 9. Parts 1–15 Final Quality Review
- **Totals:** **217 planned DB entities** and **356+ planned test cases** across Parts 1–15.
- **Aligned:** Zero contradictions on RBAC, backend-verified paid access, consent-based recording, copyright/takedown, honest availability/ratings/quality labels, transcript-grounded AI, and multi-exam isolation.
- **Schema Consolidation Items Before Migrations (12 total):**
  1–10. *(Carried over from Parts 6–14: QuestionCollection, StudentTopicPerformance, QuestionLicense, QuestionMappings, AIProvider, shared file storage, unified notifications, CurrentAffairsQuestion refs, NoteRevisionSchedule, shared OCR pipeline.)*
  11. Unify `InstructorProfile` (Part 15) with `TeacherProfile` (Part 3) so one verified instructor/teacher identity serves courses, reviews, and live classes.
  12. Unify `VideoLicense` (Part 15) with shared content-licensing metadata (`QuestionLicense` / `QuestionSourcePermission`).
- **Unresolved Technical Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment/news-API providers, **video streaming/transcoding/CDN provider** (e.g., Cloudflare Stream / Mux / Bunny Stream / AWS MediaConvert+S3+CloudFront), **live classroom provider** (e.g., LiveKit / Agora / 100ms / Zoom SDK), web cookie vs. header token auth, deletion grace period, minor/DPDP consent flow, Android offline encryption & DRM scope, rank cohort min size, descriptive confidence calibration, spaced-repetition params, aggregation cadences, coding-Q evaluation policy, and rich-text/canvas libraries.
