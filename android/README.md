# STUDYVERSE AI — Android App

React Native (`0.75.4`) + TypeScript Android client connected directly to the live Render HTTPS backend (`https://studyverse-ai-1ynw.onrender.com/api/v1`).

## Features Wired
- Login & Registration (live Neon PostgreSQL + CSRF-safe session client)
- School / Competitive Student Setup (auto-hides Target Exam for School Students)
- Autonomous **AI Topper Coach** (personalized 5-part lessons + `AI-Generated Practice (Not Official PYQ)` quizzes)
- **Global Search** (`/api/v1/search/`)
- AI Teacher Chat & One-Question Guided Sessions
- Diagnostic Baseline, CBT Mock Tests, Adaptive Study Planner, Performance Analytics, Notes, and Refer & Earn Wallet

## Build APK on Windows (2 Ways)

### Option A: Android Studio (Recommended)
1. Run `npm install` inside the `android/` folder.
2. Open `android/android` in **Android Studio** and let Gradle Sync finish.
3. Click **Build → Build Bundle(s) / APK(s) → Build APK(s)**.
4. Find APK at `android/android/app/build/outputs/apk/debug/app-debug.apk`.

### Option B: Command Line (PowerShell)
```powershell
cd android
npm install
cd android
gradle wrapper
.\gradlew.bat assembleDebug
```
