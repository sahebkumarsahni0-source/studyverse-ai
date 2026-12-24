# STUDYVERSE AI — Billing & Invoice Guide

**Version:** 0.1 (Part 21 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Invoice Requirements
- Sequential, gap-auditable invoice numbering per financial year.
- Fields: invoice number, student billing details, plan name, purchase date, validity period, tax breakdown (CGST/SGST/IGST where legally applicable), discount/coupon line, exact total amount, gateway payment reference, payment status.
- **Honesty Rule:** Never fabricate GSTIN, PAN, CIN, or tax registration details; populate only verified company details prior to launch.
- Private authenticated PDF download only (owner or authorized `Finance Admin` / `Super Admin`).
