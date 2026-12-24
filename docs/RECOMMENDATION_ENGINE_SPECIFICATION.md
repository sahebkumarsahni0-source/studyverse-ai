# STUDYVERSE AI — Recommendation Engine Specification

**Version:** 0.1 (Part 28 — Pre-Architecture Blueprint) · **Last Updated:** 2026-12-22

---

- Provider-independent hybrid stack: **Rule-based first** (transparent, versioned, testable) + progress analytics + content similarity + safe collaborative signals + AI explanations.
- Advanced ML added only when measurably better than rule baselines.
- Supports 9 student feedback states: `Helpful`, `Not relevant`, `Too difficult`, `Too easy`, `Already completed`, `Wrong language`, `Not interested`, `Show fewer`, `Explain why`. Single dismissal ≠ permanent disinterest.
- Cached & event-driven (zero expensive AI calls on every dashboard load).
