I'll fix the function and run tests against your rules before sending it.

Deduplicating by ID and applying batches all-or-nothing still doesn't cover two threads calling this on the same ledger: **do your imports ever run concurrently?** [Certain] The function below isn't thread-safe, so in that case you'd need a lock around the whole call.

```python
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
```

**What changed**
- [Certain] **Atomicity:** new payments go into `pending`, and the ledger is updated only after every row passes.
- [Certain] **Duplicates:** each ID is checked against both the batch and the ledger. Amounts are compared as `Decimal`, so `"10.5"` matches `"10.50"`.
- [Certain] **Validation:** the regex rejects signs, exponents, `NaN`, non-ASCII digits and trailing newlines. Missing fields raise `ValueError` instead of `KeyError`.
- [Likely] **Spaces in IDs:** I read your rule as covering tabs and newlines too, so I used `strip()`. If you mean literal spaces only, use `strip(" ")`.

**A few tests** (assuming the function is in `payments.py`)

```python
from decimal import Decimal
import pytest
from payments import apply_payments

def row(tid, amount):
    return {"transaction_id": tid, "amount": amount}

def test_duplicates_counted_once():
    ledger = {"old": Decimal("5.00")}
    rows = [row("old", "5"), row("new", "10.5"), row("new", "10.50")]
    assert apply_payments(ledger, rows) == Decimal("10.50")
    assert ledger == {"old": Decimal("5.00"), "new": Decimal("10.50")}

@pytest.mark.parametrize("bad", [
    row("old", "6.00"),       # conflicts with the ledger
    row("new", "2.00"),       # conflicts within the batch
    {"amount": "1"},          # missing field
    row("x", "1000000"),      # over the limit
])
def test_failed_batch_changes_nothing(bad):
    ledger = {"old": Decimal("5.00")}
    with pytest.raises(ValueError):
        apply_payments(ledger, [row("new", "1.00"), bad])
    assert ledger == {"old": Decimal("5.00")}
```

[Certain] The attached `test_payments.py` is a broader version that uses only the standard library (`unittest`), and all 4 of its test methods passed. The shorter `pytest` sample above is for reading, and I didn't run it.
