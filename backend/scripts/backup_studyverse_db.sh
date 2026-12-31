#!/usr/bin/env bash
# STUDYVERSE AI — Automated 4–5 Month+ Encrypted PostgreSQL Backup Script
# Retention: 7 Daily + 4 Weekly + 5 Monthly (covers 5 full months of disaster recovery)
set -euo pipefail

BACKUP_ROOT="${BACKUP_ROOT:-/var/backups/studyverse_ai}"
DATE_TAG="$(date -u +%Y-%m-%d_%H%M%S)"
DAY_OF_WEEK="$(date -u +%u)"   # 7 = Sunday
DAY_OF_MONTH="$(date -u +%d)"  # 01 = 1st of month

if [[ -z "${DATABASE_URL:-}" ]]; then
  echo "ERROR: DATABASE_URL environment variable is required." >&2
  exit 1
fi

mkdir -p "${BACKUP_ROOT}/daily" "${BACKUP_ROOT}/weekly" "${BACKUP_ROOT}/monthly"

RAW_FILE="${BACKUP_ROOT}/daily/studyverse_${DATE_TAG}.sql.gz"
pg_dump "${DATABASE_URL}" --no-owner --no-acl | gzip -9 > "${RAW_FILE}"

FINAL_FILE="${RAW_FILE}"
if [[ -n "${BACKUP_ENCRYPTION_PASSPHRASE:-}" ]]; then
  ENC_FILE="${RAW_FILE}.enc"
  openssl enc -aes-256-cbc -pbkdf2 -salt -in "${RAW_FILE}" -out "${ENC_FILE}" -pass env:BACKUP_ENCRYPTION_PASSPHRASE
  rm -f "${RAW_FILE}"
  FINAL_FILE="${ENC_FILE}"
fi

# Weekly copy on Sundays
if [[ "${DAY_OF_WEEK}" == "7" ]]; then
  cp "${FINAL_FILE}" "${BACKUP_ROOT}/weekly/"
fi

# Monthly copy on the 1st of each month
if [[ "${DAY_OF_MONTH}" == "01" ]]; then
  cp "${FINAL_FILE}" "${BACKUP_ROOT}/monthly/"
fi

# Enforce retention: 7 daily, 4 weekly (~30d), 5 monthly (~150d / 5 months)
find "${BACKUP_ROOT}/daily"   -type f -mtime +7   -delete
find "${BACKUP_ROOT}/weekly"  -type f -mtime +30  -delete
find "${BACKUP_ROOT}/monthly" -type f -mtime +155 -delete

echo "StudyVerse AI backup complete: ${FINAL_FILE}"
