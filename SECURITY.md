# Security and Privacy Baseline

## Current status

This repository is an early development foundation. It is **not production-ready** and must not be used to store real customer, employee, bank, tax, or accounting data.

The current API has no user authentication, authorization, tenant isolation, durable ledger storage, or production secrets management. The draft-entry validation endpoint is stateless and does not post transactions.

## Required before handling real data

- Implement verified identity, MFA options, secure password hashing, session expiry, refresh-token rotation, and account recovery.
- Enforce server-side role and company/tenant authorization on every protected request.
- Add database-level tenant isolation and automated cross-tenant access tests.
- Use TLS in transit, managed encryption at rest, secret vaults, and key rotation.
- Apply rate limits, request size limits, input validation, secure headers, and audit logging.
- Never log passwords, tokens, full bank details, or unnecessary personal data.
- Use append-only posted ledger records; corrections must use reversal/adjustment entries.
- Back up encrypted data and regularly test restoration.
- Define retention, export, correction, and deletion policies for each launch jurisdiction.
- Complete threat modeling, dependency scanning, penetration testing, and independent security review.

## Financial correctness

- Use fixed-precision decimal arithmetic for all money values.
- Require each posted journal entry to balance.
- Record currency, transaction date, posting date, exchange-rate source, and rate timestamp.
- Make posting idempotent to prevent duplicate submissions.
- Separate draft, approved, and posted states.
- Require explicit human approval for posting and regulated submissions.

## Privacy and compliance

Compliance requirements vary by country and customer type. Before launch, obtain jurisdiction-specific legal, tax, accounting, and privacy review. Do not advertise certification or regulatory compliance until independently verified.
