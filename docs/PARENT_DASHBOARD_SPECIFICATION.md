# STUDYVERSE AI — Parent Dashboard Specification

**Version:** 0.1 (Part 17) · **Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written or claimed operational.**

---

## 1. Objective & Consent-Based Linking
Read-only academic monitoring experience strictly for **student-approved** parent connections.
- **Linking Lifecycle:** Invitation → expiry → student approval / rejection → active → revocable anytime (audited in `SecurityAuditLog`). Never grants access merely by entering a student's name or phone number.
- **Multi-Account Support:** Multiple authorised parents where permitted; multiple isolated students under one parent account (strict switching — zero record mixing).

## 2. Configurable Permissions & Privacy Boundaries
- **Grantable Permissions (`ParentPermission`):** Learning progress, study time summaries, completed assignments, mock test summaries, teacher feedback, attendance (where available), academic notifications, study plan completion.
- **Strictly Excluded by Default:** Private AI Teacher conversations, private student notes, personal messages, private community discussions, uploaded personal documents, passwords, OTPs, payment credentials.

## 3. Dashboard Sections, Study Plan & Reports
- **12 Sections:** Connected Students, Overall Progress, Study Time Summary, Study Plan Progress, Assignment Status, Mock Test Performance, Upcoming Exams, Upcoming Assignments, Revision Progress, Teacher Feedback, Important Notifications, Learning Recommendations (real data only; shows unavailable when missing).
- **Study Plan Monitoring:** View daily/weekly targets, completed/pending/missed/revision tasks. Parents **cannot** silently modify a student's study plan (optional suggestions require student acceptance).
- **Reports & Export:** Subject/chapter progress, mock trends, accuracy, revision consistency, assignment results, improvement areas. Downloadable **PDF platform reports** (private, excludes chats/docs, clearly marked *not an official examination certificate*). Zero guarantee of rank/pass/selection.

## 4. Notifications & Parent-Teacher Communication
- **Notifications:** Deadlines, teacher feedback, milestones, upcoming exams, plan summaries, missed targets, reports — respects quiet hours & privacy (no spam for minor events).
- **Communication:** Assigned/authorised teachers only; teacher contact requests, questions, responses, announcements, meeting requests/schedules, history. No private contact leaks; includes report & block controls.
