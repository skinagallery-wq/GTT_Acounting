from pydantic import ValidationError
import pytest
from app.schemas import JournalIn

def test_balanced_journal_is_accepted():
    item = JournalIn(reference="SALE-001", description="Test sale", currency="USD", lines=[
        {"account_id": 1, "debit": "125.50", "credit": "0"},
        {"account_id": 2, "debit": "0", "credit": "125.50"},
    ])
    assert sum(x.debit for x in item.lines) == sum(x.credit for x in item.lines)

def test_unbalanced_journal_is_rejected():
    with pytest.raises(ValidationError):
        JournalIn(reference="SALE-002", description="Unbalanced", currency="USD", lines=[
            {"account_id": 1, "debit": "125.50", "credit": "0"},
            {"account_id": 2, "debit": "0", "credit": "125.49"},
        ])

def test_a_line_cannot_have_both_debit_and_credit():
    with pytest.raises(ValidationError):
        JournalIn(reference="SALE-003", description="Invalid line", currency="USD", lines=[
            {"account_id": 1, "debit": "10", "credit": "5"},
            {"account_id": 2, "debit": "0", "credit": "5"},
        ])


from app.schemas import ContactCreate, SalesInvoiceCreate


def test_contact_kind_is_restricted():
    with pytest.raises(ValidationError):
        ContactCreate(kind="employee", name="Not a valid contact")


def test_sales_invoice_requires_at_least_one_line():
    with pytest.raises(ValidationError):
        SalesInvoiceCreate(contact_id=1, invoice_number="INV-1", currency="USD", lines=[])


def test_invoice_line_rejects_negative_quantity():
    with pytest.raises(ValidationError):
        SalesInvoiceCreate(contact_id=1, invoice_number="INV-2", currency="USD", lines=[
            {"description": "Service", "quantity": "-1", "unit_price": "10"}
        ])
