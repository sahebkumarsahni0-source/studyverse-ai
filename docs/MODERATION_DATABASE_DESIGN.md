# STUDYVERSE AI — Moderation & Trust-and-Safety Database Design

**Version:** 0.1 (Part 25 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Reused:** Part 16/18 `ModerationReport` (`ContentReport`), `ModerationAction`, `ModerationAppeal`; Part 22 `SecurityIncident` (`SafetyIncident`).

---

## 11 Net-New Planned Entities (Canonical #347–#357)
347. `moderation_rules` (`ModerationRule`) · 348. `moderation_events` (`ModerationEvent`) · 349. `moderation_results` (`ModerationResult`) · 350. `moderation_cases` (`ModerationCase`) · 351. `moderator_assignments` (`ModeratorAssignment`) · 352. `user_warnings` (`UserWarning`) · 353. `account_restrictions` (`AccountRestriction`) · 354. `appeal_decisions` (`AppealDecision`) · 355. `content_evidences` (`ContentEvidence` — *encrypted, restricted ACL*) · 356. `moderation_audit_logs` (`ModerationAuditLog` — *append-only*) · 357. `copyright_complaints` (`CopyrightComplaint`).
