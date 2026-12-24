# STUDYVERSE AI — Support & Help Center Database Design

**Version:** 0.1 (Part 24 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Reused from Part 18:** `SupportTicket` (#274) and `SupportTicketMessage` (`TicketMessage` #275 with `is_internal`).

---

## 14 Net-New Planned Entities (Canonical #333–#346)
333. `ticket_attachments` (`TicketAttachment` — *shared private storage*) · 334. `ticket_assignments` (`TicketAssignment`) · 335. `support_teams` (`SupportTeam`) · 336. `support_agents` (`SupportAgent`) · 337. `ticket_status_histories` (`TicketStatusHistory`) · 338. `ticket_priority_histories` (`TicketPriorityHistory`) · 339. `help_categories` (`HelpCategory`) · 340. `help_articles` (`HelpArticle`) · 341. `help_article_versions` (`HelpArticleVersion`) · 342. `support_conversations` (`SupportConversation` — AI triage) · 343. `support_feedbacks` (`SupportFeedback`) · 344. `feature_requests` (`FeatureRequest`) · 345. `ticket_slas` (`TicketSLA`) · 346. `support_audit_logs` (`SupportAuditLog` — *links w/ `AdminAuditLog`*).
