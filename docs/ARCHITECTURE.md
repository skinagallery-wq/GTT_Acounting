# GTT Accounting — Initial Architecture

## 1. Product shape

- Flutter Android client
- Next.js web application
- FastAPI backend
- PostgreSQL relational database
- Redis for cache and background task coordination
- Object storage for attachments and generated documents

## 2. Core bounded modules

1. Identity and access
2. Tenant, company, and branch management
3. Chart of accounts
4. General ledger and journal entries
5. Customers and suppliers
6. Sales invoices and credit notes
7. Purchases and expenses
8. Payments, cash, and bank accounts
9. Multi-currency and exchange-rate history
10. Financial reports
11. Audit trail and document storage
12. Country localization and tax integrations

## 3. Accounting invariants

- Every posted journal entry must balance: total debits equal total credits.
- Posted entries are not silently edited or deleted.
- Corrections use linked reversal or adjustment entries.
- Each entry records company, currency, effective date, creator, approver (where required), and timestamps.
- Monetary values use fixed-precision decimal types, never binary floating-point.
- Exchange rates are stored with their source, effective timestamp, and base/quote currencies.
- Financial reports must be reproducible from ledger data and documented accounting policies.

## 4. Multi-tenancy

Every business-owned record is scoped to a tenant and company. Authorization is enforced by the API, not only by the client UI. Database constraints and tests must prevent cross-tenant reads and writes.

## 5. Localization

Localization is separated from the ledger:

- Locale: language, RTL/LTR, number formatting, date display, calendar display.
- Currency: ISO currency code, precision, display symbol, and conversion policy.
- Tax: country-specific configuration, effective dates, exemptions, and reporting rules.
- Compliance integrations: isolated adapters with explicit credentials, audit logs, retries, and error handling.

Store canonical timestamps and dates consistently; render them according to the user's and company's configured locale and fiscal calendar. Preserve the original transaction date and accounting period.

## 6. AI boundaries

AI may produce summaries, classifications, and draft data. It cannot post journal entries, alter posted transactions, submit tax declarations, or move money without an explicit authorized human action and a validated workflow.

## 7. Release gates

Before a production release:

- Unit and integration tests for ledger balancing and posting rules
- Tenant isolation and authorization tests
- Currency conversion and rounding tests
- Localization and calendar tests
- Backup and restore tests
- Security review and dependency scanning
- Country-specific legal and tax review
- End-to-end tests on supported Android devices
