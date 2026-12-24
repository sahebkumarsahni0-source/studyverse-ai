# STUDYVERSE AI — Android

React Native Android client connected to the Django REST backend.

## Implemented live flows
- Login and registration through backend account APIs; offline demo bypass is not provided.
- Part B diagnostic questions selected from published current-syllabus content and scored by the backend.
- Part E guided one-question AI Teacher sessions.
- Published mock-test templates, server-created attempts, backend scoring and recovery.
- Adaptive daily and weekly study plans with backend task completion.
- Live analytics dashboard, recommendations, weekly/monthly report generation.
- Notes, referral code and referral wallet read from backend.

## Build and connectivity
- Node.js 20+ and Android Studio / Android SDK are required.
- Install dependencies with `npm install` in this directory.
- Open `android/` in Android Studio and sync Gradle. A working local Gradle/Android SDK installation is required to build an APK.
- `src/api/client.ts` currently uses `http://10.0.2.2:8000/api/v1`, which is for Android Emulator access to the host computer. A physical Android phone must use the backend computer's reachable LAN IP or a deployed HTTPS API URL. Do not ship the emulator URL in a production APK.
- Use HTTPS in production and implement/verify the selected mobile authentication persistence strategy on real devices.

## Honest limitations
- This Android client does not yet have full feature parity with the Web Admin and student experiences. See `../docs/CLIENT_INTEGRATION_REPAIR_STATUS.md`.
- No sample questions or fake scores are supplied to fill empty database states.
- APK build and physical-device end-to-end tests have not been verified in the current environment.
