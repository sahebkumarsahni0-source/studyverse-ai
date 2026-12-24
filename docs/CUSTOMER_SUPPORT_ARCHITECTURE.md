# STUDYVERSE AI — Customer Support Architecture

**Version:** 0.1 (Part 24 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Architecture Overview
- **Self-Service Layer:** Help Center articles + Part 19 Global Search (HI/EN/Hinglish) + FAQ/status banner.
- **AI Triage Layer:** RAG-grounded AI Support Assistant (`SupportConversation`) with strict guardrails, cost/rate caps, caching, and seamless ticket escalation.
- **Human Ticketing Layer:** 8 specialized teams (General, Account, Technical, Payment, Subscription, Security, Academic, Teacher Support), rule/AI-assisted classification (human-correctable), SLA timer engine, internal notes isolated from user responses.
- **Integrations:** Part 18 Admin Control Center, Part 19 Global Search, Part 20 Notifications (redacted payloads), Part 21 Billing/Payment status reads (read-only authorized), Part 22 Security & Audit logging.
