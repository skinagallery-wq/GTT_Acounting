# Security and Privacy Baseline

## Current status

This repository is an early development foundation. It is **not production-ready** and must not be used to store real customer, employee, bank, tax, or accounting data. Authentication, company-scoped data access, password hashing, balanced journal validation and audit events are being implemented, but deployment hardening and independent review remain release blockers.

## Implemented foundation

- Password hashing using Argon2 via pwdlib.
- Short-lived signed access tokens.
- Company-scoped database queries in protected API routes.
- Company-specific chart of accounts.
- Fixed-precision decimal validation and balanced journal rules.
- Posted entries are corrected through reversal records rather than silent edits.
- Audit events for company registration and ledger posting/reversal.

## Required before handling real data

- MFA, refresh-token rotation, secure account recovery and rate limiting.
- Database-level tenant isolation and automated cross-tenant access tests.
- TLS, managed encryption at rest, secret vaults and key rotation.
- Production migrations, monitoring, alerting, dependency scanning and security headers.
- Encrypted backups with tested restoration.
- Threat modeling, penetration testing and independent security review.
- Privacy, retention, export and deletion policies for each launch jurisdiction.

## Financial correctness

- Use fixed-precision decimal arithmetic for all money values.
- Require each posted journal entry to balance.
- Record currency and accounting dates.
- Make posting idempotent to prevent duplicate submissions.
- Separate draft, approved and posted states in the full product.
- Require explicit human approval for posting and regulated submissions.

## Privacy and compliance

Requirements vary by country and customer type. Obtain jurisdiction-specific legal, tax, accounting and privacy review before launch. Do not advertise certification or regulatory compliance until independently verified.
