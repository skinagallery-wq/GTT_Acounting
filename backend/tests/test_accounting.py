import pytest
from pydantic import ValidationError
from app.accounting import JournalEntryInput


def test_balanced_entry_is_valid():
    entry = JournalEntryInput(
        currency="EUR",
        description="Office equipment purchase",
        lines=[
            {"account_code": "1500", "debit": "120.00"},
            {"account_code": "1000", "credit": "120.00"},
        ],
    )
    assert sum(line.debit for line in entry.lines) == sum(line.credit for line in entry.lines)


def test_unbalanced_entry_is_rejected():
    with pytest.raises(ValidationError):
        JournalEntryInput(
            currency="IRR",
            description="Unbalanced test",
            lines=[
                {"account_code": "1100", "debit": "1000"},
                {"account_code": "4000", "credit": "900"},
            ],
        )


def test_line_cannot_have_debit_and_credit():
    with pytest.raises(ValidationError):
        JournalEntryInput(
            currency="USD",
            description="Invalid line",
            lines=[
                {"account_code": "1000", "debit": "10", "credit": "10"},
                {"account_code": "4000", "credit": "10"},
            ],
        )
