# STUDYVERSE AI — Windows & VS Code Setup & Testing Guide

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Note:** Commands below become runnable once **Phase 1–2** source ZIPs are delivered and approved.

---

## 1. Prerequisites
Install on Windows 10/11:
- **Visual Studio Code** (extensions: Python, Pylance, ESLint, Prettier, Docker)
- **Python 3.12+** (check *"Add Python to PATH"*)
- **Node.js LTS (20+)** & npm
- **Docker Desktop** (recommended for local PostgreSQL + `pgvector` and Redis)
- **Git** (optional for local version control)

## 2. Opening a Delivered Phase ZIP
1. Download `STUDYVERSE_AI_PHASE_XX_*.zip`.
2. Right-click → **Extract All…** to e.g. `C:\Projects\studyverse_ai`.
3. Open VS Code → **File → Open Folder…** → select `studyverse_ai`.
4. Open Terminal in VS Code (`Ctrl + `` ` — PowerShell).

## 3. Environment Variables
```powershell
Copy-Item .\env\.env.backend.example .\backend\.env
Copy-Item .\env\.env.web.example .\web\.env
```
*Never commit or share real API keys, passwords, or production secrets.*

## 4. Start Local Infrastructure (Docker)
```powershell
docker compose -f .\docker\docker-compose.yml up -d postgres redis minio
```

## 5. Backend Setup & Run (From Phase 2)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## 6. Frontend Setup & Run (From Phase 4)
```powershell
cd web
npm install
npm run dev
```

## 7. Running Tests
```powershell
# Backend
cd backend
pytest

# Web
cd web
npm test
```

## 8. Common PowerShell Errors & Safe Fixes
- **Script execution disabled (`Activate.ps1`):** Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- **Port 5432 / 6379 / 8000 already in use:** Stop conflicting local service or change port in `.env`.
- **Missing `.env` values:** Confirm `.env` exists and compare against `env\.env.*.example`.
- **Reporting a Bug:** Capture exact command, full traceback/console error, affected module, and steps to reproduce.
