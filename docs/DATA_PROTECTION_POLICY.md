# STUDYVERSE AI — Data Protection Policy (India / DPDP Aligned)

**Version:** 0.1 (Part 22 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Protection Standards
- **PostgreSQL:** Restricted DB users, least privilege, TLS connections, non-public network isolation, encrypted backups, parameterized queries, sensitive-field encryption where appropriate, access auditing, migration review.
- **Files & Uploads:** Size limits, MIME + magic-byte signature verification (never trust extension alone), safe filenames, malware scan where available, private storage, signed expiring URLs, rate limits, retention policies.
- **Child & Student Protection:** Age-appropriate onboarding, verifiable parent/guardian consent where legally required, limited data collection, safe community defaults, no public exposure of minors' contact info, restricted minor↔adult messaging.
- **Retention & Legal Review:** Review Indian DPDP Act, child-data obligations, RBI/NPCI, and tax retention requirements with qualified legal counsel prior to production launch.
