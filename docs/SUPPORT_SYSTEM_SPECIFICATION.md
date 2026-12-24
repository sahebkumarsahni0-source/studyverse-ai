# STUDYVERSE AI — Customer Support & Help Desk Specification

**Version:** 0.1 (Part 18 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## 1. Categories
Login & Account, OTP & Verification, Subscription, Payment, AI Teacher, Mock Test, Answer Checking, Video Learning, Live Classes, Study Planner, Technical Error, Privacy & Security, Other.

## 2. Ticket Lifecycle
`Open` → `Assigned` → `In Progress` → `Waiting for User` → `Escalated` → `Resolved` → `Closed`.

## 3. Features & Access Boundaries
- Ticket assignment, priority, user-visible replies, **staff-only internal notes** (strictly hidden from student API responses), safe attachments, response history, escalation, and resolution reason.
- Routing by role: billing → `Finance Admin`, AI bugs → `AI Manager`, safety/abuse → `Community Moderator`, teacher issues → `Teacher Manager`, outages → `Technical Operations Admin`.
- Do **not** promise an SLA in UI copy unless formally committed by the business.
