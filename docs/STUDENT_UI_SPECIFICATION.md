# STUDYVERSE AI — Student Application UI/UX Specification

**Version:** 0.1 (Part 4)  
**Last Updated:** 2026-12-22  
**Platforms:** Android phones (React Native), Tablets, Laptops & Desktops (Responsive React + TypeScript Web)

---

## Global Requirements (Apply to Every Screen)
- **6 Mandatory UI States:** Initial loading (skeleton/spinner) · Successful data · Empty state · Error state · Offline/network failure · Retry action. Never leave screens blank on API failure.
- **Destructive Actions:** Always require explicit confirmation modal (`ConfirmDialog`).
- **Real Backend Binding:** Zero fake statistics or dead/decorative buttons in production.
- **Accessibility:** Keyboard navigation, screen-reader labels (`aria-label` / `accessibilityLabel`), WCAG AA contrast, visible focus rings, minimum `44×44px` tap targets, crisp Hindi Devanagari readability, responsive font scaling.

---

## Screen-by-Screen Specification

### 1. Splash Screen
- Shows STUDYVERSE AI logo, product name, tagline (*"Your Personal AI Teacher for Every Exam."*), and loading indicator.
- Initialises auth session & saved theme/language, then routes to: **Login** (unauthenticated), **Onboarding** (incomplete profile), or **Student Home Dashboard** (completed).
- Timeout/error safeguard: never hangs indefinitely; shows retry on init failure.

### 2. Welcome Screen
- Original STUDYVERSE AI branding, value proposition, concise overview of AI learning features, **Sign Up**, **Login**, and **Language selector** (`Hindi` / `English` / `Hinglish`).

### 3. Login Screen
- Email or phone input, password field (where applicable) with show/hide toggle, **Login** button, **Google login**, **Forgot password**, and **Register** link.
- Handles invalid inputs, incorrect credentials (non-enumerating), network errors, loading state, suspended account notice, and verification-required redirects.

### 4. Registration Screen
- Full name, phone number, email address, password + confirm password (where applicable), terms acceptance checkbox, privacy policy link, and **Register** button.
- Live field validation and actionable backend error messages.

### 5. Student Onboarding Screens (11 Resumable Steps)
1. Welcome & introduction
2. Education level (Class 9–12, Graduate, PG, Other)
3. Board or examination category
4. Select examination(s)
5. Select subjects (when applicable; skipped cleanly for govt-exam-only tracks)
6. Preferred language (`Hindi` / `English` / `Hinglish`)
7. Preparation level (`Beginner` / `Intermediate` / `Advanced`)
8. Daily study goal
9. Target examination date (optional)
10. Review selected information
11. Finish onboarding → Student Home Dashboard
- Progress indicator at top; Back/Edit buttons; **progress auto-saved to backend** so students can resume later without data loss.

### 6. Student Home Dashboard (11 Live Backend Sections)
- **A. Header:** STUDYVERSE AI logo, personalised greeting using student's name, notification icon (unread badge), profile icon.
- **B. Active Examination:** Selected exam, target date (if set), **Change examination** switcher (isolated multi-profiles).
- **C. Daily Study Summary:** Today's study target, completed time, remaining target, progress bar.
- **D. Continue Learning:** Last studied subject & chapter with **Continue** button.
- **E. AI Teacher Card:** Ask AI Teacher, **Upload image**, **Ask using text**, **Open AI Teacher**.
- **F. Daily Practice:** Daily question, **Start practice**, completion status.
- **G. Mock Test:** Recommended mock test & **Start test**.
- **H. Weak Topics:** Subjects/topics needing improvement & recommended practice CTA.
- **I. Revision:** Topics due for revision & **Start revision**.
- **J. Performance:** Accuracy, questions attempted, study streak, syllabus progress.
- **K. Announcements:** Official exam updates & platform announcements.

### 7. Learn Section
- Displays active profile's examinations, subjects, chapters, topics, study material, notes, video lessons, and learning progress.
- Strict hierarchy: **Examination → Subject → Chapter → Topic & resources**.
- Never shows subjects belonging to another exam profile.

### 8. Subject Screen
- Subject name, description, total/completed/remaining chapters, progress %, topic list, important topics, PYQs link, and **Practice** button.

### 9. Chapter Screen
- Chapter title, description, learning objectives, topics, notes, important questions, PYQs, practice tests, revision status, and student progress.

### 10. Topic Learning Screen
- Topic heading, structured explanation, learning content, examples, images/diagrams (where applicable), important formulas, key points, related questions, **Ask AI Teacher** button, **Mark as completed** button, and resume state.

### 11. Global Search Screen
- Searches permitted examinations, subjects, chapters, topics, questions, notes, and study resources.
- Includes suggestions, recent searches, filters, empty state, and clear no-results message; respects exam profile and content permissions.

### 12. Notification Screen
- Categories: study reminders, revision reminders, mock test results, announcements, subscription updates, account security alerts.
- Actions: mark as read, mark all as read, deep-link to related content, manage notification preferences.

### 13. Profile Screen
- Profile photo, student name, selected examinations, education level, study goals, learning stats, profile completion %.
- Links: Edit profile, My examinations, My bookmarks, My notes, My study history, Subscription, Settings, Help & support, Logout (with confirmation).

### 14. Settings Screen
- Language, Theme (Light/Dark/System), Notification preferences, Account, Privacy, Security, Password management, Active sessions, Help & support, Terms & conditions, Privacy policy, Account deletion request.

### 15. Bookmarks Screen
- User-owned saved Questions, Topics, Notes, and Study Material with category tabs, search, empty state, and remove confirmation.

### 16. Study History Screen
- Recently studied topics, completed chapters, practice history, mock test history, study sessions, and revision history with date/type/exam filters.

## Part 18 Cross-Reference — Admin Control Center Boundary
- Student UI links only to student-facing Support Tickets and Privacy/Data Requests; zero admin routes, controls, or internal staff notes are ever exposed.

## Part 19 Cross-Reference — Global Search UI
- Adds non-obstructive global search bar (icon, clear, optional voice/image entry), debounced autocomplete, category tabs (`All`, `Exams`, `Questions`, `Tests`, `Videos`, `Notes`, `Current Affairs`, `Community`), dynamic filters, recent/saved searches, alerts, and honest empty/error/retry states.

## Part 23 Cross-Reference — Offline Mode UX
- Displays real connectivity indicator (never fakes online status), offline badge, pending sync count, last successful sync, storage breakdown, failed downloads/sync items, and manual retry in Hindi/English.

## Part 26 Cross-Reference — Rewards & Gamification UI
- Screens for Rewards Dashboard, Points History, Badges, Streak Calendar, Challenges, Missions, Referrals, Wallet, Redemption, Leaderboards (w/ hide-identity toggle), and HI/EN/Hinglish share cards (zero PII).

## Part 27 Cross-Reference — Language & Accessibility Settings UI
- Adds onboarding/settings language selector (preview + availability indicator), reading preferences (font size, spacing, contrast, reduced motion), and text alternatives for images/charts/audio.

## Part 28 Cross-Reference — Personalized Home Dashboard & Explanations
- Customizable dashboard sections (`Today's Tasks`, `Continue Learning`, `Weak Topic Revision`, `Recommended Qs`, `Upcoming Mocks`, `Current Affairs`, `Plan Progress`, `Achievements`, `Insights`, `Goals`) with visible recommendation reasons & feedback controls.
