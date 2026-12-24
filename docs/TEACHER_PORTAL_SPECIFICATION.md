# STUDYVERSE AI — Teacher Portal Specification

**Version:** 0.1 (Part 17) · **Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written or claimed operational.**

---

## 1. Objective & Access Isolation
Dedicated workspace for authorised teachers and subject experts to manage **only their assigned classes and students** (strict backend anti-IDOR checks).

## 2. Dashboard, Verification & Class Management
- **11 Home Sections:** Assigned Classes, Assigned Students, Today's Schedule, Upcoming Classes, Pending Assignments, Submitted Assignments, Unchecked Work, Student Doubts, Recent Student Progress, Announcements, Teacher Notifications.
- **Verification:** Photo, qualification, expertise, experience, languages, bio, assigned exams/classes, evidence-based admin verification status (no fake badges/qualifications).
- **Class & Student Management:** Class creation (where permitted), enrollment/removal, schedules, subject/chapter mapping, learning targets, class announcements.
- **Student Progress View:** Study plan, subject/chapter progress, mocks, assignments, practice, revision, difficulties — strictly scoped to student privacy settings (no unrestricted private AI chats).

## 3. Doubts, Learning Materials, Live Teaching & Analytics
- **Doubt Management (Part 16):** Separate queue from assignments; filter by subject/topic, answer, clarify, reassign to experts, resolve/reopen.
- **Learning Materials:** Notes, PDFs, practice Qs, revision/formula sheets, videos — mapped to syllabus with copyright & publication permissions.
- **Announcements & Live Classes (Part 15):** Class-scoped notices with publish/expiry dates; manage own live classes, revision/doubt sessions, recording consent, and attendance (cannot edit another teacher's classes).
- **Teacher Analytics:** Class performance, assignment completion, subject/topic difficulty, common mistakes, doubt frequency, participation (aggregated where individual ID is unnecessary; zero misleading rankings).
