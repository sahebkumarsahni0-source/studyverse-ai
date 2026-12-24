# STUDYVERSE AI — Web

React + TypeScript + Vite student and admin web client.

## Setup

- Node.js 20+
- `npm install` (or `npm ci` once a lockfile is generated and committed)
- `npm run dev`
- `npm run build` for the production build

The Vite dev server proxies `/api` and `/health` to `http://localhost:8000`; start Django on that address or update `vite.config.ts` for your backend host. For deployment, set `VITE_API_BASE_URL` and configure HTTPS, CORS, CSRF, and session/token authentication securely.

The student workspace now calls the Part B–F backend APIs for adaptive planning, revision, important questions, performance, recommendations, and reports. The AI Teacher and CBT screens use backend teaching sessions and published test attempts. Empty database states are shown honestly; seed and publish official exam content before expecting questions to appear.

See `../docs/CLIENT_INTEGRATION_REPAIR_STATUS.md` for current integration limitations and release checks.
