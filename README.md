# Ledgerly — Business Accounting Platform

Ledgerly is the accounting product in this repository. The repository name remains GTT_Acounting; the mobile app is presented as Ledgerly.

## Components

- Android client: Flutter application. The current APK is an early interface demo and is not yet connected to this API.
- Web preview: Next.js product landing page.
- API: FastAPI with company-scoped authentication, ledger, contacts, draft sales invoices and reporting endpoints.
- Database: PostgreSQL via SQLAlchemy.
- Local development: Docker Compose.

## API foundation currently implemented

- Company registration and email/password login.
- Argon2 password hashing and short-lived signed access tokens.
- Company-scoped account and journal queries.
- Starter chart of accounts created for each new company.
- Double-entry journal validation using fixed-precision Decimal values.
- Posted journal entries and reversal entries rather than silent editing.
- Audit events for registration, posting and reversal.
- API endpoints for health, identity, accounts, journals, audit history and trial balance.
- Customer/supplier contact records scoped to the authenticated company.
- Draft sales invoices with validated line quantities, unit prices, percentage tax rates and server-calculated totals.

The API currently supports a company's base currency only. Sales invoices can currently be saved as drafts; invoice posting into the general ledger, purchase bills, payment allocation, bank reconciliation, jurisdiction-specific tax modules, multi-currency conversion, full financial statements, approval workflows, user invitations, MFA, refresh-token rotation and mobile API integration remain to be implemented.

## Run the API locally

1. Install Docker Desktop or Docker Engine.
2. In the backend folder, copy .env.example to .env.
3. Set a unique random JWT_SECRET (at least 32 characters) and a strong database password.
4. Run docker compose up --build.
5. Open http://localhost:8000/docs on the local development machine.

The API uses development-only automatic table creation. Production deployment requires versioned database migrations and a reviewed deployment configuration. Never expose the development configuration to the public internet.

## Core accounting rules

- Every posted journal entry must balance: total debits equal total credits.
- Monetary values use fixed-precision decimal types.
- Posted entries are corrected through reversal records rather than silent edits.
- All business-owned API records are scoped to the authenticated company.
- AI-assisted extraction and suggestions must remain drafts until reviewed and explicitly approved.

## Localization and compliance

The accounting core is country-neutral. Currency, fiscal-year, calendar, tax, invoice and reporting rules are country-specific modules. Iranian tax and statutory workflows, Persian calendar behavior and international compliance integrations require jurisdiction-specific validation by qualified professionals before release. No certification or tax-compliance claim is made.

## Release gates

Before production use: mobile/API integration, versioned migrations, MFA and session hardening, rate limiting, database-level tenant isolation, encryption and key management, backup/restore drills, monitoring, penetration testing, legal/privacy review, local tax/accounting validation, and signed Android release management.

## License

No open-source license has been selected. All rights remain with the repository owner unless a license is added.
