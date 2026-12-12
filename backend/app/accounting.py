"""Pure accounting-domain rules for GTT Accounting."""
from decimal import Decimal
from pydantic import BaseModel, Field, model_validator


class JournalLineInput(BaseModel):
    account_code: str = Field(min_length=1, max_length=32, pattern=r"^[A-Za-z0-9._-]+$")
    description: str = Field(default="", max_length=240)
    debit: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)
    credit: Decimal = Field(default=Decimal("0"), ge=0, max_digits=18, decimal_places=2)

    @model_validator(mode="after")
    def exactly_one_side(self):
        if (self.debit > 0) == (self.credit > 0):
            raise ValueError("Each journal line must have either a debit or a credit, not both.")
        return self


class JournalEntryInput(BaseModel):
    currency: str = Field(min_length=3, max_length=3, pattern=r"^[A-Z]{3}$")
    description: str = Field(min_length=3, max_length=500)
    lines: list[JournalLineInput] = Field(min_length=2, max_length=200)

    @model_validator(mode="after")
    def entry_balances(self):
        debit_total = sum((line.debit for line in self.lines), Decimal("0"))
        credit_total = sum((line.credit for line in self.lines), Decimal("0"))
        if debit_total != credit_total:
            raise ValueError("Journal entry is not balanced: total debits must equal total credits.")
        if debit_total <= 0:
            raise ValueError("Journal entry total must be greater than zero.")
        return self
