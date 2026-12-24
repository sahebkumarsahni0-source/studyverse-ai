# STUDYVERSE AI — Module Dependency Map

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22

---

## Dependency Layers (Acyclic — No Circular Imports)
- **L0 Foundation:** `core`, `security`, `localization`, `accounts`
- **L1 Platform Infrastructure:** `ai_core`, `notifications`, `billing`, `search`, `moderation`
- **L2 Domain Catalogue:** `exams`, `question_bank`, `current_affairs`, `video_learning`
- **L3 Learning Engines:** `ai_teacher`, `exam_intelligence`, `mock_tests`, `answer_checker`, `notes`, `community`
- **L4 Intelligence & Orchestration:** `analytics`, `study_planner`, `personalization`, `rewards`, `offline`
- **L5 Experience & Ops Surfaces:** `portals` (Parent/Teacher/Assignments), `support`, `admin_center`, `dashboard`

*Rule:* Higher layers call lower layers via `services.py` interfaces; reverse notifications flow asynchronously via domain events / Celery tasks so dependencies stay strictly acyclic.
