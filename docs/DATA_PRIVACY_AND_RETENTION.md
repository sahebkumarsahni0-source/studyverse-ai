# STUDYVERSE AI — Data Privacy, Retention & Deletion Specification

**Version:** 0.1 (Part 18 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## 1. Privacy Request Workflows (`DataRequest`)
- User data access requests.
- Data export requests (encrypted/expiring download link, authenticated requester only).
- Data correction requests.
- Account deletion requests (cooling-off period + legal-retention check + anonymization).
- Consent records & withdrawal tracking (including DPDP-aligned parental consent for minors where applicable).

## 2. Retention & Legal Exceptions
- Configurable retention schedules by data class (accounts, payments/tax invoices, audit logs, AI chats, uploaded handwritten sheets, verification docs, community content, backups).
- Financial/audit/legal records exempt from immediate hard deletion when legally required; personal identifiers decoupled via anonymization where allowed.
- Every export, deletion, and anonymization action produces an immutable audit entry.

## 3. Admin Access Boundaries
- Restricted role-based need-to-know access to PII.
- Private student AI conversations, personal notes, DMs, and uploaded documents are **never** browsable in general admin dashboards; lawful safety/support exceptions require explicit authorization, ticket/case reference, reason, and audit logging.
