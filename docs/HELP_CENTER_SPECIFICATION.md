# STUDYVERSE AI — Help Center & Customer Support Specification

**Version:** 0.1 (Part 24 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Application Code Written)  
**Status:** Design draft only — support/help center not yet implemented or claimed live.  
**Preserved Requirements:** Parts 1–23 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 25** before architecture sign-off/implementation.
2. Never claim a complaint is resolved until actually resolved (AI response ≠ resolution).
3. Support Hindi, English, and Hinglish across Android, web, laptop, and desktop.
4. Protect personal information, internal notes, and uploaded evidence.
5. Do not guarantee 24/7 human support or release dates without staffing/roadmap approval.

---

## 1. Help Center Home & 19 Categories
- **Home:** Search help articles, popular Qs, FAQs, categories, Contact Support, My Support Tickets, service announcements, system status (where available), contextual help per current app screen.
- **Categories (19 + admin-extensible):** Account & Login, Profile & Settings, AI Teacher, Question Bank, Mock Tests, Answer Checker, Study Planner, Revision, Current Affairs, Notes, Video Courses, Live Classes, Community, Parent Dashboard, Teacher Portal, Subscription, Payments & Refunds, Technical Support, Security & Privacy.
- **Articles:** Title, description, category, language (HI/EN), step-by-step instructions, screenshots, related articles, publication status, last updated, version history. Integrated with **Part 19 Global Search** (published & authorized content only).

## 2. AI Support Assistant, Tickets, Bugs & Feature Requests
- **AI Support Assistant:** RAG over approved help articles only; clearly labelled AI; never asks for passwords/UPI PIN/CVV/unnecessary OTPs; never promises refunds, changes ownership, or invents payment/ticket statuses; escalates unresolved/sensitive cases to human support.
- **Support Tickets:** 4 priorities (`Critical`, `High`, `Normal`, `Low`); 10 statuses (`Created`, `Open`, `Assigned`, `In Progress`, `Waiting for User`, `Waiting for Technical Team`, `Escalated`, `Resolved`, `Closed`, `Reopened`); 8 support teams; internal notes strictly hidden from users; optional diagnostic preview before bug submission.
- **Payment & Refund Support (Part 21):** Reads status via authorized backend only; never requests full banking credentials.
- **Feature Requests:** User suggestions, voting on public items, statuses (`Submitted`, `Under Review`, `Planned`, `In Development`, `Released`, `Rejected`); zero unapproved release-date promises.
- **Notifications (Part 20):** Creation, reply, status change, info request, escalation, resolution, reopen, feedback (redacted push payloads).
- **Satisfaction & Admin Control (Part 18):** Post-resolution rating/feedback, first response/resolution/reopen metrics, honest SLA targets (business hours/holidays), escalation rules, abuse checks, audit history.

## 3. Parts 1–24 Review & Totals
- **Schema Consolidation:** Reuses Part 18 `SupportTicket` & `SupportTicketMessage` (`TicketMessage` + `is_internal`), adds **14 net-new support entities** (#333–#346 → **346 canonical-numbered planned DB entities** before final consolidation pass).
- **Planned Tests:** **20 planned tests** added (**633+ total planned; 0 executed**).
- **Unresolved Decisions:** Final SLA response/resolution targets, staffing hours (business hours vs. extended), public vs. private feature-request moderation rules, AI support rate limits & RAG cache TTL, and attachment retention period.
