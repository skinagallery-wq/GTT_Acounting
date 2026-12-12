from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from .config import settings
from .db import Base, engine, get_db
from .deps import current_user
from .models import Account, AuditEvent, Company, Contact, JournalEntry, JournalLine, SalesInvoice, SalesInvoiceLine, User
from .schemas import AccountOut, ContactCreate, ContactOut, JournalIn, JournalOut, RegisterIn, SalesInvoiceCreate, SalesInvoiceOut, TokenOut
from .security import hash_password, make_token, verify_password

app = FastAPI(
    title="Ledgerly Accounting API",
    description="Company-scoped accounting API foundation. Not a certified tax or statutory filing system.",
    version="0.2.0",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
)
if settings.cors_origin_list:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST"],
        allow_headers=["Authorization", "Content-Type"],
    )

@app.on_event("startup")
def startup():
    # Convenient local bootstrap only. Production must use reviewed, versioned migrations.
    if settings.app_env == "development":
        Base.metadata.create_all(bind=engine)

@app.get("/health", tags=["Operations"])
def health():
    return {"status": "ok", "service": "ledgerly-api", "version": "0.2.0"}

@app.post("/auth/register", response_model=TokenOut, status_code=201, tags=["Identity"])
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    email = str(payload.email).lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="Email is already registered")
    company = Company(name=payload.company_name.strip(), base_currency=payload.currency)
    db.add(company)
    db.flush()
    user = User(company_id=company.id, email=email, password_hash=hash_password(payload.password), role="owner")
    db.add(user)
    db.flush()
    seed = [
        ("1000", "Cash", "asset"),
        ("1100", "Accounts receivable", "asset"),
        ("2000", "Accounts payable", "liability"),
        ("3000", "Owner equity", "equity"),
        ("4000", "Sales revenue", "revenue"),
        ("5000", "Operating expenses", "expense"),
    ]
    db.add_all([Account(company_id=company.id, code=code, name=name, account_type=kind) for code, name, kind in seed])
    db.add(AuditEvent(company_id=company.id, actor_id=user.id, action="company.registered",
                      entity_type="company", entity_id=str(company.id), detail="Initial company created"))
    db.commit()
    return TokenOut(access_token=make_token(user.id, company.id, user.role))

@app.post("/auth/login", response_model=TokenOut, tags=["Identity"])
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form.username.lower()).first()
    if not user or not user.is_active or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Incorrect email or password",
                            headers={"WWW-Authenticate": "Bearer"})
    return TokenOut(access_token=make_token(user.id, user.company_id, user.role))

@app.get("/me", tags=["Identity"])
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    company = db.query(Company).filter(Company.id == user.company_id).first()
    return {"id": user.id, "email": user.email, "role": user.role,
            "company": company.name, "currency": company.base_currency}

@app.get("/accounts", response_model=list[AccountOut], tags=["Accounting"])
def accounts(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return (db.query(Account)
            .filter(Account.company_id == user.company_id, Account.is_active.is_(True))
            .order_by(Account.code).all())

@app.post("/journal-entries", response_model=JournalOut, status_code=201, tags=["Accounting"])
def create_journal(payload: JournalIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    account_ids = {line.account_id for line in payload.lines}
    owned = (db.query(Account.id)
             .filter(Account.company_id == user.company_id, Account.id.in_(account_ids), Account.is_active.is_(True))
             .all())
    if len(owned) != len(account_ids):
        raise HTTPException(status_code=400, detail="One or more accounts do not belong to this company")
    company = db.query(Company).filter(Company.id == user.company_id).first()
    if payload.currency != company.base_currency:
        raise HTTPException(status_code=400, detail="Only the company's base currency is enabled in this API version")
    if db.query(JournalEntry).filter(JournalEntry.company_id == user.company_id,
                                     JournalEntry.reference == payload.reference).first():
        raise HTTPException(status_code=409, detail="This journal reference already exists")
    entry = JournalEntry(company_id=user.company_id, reference=payload.reference,
                         description=payload.description, currency=payload.currency,
                         status="posted", created_by=user.id)
    entry.lines = [JournalLine(account_id=line.account_id, debit=line.debit,
                               credit=line.credit, memo=line.memo) for line in payload.lines]
    db.add(entry)
    db.flush()
    db.add(AuditEvent(company_id=user.company_id, actor_id=user.id, action="journal.posted",
                      entity_type="journal_entry", entity_id=str(entry.id),
                      detail=f"Posted balanced entry {entry.reference}"))
    db.commit()
    db.refresh(entry)
    return entry

@app.get("/journal-entries", response_model=list[JournalOut], tags=["Accounting"])
def list_journals(user: User = Depends(current_user), db: Session = Depends(get_db),
                  limit: int = 100, offset: int = 0):
    if limit < 1 or limit > 500 or offset < 0:
        raise HTTPException(status_code=400, detail="Invalid pagination")
    return (db.query(JournalEntry)
            .filter(JournalEntry.company_id == user.company_id)
            .order_by(JournalEntry.created_at.desc())
            .offset(offset).limit(limit).all())

@app.post("/journal-entries/{entry_id}/reverse", response_model=JournalOut,
          status_code=201, tags=["Accounting"])
def reverse_journal(entry_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    original = (db.query(JournalEntry).options(joinedload(JournalEntry.lines))
                .filter(JournalEntry.id == entry_id, JournalEntry.company_id == user.company_id).first())
    if not original:
        raise HTTPException(status_code=404, detail="Journal entry not found")
    if original.status != "posted":
        raise HTTPException(status_code=409, detail="Only posted entries can be reversed")
    reversal = JournalEntry(
        company_id=user.company_id, reference=f"REV-{original.reference}"[:40],
        description=f"Reversal of {original.reference}", currency=original.currency,
        status="posted", created_by=user.id,
    )
    reversal.lines = [
        JournalLine(account_id=line.account_id, debit=line.credit, credit=line.debit,
                    memo=f"Reversal: {line.memo}"[:250])
        for line in original.lines
    ]
    original.status = "reversed"
    db.add(reversal)
    db.flush()
    db.add(AuditEvent(company_id=user.company_id, actor_id=user.id, action="journal.reversed",
                      entity_type="journal_entry", entity_id=str(original.id),
                      detail=f"Reversed by entry {reversal.id}"))
    db.commit()
    db.refresh(reversal)
    return reversal

@app.get("/audit", tags=["Audit"])
def audit(user: User = Depends(current_user), db: Session = Depends(get_db), limit: int = 100):
    if limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="Invalid limit")
    rows = (db.query(AuditEvent).filter(AuditEvent.company_id == user.company_id)
            .order_by(AuditEvent.created_at.desc()).limit(limit).all())
    return [{"id": row.id, "action": row.action, "entity_type": row.entity_type,
             "entity_id": row.entity_id, "detail": row.detail, "created_at": row.created_at}
            for row in rows]


@app.get("/reports/trial-balance", tags=["Reports"])
def trial_balance(user: User = Depends(current_user), db: Session = Depends(get_db)):
    rows = (db.query(
                Account.id, Account.code, Account.name, Account.account_type,
                func.coalesce(func.sum(JournalLine.debit), 0).label("debit_total"),
                func.coalesce(func.sum(JournalLine.credit), 0).label("credit_total"),
            )
            .outerjoin(JournalLine, JournalLine.account_id == Account.id)
            .outerjoin(JournalEntry, JournalEntry.id == JournalLine.entry_id)
            .filter(Account.company_id == user.company_id, Account.is_active.is_(True))
            .filter((JournalEntry.id.is_(None)) | ((JournalEntry.company_id == user.company_id) & (JournalEntry.status == "posted")))
            .group_by(Account.id, Account.code, Account.name, Account.account_type)
            .order_by(Account.code).all())
    items = []
    total_debit = 0
    total_credit = 0
    for row in rows:
        debit = row.debit_total
        credit = row.credit_total
        net_debit = max(debit - credit, 0)
        net_credit = max(credit - debit, 0)
        total_debit += net_debit
        total_credit += net_credit
        items.append({
            "account_id": row.id, "code": row.code, "name": row.name,
            "account_type": row.account_type, "debit": str(net_debit),
            "credit": str(net_credit),
        })
    return {"currency": db.query(Company.base_currency).filter(Company.id == user.company_id).scalar(),
            "accounts": items, "total_debit": str(total_debit),
            "total_credit": str(total_credit), "balanced": total_debit == total_credit}


@app.post("/contacts", response_model=ContactOut, status_code=201, tags=["Contacts"])
def create_contact(payload: ContactCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    contact = Contact(company_id=user.company_id, **payload.model_dump())
    db.add(contact)
    db.flush()
    db.add(AuditEvent(company_id=user.company_id, actor_id=user.id, action="contact.created",
                      entity_type="contact", entity_id=str(contact.id), detail=f"Created {contact.kind} contact"))
    db.commit()
    db.refresh(contact)
    return contact


@app.get("/contacts", response_model=list[ContactOut], tags=["Contacts"])
def list_contacts(user: User = Depends(current_user), db: Session = Depends(get_db),
                  kind: str | None = None, limit: int = 100, offset: int = 0):
    if limit < 1 or limit > 500 or offset < 0:
        raise HTTPException(status_code=400, detail="Invalid pagination")
    query = db.query(Contact).filter(Contact.company_id == user.company_id, Contact.is_active.is_(True))
    if kind:
        if kind not in {"customer", "supplier", "both"}:
            raise HTTPException(status_code=400, detail="Invalid contact kind")
        query = query.filter(Contact.kind == kind)
    return query.order_by(Contact.name).offset(offset).limit(limit).all()


@app.post("/sales-invoices", response_model=SalesInvoiceOut, status_code=201, tags=["Sales"])
def create_sales_invoice(payload: SalesInvoiceCreate, user: User = Depends(current_user),
                         db: Session = Depends(get_db)):
    contact = db.query(Contact).filter(
        Contact.id == payload.contact_id, Contact.company_id == user.company_id,
        Contact.is_active.is_(True), Contact.kind.in_(["customer", "both"])
    ).first()
    if not contact:
        raise HTTPException(status_code=400, detail="Customer does not exist in this company")
    company = db.query(Company).filter(Company.id == user.company_id).first()
    if payload.currency != company.base_currency:
        raise HTTPException(status_code=400, detail="Invoice currency must match company base currency")
    if db.query(SalesInvoice).filter(
        SalesInvoice.company_id == user.company_id,
        SalesInvoice.invoice_number == payload.invoice_number
    ).first():
        raise HTTPException(status_code=409, detail="Invoice number already exists")
    from decimal import Decimal, ROUND_HALF_UP
    money = lambda value: value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    prepared = []
    subtotal = Decimal("0")
    tax_total = Decimal("0")
    for line in payload.lines:
        base = money(line.quantity * line.unit_price)
        tax = money(base * line.tax_rate / Decimal("100"))
        subtotal += base
        tax_total += tax
        prepared.append(SalesInvoiceLine(
            description=line.description, quantity=line.quantity, unit_price=line.unit_price,
            tax_rate=line.tax_rate, line_subtotal=base, line_tax=tax
        ))
    invoice = SalesInvoice(
        company_id=user.company_id, contact_id=contact.id,
        invoice_number=payload.invoice_number, due_date=payload.due_date,
        currency=payload.currency, status="draft",
        subtotal=money(subtotal), tax_total=money(tax_total),
        total=money(subtotal + tax_total), created_by=user.id, lines=prepared
    )
    db.add(invoice)
    db.flush()
    db.add(AuditEvent(company_id=user.company_id, actor_id=user.id, action="sales_invoice.draft_created",
                      entity_type="sales_invoice", entity_id=str(invoice.id),
                      detail=f"Created draft invoice {invoice.invoice_number}"))
    db.commit()
    db.refresh(invoice)
    return invoice


@app.get("/sales-invoices", response_model=list[SalesInvoiceOut], tags=["Sales"])
def list_sales_invoices(user: User = Depends(current_user), db: Session = Depends(get_db),
                        limit: int = 100, offset: int = 0):
    if limit < 1 or limit > 500 or offset < 0:
        raise HTTPException(status_code=400, detail="Invalid pagination")
    return (db.query(SalesInvoice).filter(SalesInvoice.company_id == user.company_id)
            .order_by(SalesInvoice.created_at.desc()).offset(offset).limit(limit).all())
