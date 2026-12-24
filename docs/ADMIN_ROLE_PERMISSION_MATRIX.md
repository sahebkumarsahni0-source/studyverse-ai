# STUDYVERSE AI — Admin Role & Permission Matrix

**Version:** 0.1 (Part 18 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Status:** Design draft — backend RBAC enforcement not yet implemented.

---

## Core RBAC Rules
1. Least-privilege access by default; no role receives implicit wildcard permissions except `Super Admin` (still audit-logged and MFA-protected, and still subject to lawful-access rules for private student data).
2. Permissions are enforced on **every protected backend API**; frontend button hiding is UX only, never security.
3. No admin can escalate their own role or modify their own permissions.
4. High-risk actions (`refund`, `restore`, `role_grant`, `security_change`, `bulk_delete`, `law_enforcement_export`) require step-up verification + reason + immutable audit log.

## Permission Matrix (Legend: `F`=Full, `V`=View, `C`=Create, `E`=Edit, `D`=Delete, `A`=Approve, `P`=Publish, `X`=Export, `$`=Financial, `S`=Sensitive/Restricted, `-`=None)

| Module / Capability | Super Admin | Support Admin | User Manager | Content Manager | Subject Expert | Exam Manager | AI Manager | Finance Admin | Community Mod | Teacher Manager | Tech Ops Admin | Security Auditor |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Dashboard Home (role-scoped) | V | V | V | V | V | V | V | V | V | V | V | V |
| Admin Roles & Permissions | F (audit) | - | - | - | - | - | - | - | - | - | - | V |
| User Accounts & Lifecycle | F, S* | V, E (support) | V, E, A, S* | - | - | - | - | V (billing) | V (mod) | V (teachers) | - | V |
| User/Teacher/Expert Verification | F, A, S | V | V, A (parent) | - | - | - | - | - | - | V, A, S | - | V |
| Exam Catalogue & Syllabus | F, A, P | - | - | V, E | V, E, A | F, A, P | - | - | - | - | - | V |
| Question Bank & PYQs | F, A, P | - | - | V, C, E, P | V, C, E, A | V, A, P | - | - | - | - | - | V |
| Content Review & Publishing | F, A, P | - | - | V, E, A, P | V, A | V, A | - | - | - | V (materials) | - | V |
| Current Affairs & News | F, A, P | - | - | F, A, P | V, A | V, E | - | - | - | - | - | V |
| Video Courses & Live Classes | F, A, P | - | - | V, E, P | V, A | V | - | V (paid) | V (reports) | F, A, P | V (stream) | V |
| Teacher / Parent / Assignments | F | V | V | - | - | - | - | - | V (reports) | V, E, A | - | V |
| AI Providers, Models & Prompts | F | - | - | - | - | - | F, A, P | V (cost) | - | - | V (health) | V |
| AI Usage & Cost Analytics | V, X | - | - | - | - | - | V, X | V, $, X | - | - | V | V |
| Subscriptions & Payments | F, $, X | V (status) | V (status) | - | - | - | - | F, $, A, X | - | - | V (webhooks) | V |
| Notifications & Templates | F, A, P | V, C (reply) | V | V, C (edu) | - | V, C (exam) | - | V (billing) | - | V (class) | V (delivery) | V |
| Community Moderation & Appeals | F, A | V | V | - | - | - | - | - | F, A | - | - | V |
| Support Tickets & Internal Notes | F | F, A | V, E | - | V (academic) | - | V (AI bugs) | V (billing) | V (safety) | V (teacher) | V (tech) | V |
| Platform Settings & Feature Flags | F, A | - | - | - | - | - | V (AI limits) | V (plan limits) | - | - | V, E (ops) | V |
| Integrations & Health | F | - | - | - | - | - | V (AI) | V (gateway) | - | - | F | V |
| Audit Logs | V, X (ro) | - | - | - | - | - | - | V (fin ro) | V (mod ro) | - | V (ops ro) | V, X (ro) |
| Security Alerts & Lockdown | F | - | - | - | - | - | - | - | - | - | V, E (lock) | V, A (review) |
| Backup, Restore & DR | F, A (step-up) | - | - | - | - | - | - | - | - | - | V, C, A* | V |
| Data Privacy Requests | F, A, S* | V | V, E | - | - | - | - | V (legal fin) | - | - | V (export) | V, A |
| Bulk Import / Export | F, A, X | - | V, X* | V, C, E (edu) | V, C (Q) | V, C, E | - | V, X ($, audit) | - | V, C (teacher) | V | V |

*Notes:* `S*` = Lawful, explicitly authorised support/safety/privacy workflow only (logged with reason; never exposes student AI chats or private notes routinely). `ro` = read-only; no role can edit or delete audit records. `A*` = restore requires dual/step-up confirmation and Tech Ops + Super Admin authorisation.
