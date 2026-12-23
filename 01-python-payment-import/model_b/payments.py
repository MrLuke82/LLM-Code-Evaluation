from collections.abc import Mapping
from decimal import Decimal
import re

_AMOUNT_RE = re.compile(r"\A[0-9]+(?:\.[0-9]{1,2})?\Z")
_MIN_AMOUNT = Decimal("0")
_MAX_AMOUNT = Decimal("999999.99")


def apply_payments(ledger, rows):
    staged = {}
    total = Decimal("0.00")

    for row in rows:
        if not isinstance(row, Mapping):
            raise ValueError("Each row must be a mapping.")
        if "transaction_id" not in row or "amount" not in row:
            raise ValueError("Each row must contain 'transaction_id' and 'amount'.")

        transaction_id = row["transaction_id"]
        raw_amount = row["amount"]

        if (
            not isinstance(transaction_id, str)
            or not transaction_id
            or transaction_id != transaction_id.strip()
        ):
            raise ValueError(f"Invalid transaction_id: {transaction_id!r}")

        if not isinstance(raw_amount, str) or not _AMOUNT_RE.fullmatch(raw_amount):
            raise ValueError(f"Invalid amount format: {raw_amount!r}")

        amount = Decimal(raw_amount)
        if amount <= _MIN_AMOUNT or amount > _MAX_AMOUNT:
            raise ValueError(f"Amount out of range: {raw_amount!r}")

        if transaction_id in ledger:
            if ledger[transaction_id] != amount:
                raise ValueError(
                    f"Conflicting amount for existing transaction_id {transaction_id!r}"
                )
            continue

        if transaction_id in staged:
            if staged[transaction_id] != amount:
                raise ValueError(
                    f"Conflicting amount for duplicate transaction_id {transaction_id!r}"
                )
            continue

        staged[transaction_id] = amount
        total += amount

    ledger.update(staged)
    return total