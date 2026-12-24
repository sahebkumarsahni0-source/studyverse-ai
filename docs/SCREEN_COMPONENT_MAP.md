# STUDYVERSE AI — Screen-to-Component Map

**Version:** 0.1 (Part 4)  
**Last Updated:** 2026-12-22

Maps every Part 4 screen to reusable `DESIGN_SYSTEM.md` components and required state handlers (avoiding duplicate styling and custom one-offs).

| Screen | Core Reusable Components | Required States |
|---|---|---|
| Splash | Logo, `Spinner`, `ErrorState` (retry) | Init loading, error/retry |
| Welcome | Logo, `LanguageSwitcher`, `Button` (Primary/Secondary) | Default, network error |
| Login | `TextInput`, `PhoneInput`, `PasswordInput`, `Button`, `Toast`, `Modal` | Loading, invalid, unverified, suspended, offline |
| Registration | `TextInput`, `PhoneInput`, `PasswordInput`, Checkbox, `Button`, `Toast` | Loading, validation, duplicate/error, offline |
| Onboarding (1–11) | `StepProgressBar`, `Select`, `ExamCard`, `LanguageSwitcher`, `Button`, `ConfirmDialog` | Saving, resume, validation, offline |
| Home Dashboard | `TopHeader`, `ExamProfileSwitcher`, `StatCard`, `LinearProgress`, `AITeacherCard`, `AnnouncementCard`, `SkeletonLoader` | Loading, data, empty (new student), error, offline |
| Learn Hub | `ExamProfileSwitcher`, `SubjectCard`, `LinearProgress`, `Tabs`, `EmptyState` | Loading, data, empty, error, offline |
| Subject | `Breadcrumbs`, `LinearProgress`, `ChapterCard`, `Tabs`, `Button` | Loading, data, empty, error, offline |
| Chapter | `Breadcrumbs`, `TopicCard`, `Tabs`, `Badge` (PYQ/Important/AI), `Button` | Loading, data, empty, error, offline |
| Topic Learning | `Breadcrumbs`, Content blocks, Formula/Diagram viewer, `Button` (Ask AI / Complete) | Loading, data, error, offline |
| Global Search | `SearchBar`, Filter chips, `Tabs`, Result cards, `EmptyState` | Loading, results, empty, no-match, error |
| Notifications | `Tabs`, Notification items, `Button` (Mark all read), `EmptyState` | Loading, data, empty, error |
| Profile | Avatar, `StatCard`, `LinearProgress`, Menu list items, `ConfirmDialog` | Loading, data, error |
| Settings | `LanguageSwitcher`, `ThemeToggle`, Toggles, Navigation rows, `ConfirmDialog` | Saving, success, error |
| Bookmarks | `SearchBar`, `Tabs`, Bookmark cards, `ConfirmDialog`, `EmptyState` | Loading, data, empty, error |
| Study History | Filter chips, History list rows, `Tabs`, `EmptyState` | Loading, data, empty, error |

## Part 18 Cross-Reference — Admin UI Components
- Shared primitives (paginated data table, filter bar, confirmation dialog, status badge, detail drawer, loading/empty/error states) support the Admin Control Center (`ADMIN_CONTROL_CENTER_SPECIFICATION.md` Section 31).

## Part 19 Cross-Reference — Search Components
- Components: `GlobalSearchBar`, `SearchSuggestionsDropdown`, `CategoryFilterBar`, `SearchResultCard` (verified/AI-generated/access badge), `VoiceSearchModal`, `ImageSearchCropConfirm`, `SavedSearchManager`, `SearchEmptyState`.

## Part 23 Cross-Reference — Offline Components
- Components: `ConnectivityBanner`, `DownloadManagerList`, `DownloadProgressCard`, `SyncQueueDrawer`, `ConflictDiffResolver`, `StorageBreakdownChart`, `LocalOnlySearchBadge`.
