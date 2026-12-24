# STUDYVERSE AI — आपके Remaining Steps (Final Launch Checklist)

हमारे तरफ़ से **100% code, database models, migrations, 31 REST API apps, 20 backend provider adapters, Web UI, Android shell, और 66/66 automated tests** एक ही ZIP **`STUDYVERSE_AI_FINAL_COMPLETE.zip`** में तैयार हैं।

अब Windows 10 पर Live Launch के लिए सिर्फ़ आपके ये steps बाकी हैं:

## 1. Extract & Environment Setup (PowerShell)
```powershell
Expand-Archive .\STUDYVERSE_AI_FINAL_COMPLETE.zip -DestinationPath C:\studyverse_ai
cd C:\studyverse_ai
.\scripts\setup_windows.ps1
```
- `env\.env.backend.example`, `env\.env.docker.example`, `env\.env.web.example` को copy करके असली `.env` बनाएँ और एक मजबूत `INTEGRATION_MASTER_KEY` (Fernet key) सेट करें।

## 2. Database (PostgreSQL + pgvector) & Seed Commands
```powershell
docker compose -f docker\docker-compose.yml up -d
cd backend
python manage.py migrate
python manage.py seed_integration_categories
python manage.py seed_registered_providers
python manage.py seed_official_sources
```
- PostgreSQL में `apps/knowledge_base/pgvector_sql.py` का SQL DDL चलाएँ ताकि `vector(N)` + `HNSW` + `tsvector` GIN index चालू हों।

## 3. Admin Panel में असली API Keys जोड़ें
इन 16 categories में सिर्फ़ जो services आप चालू करना चाहते हैं उनकी real keys जोड़ें:
- `ai_llm` (Gemini / OpenAI)
- `ai_embedding` (Gemini / OpenAI Embeddings)
- `internet_search` (Google Programmable Search / Bing)
- `ocr_document` (Google Cloud Vision / Azure Document Intelligence / local Tesseract)
- `speech_to_text`, `text_to_speech`, `translation`
- `sms_otp` (India DLT), `email` (SMTP)
- `google_oauth`, `firebase_push`
- `payment_gateway` (Razorpay — non-idempotent: no auto-fallback)
- `cloud_storage` (S3-compatible private bucket)
- `video_streaming` (FFmpeg), `analytics_monitoring`

## 4. Web & Android Production Build
```powershell
# Web
cd C:\studyverse_ai\web
npm install
npm run build

# Android
cd C:\studyverse_ai\android
npm install
npx react-native run-android
```

## 5. Official Content & Legal Sign-off (Launch से पहले)
- 9 seeded official sources (`NCERT`, `CBSE`, `BSEB`, `BPSC`, `SSC`, `RRB`, `NTA`, `UPSC`, `PIB`) `is_enabled=False` पर हैं — copyright/terms जाँच के बाद ही उन्हें Admin Panel से enable करें।
- Public launch से पहले DPDP minor consent, RBI/NPCI/AutoPay, GST/TDS/KYC review और security penetration test ज़रूर करवाएँ।
