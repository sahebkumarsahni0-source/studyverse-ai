# STUDYVERSE AI — Doubt Solving, Community & Peer Learning Specification

**Version:** 0.1 (Part 16 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written and no Community/Doubt system claimed operational.**

---

## 1. Objective & Honesty Rules
Educational doubt solving, structured forum discussions, exam/subject communities, peer learning groups, and moderated collaboration.
- **Zero fake users, discussions, answers, member counts, trending stats, or fake "teacher online" statuses.**
- **Clearly distinguish** AI-generated, Student, Teacher, Teacher-Reviewed, and Accepted answers (votes ≠ proof of correctness).

## 2. Doubt Solving Pipeline (AI + Teacher + 11 Statuses)
- **Inputs:** Text, math, science, image, diagram, handwritten (OCR with low-confidence edit/confirm; original image stored privately), PDF — tagged by exam, class, subject, chapter, topic, language, category.
- **AI Doubt Solving:** Uses Part 5 AI Teacher (Hindi/English/Hinglish), clearly labelled AI-generated.
- **Teacher Queue:** Assignment, availability (real/current only), SLA shown only if committed, answer submission, follow-ups, corrections.
- **11 Statuses:** `Draft` · `Submitted` · `AI Processing` · `Awaiting Teacher` · `Assigned` · `Answered` · `Follow-up Required` · `Resolved` · `Reopened` · `Closed` · `Rejected`. Complete chronological threaded history preserved.

## 3. Communities, Forum, Search & Reputation
- **Exam & Subject Communities:** Admin-extensible (BSEB, CBSE, ICSE, Bihar Police, BPSC, UPSC, SSC, Railway, Banking, Defence, Teaching + core subjects). Join/leave freely while browsing public communities.
- **Forum Posts & Interactions:** XSS-safe editor (text, math, images, diagrams, tables, links, tags) with preview; nested replies (depth-capped); duplicate-safe reactions; edit/delete own eligible comments; edit history for moderation.
- **Search & Filters:** Indexed pagination across text, title, keywords, subject, topic, exam, instructor display name, date; filters (`Latest`, `Most Discussed`, `Unanswered`, `Answered`, `Teacher-Reviewed`, `Saved`, `My Discussions`, `My Replies`). Private discussions excluded from public search.
- **Visibility Levels:** `Public`, `Examination Community`, `Subject Community`, `Private Question`, `Teacher-Only Request`.
- **Community Profile:** Display name, optional photo, public exam interests, public contributions, helpful stats, joined communities — **never** exposes phone/email/private data; anti-manipulation guards on reputation.

## 4. Study Groups & Optional Direct Messaging
- **Study Groups:** Public/private, owner invite/remove controls, rules, posts, shared goals, collaborative activities (daily challenge, group revision, quiz, weekly target, peer sessions). Never exposes individual performance reports to all members.
- **Direct Messaging (Optional, Controlled):** Message requests (accept/reject), block/report, restrict unknown senders, delete eligible chats, anti-spam/rate limits. **Child Safety:** Strictly prohibits unrestricted messaging between minors and unknown adults.

## 5. Guidelines, Moderation, AI Safety & Appeals
- **Guidelines (Shown on onboarding & publishing):** Prohibits harassment, bullying, threats, hate speech, scams, spam, impersonation, doxxing, private info, unauthorized copyrighted material, leaked exam papers, cheating requests, malicious links, unsafe downloads.
- **13 Report Categories:** Harassment, bullying, spam, abuse, hate speech, explicit/inappropriate, misinformation, incorrect academic answer, copyright, unsafe link, impersonation, scam, personal info exposure.
- **Hybrid Moderation:** AI-assisted screening (never makes irreversible high-impact decisions without safeguards/appeals) + human moderation queue (hide, remove, warn, restrict, suspend, escalate) + user block/unblock + appeal workflow + reporter identity protection + full audit logs.
- **Admin Dashboard:** Create/edit communities & categories, manage moderators, review reports/appeals, publish announcements, manage rules, analytics (RBAC + audit).

## 6. Security, Privacy, Performance & Cross-Module Integration
- **Security:** Backend anti-IDOR ownership checks on every ID, private attachment access, safe rendering, upload validation/malware scan, rate limits, spam/duplicate detection, child-safety controls, deletion workflows.
- **Scalability:** Indexed pagination, search optimization, caching, background moderation/attachment/notification jobs.
- **15-Module Integration:** Auth · Student Profiles · Exam Catalogue · Syllabus · AI Teacher · Question Bank · AI Answer Checker · Mock Test · Study Planner · Video Learning · Revision & Flashcards · Performance Analytics · Notifications · Admin Dashboard · Subscriptions.

## 7. Database Models (28)
`Community`, `CommunityCategory`, `CommunityMembership`, `CommunityPost`, `CommunityPostVersion`, `CommunityComment`, `CommunityReaction`, `CommunityBookmark`, `DoubtQuestion`, `DoubtAttachment`, `DoubtAssignment`, `DoubtResponse`, `DoubtFollowUp`, `DoubtStatusHistory`, `AcceptedAnswer`, `TeacherReview`, `StudyGroup`, `StudyGroupMembership`, `StudyGroupInvitation`, `StudyGroupActivity`, `DirectConversation`, `DirectMessage`, `UserBlock`, `CommunityReport`, `ModerationAction`, `ModerationAppeal`, `CommunityNotification`, `UserReputationRecord`.

## 8. Parts 1–16 Final Quality Review
- **Totals:** **245 planned DB entities** and **398+ planned test cases** across Parts 1–16.
- **Consolidated Design Check:** Zero contradictions across RBAC, privacy, child safety, AI vs teacher badges, anti-IDOR, and multi-exam isolation.
- **Schema Consolidation Items Before Migrations (14 total):** Previous 12 items + **(13)** unify `DoubtAttachment` with shared private file-storage metadata; **(14)** unify `CommunityNotification` with unified notification service.
- **Unresolved Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment/news-API/video-streaming/live-class providers, whether optional student-to-student DM ships in v1 (and age-gating rules under DPDP Act), web cookie vs. header token auth, deletion grace period, Android offline encryption/DRM, rank cohort min size, descriptive confidence calibration, spaced-repetition params, aggregation cadences, coding-Q sandbox policy, and rich-text/canvas libraries.
