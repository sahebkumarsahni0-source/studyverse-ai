# STUDYVERSE AI — AI Support Assistant Guide

**Version:** 0.1 (Part 24 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## 7-Step Flow
1. User describes issue → 2. Detect category → 3. Retrieve approved help docs (RAG) → 4. Suggest grounded steps → 5. User tries steps → 6. User confirms resolved? → 7. If unresolved, create/escalate human ticket with session summary.

## Hard Prohibitions
- Always identifies clearly as **AI** (never pretends to be human).
- **Never** requests passwords, UPI PIN, card CVV, or unnecessary OTPs.
- **Never** promises refunds, claims payment success without verified DB state, changes account ownership, or marks a ticket resolved solely because it replied.
- Cost controls: usage/rate limits, token caps, timeouts, retries, caching, and human escalation.
