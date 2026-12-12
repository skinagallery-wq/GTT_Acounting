# GTT Accounting

**Bilingual business accounting for Iran and international markets.**

GTT Accounting is planned as a secure, multi-company accounting platform with an Android application and web dashboard. The product is designed around a shared accounting core and country-specific localization modules.

> Project status: planning and foundation. This repository does not yet contain a production-ready accounting system or installable APK.

## Product goals

- Double-entry bookkeeping with balanced journal entries
- Company, branch, user, and role management
- Customers, suppliers, invoices, payments, expenses, and bank accounts
- Financial statements and management reports
- Multi-currency transactions with traceable exchange rates
- Persian (RTL) and English (LTR) user experiences
- Iran-specific and international localization modules
- Auditable actions, secure access controls, and backups

## Planned architecture

| Layer | Planned technology |
|---|---|
| Android application | Flutter |
| Web dashboard | Next.js |
| API | Python / FastAPI |
| Database | PostgreSQL |
| Background jobs and cache | Redis |
| File storage | S3-compatible object storage |
| CI | GitHub Actions |

## Localization strategy

The accounting engine is shared. Country-specific rules are isolated in localization modules.

- **Iran:** configurable Persian calendar support, IRR / toman display conventions, local tax workflows, and integration points for applicable government systems. Regulatory behavior must be verified before release.
- **International:** configurable fiscal years, currencies, tax rules, date and number formats, and accounting/reporting policies appropriate to each launch country.

The application must never assume that one tax rule or accounting policy applies to every country.

## Security principles

- Tenant isolation between companies
- Role-based access control
- Secure authentication and session management
- Encryption in transit and at rest
- Immutable audit history for posted accounting records
- Reversal/correction workflows instead of silent edits to posted entries
- Automated backups and restore testing

## AI assistant

The planned finance assistant can summarize authorized reports, explain variances, and extract draft information from documents. AI-generated entries remain drafts until reviewed and approved by an authorized user. The assistant does not replace a qualified accountant or tax professional.

## Development status

This repository currently contains product and architecture documentation. Features, integrations, compliance claims, and APK builds will be marked complete only after implementation and testing.

## License

No open-source license has been selected yet. All rights remain with the repository owner unless a license is added.
