# STUDYVERSE AI — LLM + Built-in Knowledge + Cloud Knowledge Library Guide

## 1. Built-in Knowledge Pack (`apps/ai_core/builtin_knowledge.py`)
- **Version:** `1.0.0` (separate from the external Knowledge Library).
- **Size:** Compact curated set (`9` core bilingual Hindi/English entries + AI teaching instructions) covering Mathematics formulas, Physics/Biology concepts, Indian Polity articles, and English Grammar rules.
- **Purpose:** Makes the assistant immediately useful without bloating the LLM with millions of Q&As.

## 2. Cloud Knowledge Library (`apps/knowledge_base` — PostgreSQL + `pgvector`)
- Stores Admin-added Q&A, Important Questions, Verified PYQs, Official Answer Keys, Formulas, Approved PDFs, and Verified Notes.
- **Free Tier Hosting Options (No Mandatory Paid Service):**
  - **Neon Serverless Postgres (Free Tier):** Built-in `pgvector` extension, ~0.5 GB storage free tier (check current Neon pricing page before production).
  - **Supabase (Free Tier):** Managed PostgreSQL + `pgvector`, ~500 MB database + 1 GB file storage free tier (pauses after inactivity on free plan).
  - **Local / Self-Hosted Docker:** `docker/docker-compose.yml` included in this repo — 100% free with zero vendor lock-in.

## 3. Unified 4-Step AI Answer Priority (`apps/ai_core/unified_engine.py`)
1. **Permanent Knowledge Library (RAG)** — Admin-verified Q&A, PYQs & approved PDFs (highest trust).
2. **Live Google / Internet Search** — Only if enabled & configured in Admin API Manager (`internet_search` category); never bypasses login/CAPTCHA/copyright.
3. **Compact Built-in Knowledge Pack** — Fast embedded formulas, concepts & grammar rules (`BUILTIN_REFERENCE`).
4. **LLM Reasoning Fallback** — Routes through the Centralized API Manager (`Gemini` / `OpenAI` / `Claude` / `Custom`), clearly labeling unverified AI reasoning so guesses are never presented as verified facts.

## 4. Automatic Learning Notifications (`apps/notifications/services.py`)
- Supports 7 reminder types: `daily_study`, `todays_class`, `incomplete_class`, `chapter_completion`, `mock_test`, `revision`, and `inactivity_comeback`.
- Strictly honors `NotificationPreference` (`push_enabled`, `email_enabled`, `sms_enabled`, quiet hours) and logs every dispatch in `NotificationDeliveryLog`.
- Live FCM push delivery requires adding your Firebase Cloud Messaging credentials in Admin Center.
