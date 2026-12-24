# STUDYVERSE AI — Trust & Safety, AI Content Moderation & Abuse Prevention Specification

**Version:** 0.1 (Part 25 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Application Code Written)  
**Status:** Design draft only — moderation engine not yet implemented or claimed operational.  
**Preserved Requirements:** Parts 1–24 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 26** before architecture sign-off/implementation.
2. Combine AI moderation with **human review** — never auto-punish solely on uncertain AI predictions.
3. Stronger protections for minors (anti-grooming, restricted adult↔minor contact, specialist CSAM response & lawful reporting).
4. Context-aware moderation across Hindi, English, Hinglish; never block legitimate academic discussions or auto-remove honest incorrect answers.
5. Never use real illegal or exploitative material as ordinary development test data.

---

## 1. Scope & 18 Safety Categories
- **Surfaces:** Profiles/photos/names, AI Teacher inputs & outputs, uploaded images/PDFs/audio/video, community posts/comments/replies, doubts, DMs (where enabled), teacher announcements, courses, live-class chat, publicly shared notes, reported content.
- **Categories (18 configurable):** Sexual/explicit, CSAM/CSE, Harassment, Bullying, Threats, Violence, Hate/discrimination, Self-harm encouragement, Dangerous instructions, Illegal activity, Fraud/scams, Spam, Phishing, Malicious URLs, Impersonation, Personal-data exposure, Academic misinformation, Copyright violations.

## 2. Multimodal Moderation & Enforcement
- **Text:** Context-aware HI/EN/Hinglish, Unicode, transliteration, emojis, obfuscation, repeated chars.
- **Image:** Classifier + low-confidence human review + secure storage.
- **Video:** Thumbnail + frame sampling + frame OCR + audio transcript (where permitted) + metadata + human review (one thumbnail ≠ full video check).
- **Audio:** Transcribed speech with uncertainty handling (never claim full check on partial transcription).
- **8 Actions:** Allow, Allow w/ warning, Hold for review, Hide from public, Remove, Restrict visibility, Temp restrict posting, Escalate to safety team. Permanent suspension requires authorized evidence-based review.

## 3. Cases, Appeals, Copyright & Analytics
- **Cases (9 statuses):** `Submitted`, `Pending Review`, `Assigned`, `Under Investigation`, `Action Required`, `Resolved`, `Rejected`, `Escalated`, `Closed`.
- **Appeals & False Positives:** Independent human review where feasible; restore wrongly removed content/accounts; never auto-train prod models on unreviewed reports.
- **Copyright:** Complaints, provenance review, takedown, counter-notice, repeat-infringement handling (similar educational Qs ≠ automatic infringement).
- **Analytics:** Reports, categories, AI detection vs. human outcomes, false positives/negatives, review time, appeal success, repeat violations, workload (privacy-safe; unverified AI predictions ≠ confirmed violations).

## 4. Parts 1–25 Totals & Consolidation
- Reuses Part 16/18 `ModerationReport`/`ModerationAction`/`ModerationAppeal` and Part 22 `SecurityIncident`; adds **11 net-new moderation entities** (#347–#357 → **357 canonical-numbered planned DB entities** before final consolidation pass).
- **22 planned tests** added (**655+ total planned; 0 executed**).
- **Unresolved Decisions:** External image/video/URL-reputation moderation providers, specialist legal escalation protocol for CSAM/CSE in India, DM enablement scope for v1, async vs. sync pre-publish risk thresholds, and evidence retention durations.
