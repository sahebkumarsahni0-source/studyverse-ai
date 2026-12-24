# STUDYVERSE AI — Student Navigation Map

**Version:** 0.1 (Part 4)  
**Last Updated:** 2026-12-22

---

## 1. Entry & Auth Flow
```
Splash (/splash)
 ├─ [Unauthenticated] ──────────► Welcome (/welcome)
 │                                  ├─► Register (/auth/register) ─► OTP/Email Verify ─► Onboarding
 │                                  └─► Login (/auth/login) ──┬─► Forgot Password (/auth/forgot-password) ─► Reset (/auth/reset-password)
 │                                                            └─► [Google OAuth]
 ├─ [Auth + Incomplete Profile] ► Onboarding (/onboarding/step/:1..11) ─► Home (/home)
 └─ [Auth + Complete Profile] ──► Home (/home)
```

---

## 2. Primary Navigation Structure
- **Mobile (Bottom Navigation — 5 Tabs):**
  1. `Home` → `/home`
  2. `Learn` → `/learn`
  3. `AI Teacher` → `/ai-teacher` *(detailed in upcoming spec part)*
  4. `Practice` → `/practice` *(detailed in upcoming spec part)*
  5. `Profile` → `/profile`
- **Tablet / Desktop:** Persistent left sidebar mirroring the 5 primary tabs + quick access to **Search**, **Bookmarks**, **Study History**, **Notifications**, and **Settings**, plus top header with Exam Profile Switcher, Theme Toggle, Language Switcher, Notifications, and Profile menu.

---

## 3. Authenticated Screen Routes

| Section | Route Pattern | Parent / Back Target |
|---|---|---|
| Home | `/home` | Exit prompt (Android root) |
| Global Search | `/search` | Previous screen |
| Notifications | `/notifications` | Previous screen |
| Learn Hub | `/learn` | `/home` |
| Subject | `/learn/subjects/:subjectId` | `/learn` |
| Chapter | `/learn/chapters/:chapterId` | Subject |
| Topic Learning | `/learn/topics/:topicId` | Chapter |
| Profile | `/profile` | `/home` |
| Edit Profile | `/profile/edit` | `/profile` |
| My Examinations | `/profile/examinations` | `/profile` |
| Bookmarks | `/bookmarks` | `/profile` |
| Study History | `/history` | `/profile` |
| Settings | `/settings` | `/profile` |
| Security & Sessions | `/settings/security`, `/settings/sessions` | `/settings` |
| Account Deletion | `/settings/delete-account` | `/settings` |

---

## 4. Navigation Safety Rules
- Proper browser history (`push`/`replace` so login/splash never re-enter on Back) and Android hardware back handling.
- Double-tap guards prevent duplicate pushes or duplicate API submissions.
- Unsaved-changes guard on Onboarding/Edit Profile forms.
- Destructive actions (Logout, Remove Bookmark, Delete Account) always trigger `ConfirmDialog`.

## Part 18 Cross-Reference — Separate Admin Navigation
- Admin routes (`/admin/*`) are strictly isolated from the student 5-tab/sidebar navigation map and require a separate authenticated `AdminSession` with MFA.

## Part 19 Cross-Reference — Search Deep Links
- Global search results route directly into canonical module screens (Exam, Topic, Question, Mock Test, Note, Current Affairs, Video, Live Class, Doubt/Community) respecting auth and subscription gates.

## Part 23 Cross-Reference — Offline Screens
- Adds routes for Offline Dashboard, Download Manager, Downloaded Content, Sync Status, Conflict Resolution, and Storage Management (accessible from Profile/Settings & banner).
