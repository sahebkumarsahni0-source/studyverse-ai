# STUDYVERSE AI — API Provider Configuration & Validation Guide (Addendum A)

**Version:** 1.0-spec · **Last Updated:** 2026-12-22

---

## 1. Provider-Specific Configuration Schemas
Never force every provider into one rigid form. Each `IntegrationProvider` declares a JSON configuration schema defining required and optional fields:
- Integration name, Provider name, Environment
- API endpoint / base URL
- Secret references (API key, secret key, client ID, client secret)
- Project ID / Account ID, Model name, Region, Provider-specific options (e.g., DLT sender ID, webhook secret ref, S3 bucket name)

## 2. Pre-Save Validation Gate
Before saving or activating any configuration, backend validation checks:
- Required fields & correct HTTPS endpoint format
- Schema validity & provider adapter compatibility
- Missing credentials or unsupported model identifier
- Duplicate active integration conflict in same category + environment
- Environment isolation check (never auto-promote dev keys to production)

**Incomplete or unvalidated configurations cannot be marked Active.** Existing working configurations remain untouched until the replacement validates and activates successfully.

## 3. Safe Add / Edit / Replace / Remove Rules
- **Add / Edit / Replace / Rotate Secret / Change Model / Update Endpoint:** Creates a new `IntegrationConfigurationVersion` record.
- **Archive / Remove:** Displays all dependent modules from `IntegrationModuleMapping`. Blocks hard removal when critical platform modules depend on an active primary integration without a replacement.
- **Safe Connection Testing:** Tests connectivity/auth/rate-limits/latency using read-only/sandbox probes — **never** triggers real payments, live SMS charges, or destructive user actions.
