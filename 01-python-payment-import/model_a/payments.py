import re
from decimal import Decimal

_AMOUNT = re.compile(r"[0-9]+(?:\.[0-9]{1,2})?")
_MAX_AMOUNT = Decimal("999999.99")


def apply_payments(ledger, rows):
    pending = {}
    total = Decimal("0.00")

    for row in rows:
        try:
            transaction_id = row["transaction_id"]
            text = row["amount"]
        except (KeyError, TypeError):
            raise ValueError("missing field or malformed row") from None

        if (
            not isinstance(transaction_id, str)
            or not transaction_id
            or transaction_id != transaction_id.strip()
        ):
            raise ValueError(f"invalid transaction ID: {transaction_id!r}")

        if not isinstance(text, str) or not _AMOUNT.fullmatch(text):
            raise ValueError(f"invalid amount: {text!r}")
        amount = Decimal(text)
        if not 0 < amount <= _MAX_AMOUNT:
            raise ValueError(f"amount out of range: {text!r}")

        known = pending.get(transaction_id, ledger.get(transaction_id))
        if known is None:
            pending[transaction_id] = amount
            total += amount
        elif known != amount:
            raise ValueError(f"conflicting amount for ID: {transaction_id!r}")

    ledger.update(pending)
    return total
