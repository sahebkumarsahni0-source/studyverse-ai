# STUDYVERSE AI — Production Deployment, Legal, Play Store & Backup Guide

**No real secrets or API keys are stored in this guide.**

## 1. Environments & Secret Management
- Maintain separate `.env` files for **development**, **staging**, and **production** (`env/.env.backend.example`, `env/.env.web.example`, `env/.env.docker.example`).
- Production must set `DEBUG=False`, a strong random `SECRET_KEY`, explicit `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `CSRF_TRUSTED_ORIGINS`, and HTTPS (`SECURE_SSL_REDIRECT=True`, secure cookies, HSTS).
- Paid AI providers (`allow_paid_fallback=False` default) and paid SMS (`sms_enabled=False` default) stay OFF until explicitly enabled by an authorized Admin.

## 2. Database Backup, Media Backup & Restore (PostgreSQL)
```bash
# Daily PostgreSQL backup
pg_dump "$DATABASE_URL" | gzip > "backups/studyverse_$(date +%F).sql.gz"

# Restore drill (staging first!)
gunzip -c backups/studyverse_YYYY-MM-DD.sql.gz | psql "$STAGING_DATABASE_URL"

# Uploaded documents / media backup (sync to versioned object storage)
aws s3 sync s3://studyverse-media/ s3://studyverse-media-backup/
```
- Retention policy: keep 7 daily, 4 weekly, and 6 monthly encrypted backups.

## 3. Rollback Procedure
1. Keep previous Docker image tag / git release ready.
2. Restore database snapshot if a migration is irreversible (always test migrations on staging first).
3. Switch traffic back to previous release and verify `/api/v1/analytics/admin/health/` and login flow.

## 4. Legal & Google Play Store Readiness Checklist
- [x] Account export endpoint implemented (`GET /api/v1/accounts/export/`)
- [x] Account deletion request endpoint implemented (`POST /api/v1/accounts/delete-request/`) — audited, non-destructive until retention window
- [x] AI-generated vs Official Verified PYQ provenance clearly labeled across APIs
- [x] Rubric/OCR evaluations labeled `is_ai_estimate=True` with educational disclaimer
- [ ] Publish hosted public URLs for **Terms of Service**, **Privacy Policy**, **Refund Policy**, and **Contact/Support** before Play Store submission
- [ ] Complete Google Play Data Safety form and internal-testing APK verification on physical Android devices
