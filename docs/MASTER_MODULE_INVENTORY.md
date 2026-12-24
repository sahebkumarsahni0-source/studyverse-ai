# STUDYVERSE AI — Master Module Inventory (26 Unified Modules)

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22

---

| # | Module | Django App (Planned) | Spec Parts | Primary Prefix |
|---|---|---|---|---|
| 1 | Auth & Account Management | `accounts` | 3, 22 | `/api/v1/auth/` |
| 2 | Student & Exam Profiles | `exams` | 2, 3 | `/api/v1/exams/` |
| 3 | Student Dashboard & Shell | `dashboard` | 4, 28 | `/api/v1/dashboard/` |
| 4 | AI Teacher | `ai_teacher` | 5, 27, 28 | `/api/v1/ai-teacher/` |
| 5 | Important Question Intelligence | `exam_intelligence` | 7 | `/api/v1/intelligence/` |
| 6 | Mock Test & CBT Simulator | `mock_tests` | 8 | `/api/v1/mock-tests/` |
| 7 | AI Answer Checker | `answer_checker` | 9 | `/api/v1/answer-checker/` |
| 8 | Smart Study Planner & Revision | `study_planner` | 10, 28 | `/api/v1/planner/` |
| 9 | Student Performance Analytics | `analytics` | 11 | `/api/v1/analytics/` |
| 10 | Question Bank & PYQ Management | `question_bank` | 6, 12, 27 | `/api/v1/questions/` |
| 11 | Current Affairs & GK | `current_affairs` | 13 | `/api/v1/current-affairs/` |
| 12 | Digital Notes & Study Library | `notes` | 14 | `/api/v1/notes/` |
| 13 | Video Learning & Live Classes | `video_learning` | 15 | `/api/v1/videos/` |
| 14 | Doubt Solving & Community | `community` | 16, 25 | `/api/v1/community/` |
| 15 | Parent Dashboard & Teacher Portal | `portals` | 17 | `/api/v1/parent/`, `/teacher/`, `/assignments/` |
| 16 | Admin Control Center | `admin_center` | 18 | `/api/v1/admin/` |
| 17 | Global Search & Discovery | `search` | 19 | `/api/v1/search/` |
| 18 | Notifications & Communication | `notifications` | 20 | `/api/v1/notifications/` |
| 19 | Subscriptions & Payments | `billing` | 21 | `/api/v1/billing/` |
| 20 | Cybersecurity & Privacy | `security` | 22 | `/api/v1/security/` |
| 21 | Offline Learning & Sync | `offline` | 23 | `/api/v1/offline/` |
| 22 | Help Center & Customer Support | `support` | 24 | `/api/v1/support/` |
| 23 | Rewards, Gamification & Affiliates | `rewards` | 26 | `/api/v1/rewards/`, `/affiliates/` |
| 24 | Multilingual & Accessibility | `localization` | 27 | `/api/v1/i18n/` |
| 25 | AI Personalization & Adaptive | `personalization` | 28 | `/api/v1/personalization/` |
| 26 | Trust & Safety & Moderation | `moderation` | 25 | `/api/v1/moderation/` |

Shared internal core packages: `core` (common models, IDs, pagination, error envelopes, file storage adapter) and `ai_core` (provider adapter, prompt registry, cost/quota tracker).
