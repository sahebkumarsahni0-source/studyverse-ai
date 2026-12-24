# STUDYVERSE AI — Design System

**Version:** 0.1 (Part 4 — Pre-Implementation Blueprint)  
**Last Updated:** 2026-12-22

Original visual identity crafted for **STUDYVERSE AI** (*"Your Personal AI Teacher for Every Exam."*) — clean, focused, calm, high-trust academic aesthetic supporting Light and Dark themes with full Devanagari (Hindi) and Latin (English/Hinglish) readability.

---

## 1. Colour Palette (Semantic Tokens)

| Token | Light Theme | Dark Theme | Purpose |
|---|---|---|---|
| `color.primary` | `#1E40AF` (Deep Indigo Blue) | `#60A5FA` | Primary actions, active nav, brand anchors |
| `color.primary.hover` | `#1D4ED8` | `#93C5FD` | Hover/pressed states |
| `color.secondary` | `#0F766E` (Scholarly Teal) | `#2DD4BF` | Learning progress, secondary CTAs, AI highlights |
| `color.accent` | `#D97706` (Warm Amber) | `#FBBF24` | Streaks, important badges, revision nudges |
| `color.bg` | `#F8FAFC` | `#0B1120` | Page/screen background |
| `color.surface` | `#FFFFFF` | `#111827` | Cards, panels, bottom nav, modals |
| `color.surface.alt` | `#F1F5F9` | `#1E293B` | Subtle nested surfaces, input backgrounds |
| `color.text.primary` | `#0F172A` | `#F8FAFC` | Headings & primary body text |
| `color.text.secondary` | `#475569` | `#CBD5E1` | Captions, metadata, helper labels |
| `color.text.muted` | `#64748B` | `#94A3B8` | Placeholders, disabled labels |
| `color.border` | `#E2E8F0` | `#334155` | Dividers, card outlines, input borders |
| `color.success` | `#15803D` | `#4ADE80` | Completed items, verified badges, correct answers |
| `color.warning` | `#B45309` | `#FBBF24` | Weak topics, pending review, warnings |
| `color.error` | `#B91C1C` | `#F87171` | Validation errors, failed calls, destructive actions |

All text/background pairings must meet **WCAG AA contrast (≥ 4.5:1 normal text, ≥ 3:1 large text/UI)**.

---

## 2. Typography

- **Heading Font:** `Plus Jakarta Sans` (fallback: `Inter`, system sans)
- **Body & Button Font:** `Inter` (fallback: system sans)
- **Hindi / Devanagari Font:** `Noto Sans Devanagari` (loaded cleanly for crisp matras and conjuncts in Hindi & Hinglish UI/PDFs)
- **Monospace (Formulas/Codes/IDs where needed):** `JetBrains Mono`
- **Scale & Line Height:** Slightly taller line-height (`1.6–1.7`) for Devanagari blocks so vowel marks never clip.
  - Display / Hero: `28–32px` (bold)
  - H1 Page Title: `22–24px` (semibold)
  - H2 Section Title: `18px` (semibold)
  - Body: `15–16px` (regular)
  - Button / Label: `14–15px` (medium/semibold)
  - Caption / Badge: `12–13px` (medium)

---

## 3. Layout, Spacing & Elevation

- **Spacing Scale (4px base):** `4, 8, 12, 16, 20, 24, 32, 40, 48px`
- **Grid & Breakpoints:**
  - Mobile: `< 640px` (1 column, bottom nav height `64px`)
  - Tablet: `640px – 1023px` (2 columns, collapsible rail/bottom nav)
  - Desktop/Laptop: `≥ 1024px` (fixed left sidebar `260px`, top bar `64px`, content max-width `1200px` centered with readable prose cap `72ch`)
- **Card Dimensions:** Padding `16px` (mobile) / `20–24px` (desktop), minimum touch target `44×44px`
- **Border Radius:** Buttons/Inputs `10px`, Cards `16px`, Modals/Sheets `20px`, Pills/Badges `9999px`
- **Shadows:** Subtle elevation only in Light theme; border-defined elevation in Dark theme (no muddy heavy drop shadows).

---

## 4. Reusable Component Library

1. **Buttons** (`Primary`, `Secondary`, `Ghost`, `Destructive`, `Icon`, loading spinner state)
2. **Inputs** (`TextInput`, `PhoneInput`, `PasswordInput` with show/hide, `OTPInput`, `TextArea`)
3. **Dropdowns & Selectors** (`Select`, `LanguageSwitcher`, `ThemeToggle`, `ExamProfileSwitcher`)
4. **SearchBar** (with suggestions dropdown, clear button, filter chips)
5. **Cards** (`StatCard`, `ExamCard`, `SubjectCard`, `ChapterCard`, `TopicCard`, `AITeacherCard`, `AnnouncementCard`)
6. **Progress** (`LinearProgress`, `CircularReadinessRing`, `StepProgressBar` for onboarding)
7. **Navigation** (`Tabs`, `BottomNav`, `DesktopSidebar`, `TopHeader`, `Breadcrumbs`)
8. **Overlays** (`Modal`, `ConfirmDialog`, `BottomSheet`, `Tooltip`)
9. **Feedback & States** (`Toast/Notification`, `SkeletonLoader`, `Spinner`, `EmptyState`, `ErrorState`, `OfflineBanner`)

---

## 5. Theme Persistence
- Supports **Light**, **Dark**, and **System Default** modes.
- Persisted locally (web `localStorage` / Android secure/async storage) and synced to backend user preferences for cross-device continuity.

## Part 18 Cross-Reference — Admin Desktop Shell
- Admin Control Center reuses core color, typography, spacing, focus-ring, and WCAG AA contrast tokens in a desktop/laptop-first layout with responsive mobile drawer fallback for essential ops.

## Part 19 Cross-Reference — Search UI Tokens
- Search bar, suggestion dropdown, category pills, verification/access badges, and result highlight tokens inherit WCAG AA contrast, Devanagari typography (`Noto Sans Devanagari`), and keyboard focus rings.

## Part 23 Cross-Reference — Offline & Sync Status Tokens
- Distinct accessible badges/colors for `Online`, `Offline`, `Syncing`, `Synced`, `Pending`, `Conflict`, and `Locally Calculated` states (never relying on color alone).

## Part 27 Cross-Reference — Indian Script Typography, RTL & WCAG Tokens
- Extends typography with `Noto Sans *` script families, Urdu RTL direction tokens, locale-aware date/number/`₹` formatting, scalable font/spacing prefs, and WCAG AA non-color cues.
