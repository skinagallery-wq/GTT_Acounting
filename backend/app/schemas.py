from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

class RegisterIn(BaseModel):
    company_name: str = Field(min_length=2, max_length=180)
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    currency: str = Field(default="USD", pattern=r"^[A-Z]{3}$")

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class AccountOut(BaseModel):
    id: int
    code: str
    name: str
    account_type: str
    model_config = ConfigDict(from_attributes=True)

class JournalLineIn(BaseModel):
    account_id: int
    debit: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=18, decimal_places=2)
    credit: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=18, decimal_places=2)
    memo: str = Field(default="", max_length=250)

    @model_validator(mode="after")
    def one_side_only(self):
        if (self.debit > 0) == (self.credit > 0):
            raise ValueError("Each line must contain either a debit or a credit, not both")
        return self

class JournalIn(BaseModel):
    reference: str = Field(min_length=1, max_length=40)
    description: str = Field(min_length=1, max_length=500)
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    lines: list[JournalLineIn] = Field(min_length=2, max_length=100)

    @model_validator(mode="after")
    def balanced(self):
        debit_total = sum((x.debit for x in self.lines), Decimal("0"))
        credit_total = sum((x.credit for x in self.lines), Decimal("0"))
        if debit_total <= 0 or debit_total != credit_total:
            raise ValueError("Journal entry must have equal, non-zero debit and credit totals")
        return self

class JournalOut(BaseModel):
    id: int
    reference: str
    description: str
    currency: str
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class ContactCreate(BaseModel):
    kind: str = Field(pattern=r"^(customer|supplier|both)$")
    name: str = Field(min_length=2, max_length=180)
    email: str = Field(default="", max_length=255)
    phone: str = Field(default="", max_length=40)
    tax_id: str = Field(default="", max_length=80)
    address: str = Field(default="", max_length=2000)


class ContactOut(ContactCreate):
    id: int
    is_active: bool
    model_config = ConfigDict(from_attributes=True)


class InvoiceLineIn(BaseModel):
    description: str = Field(min_length=1, max_length=250)
    quantity: Decimal = Field(gt=0, max_digits=18, decimal_places=3)
    unit_price: Decimal = Field(ge=0, max_digits=18, decimal_places=2)
    tax_rate: Decimal = Field(default=Decimal("0"), ge=0, le=100, max_digits=7, decimal_places=4)


class SalesInvoiceCreate(BaseModel):
    contact_id: int
    invoice_number: str = Field(min_length=1, max_length=40)
    due_date: datetime | None = None
    currency: str = Field(pattern=r"^[A-Z]{3}$")
    lines: list[InvoiceLineIn] = Field(min_length=1, max_length=100)


class SalesInvoiceOut(BaseModel):
    id: int
    contact_id: int
    invoice_number: str
    issue_date: datetime
    due_date: datetime | None
    currency: str
    status: str
    subtotal: Decimal
    tax_total: Decimal
    total: Decimal
    model_config = ConfigDict(from_attributes=True)
