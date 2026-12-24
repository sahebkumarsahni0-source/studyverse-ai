# STUDYVERSE AI

STUDYVERSE AI is an exam-preparation platform with a Django REST backend, React web client, and React Native Android client.

## Project status

- Backend Parts A–F are included in this source package. Their automated test results were supplied by the project implementation report; they have not been independently rerun in this environment.
- Web and Android clients have received an integration repair pass. See `docs/CLIENT_INTEGRATION_REPAIR_STATUS.md` for what is wired and what still requires local/production verification.
- Do not treat this archive as production-ready until the outstanding setup, build, live database, provider, security, and device checks in the repair status document pass.

## Repository layout

- `backend/` — Django + DRF APIs and app modules.
- `web/` — React + TypeScript + Vite web client.
- `android/` — React Native Android client and native Android Gradle project.
- `docs/` — specifications, operations guides, and verification notes.
- `env/` — safe environment templates; never commit real secrets.

## Quick start

See `docs/SETUP_GUIDE_WINDOWS.md`, `backend/README.md`, `web/README.md`, and `android/README.md`.

## Safety

Paid providers, SMS, payment capture, and production integrations must remain disabled until an authorized administrator configures and explicitly enables them. Never put API secrets in web or mobile source code.
