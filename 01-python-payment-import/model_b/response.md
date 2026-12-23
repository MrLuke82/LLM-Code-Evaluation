To make the import both idempotent and atomic, validate and stage new transactions in a temporary dictionary first, then merge them into `ledger` only after the entire batch succeeds.

```python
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

```

**What Changed**

* **All-or-nothing updates:** New entries accumulate in `staged` instead of mutating `ledger` inside the loop. If any row raises `ValueError`, `ledger` stays untouched; on success, `ledger.update(staged)` mutates the original dictionary in place without modifying `rows`.
* **Consistent `ValueError` handling:** Missing `"transaction_id"` or `"amount"` keys, non-mapping rows, and non-string fields are caught explicitly so they raise `ValueError` rather than `KeyError` or `TypeError`.
* **Strict ID and amount validation:** Transaction IDs remain case-sensitive while rejecting empty strings and leading or trailing whitespace. `_AMOUNT_RE` restricts amounts to ASCII digits (`[0-9]`) with an optional decimal point and one or two fractional digits—blocking scientific notation, signs, underscores, whitespace, or non-ASCII digits that `Decimal()` alone accepts—before checking that the value is greater than zero and at most `999999.99`.
* **Duplicate and conflict detection:** Validated rows are checked against both `ledger` and `staged`. Matching `Decimal` values (such as `"15.5"` and `Decimal("15.50")`) are skipped without incrementing `total`, while mismatched amounts reject the batch.

**Tests**

```python
import copy
from decimal import Decimal
import unittest


class TestApplyPayments(unittest.TestCase):
    def test_applies_valid_payments_and_preserves_case_and_inputs(self):
        ledger = {"existing": Decimal("20.00")}
        ledger_ref = ledger
        rows = [
            {"transaction_id": "tx_1", "amount": "10.5"},
            {"transaction_id": "TX_1", "amount": "0.01"},
            {"transaction_id": "tx_max", "amount": "999999.99"},
        ]
        rows_snapshot = copy.deepcopy(rows)

        added_total = apply_payments(ledger, rows)

        self.assertEqual(added_total, Decimal("1000010.50"))
        self.assertIs(ledger, ledger_ref)
        self.assertEqual(
            ledger,
            {
                "existing": Decimal("20.00"),
                "tx_1": Decimal("10.5"),
                "TX_1": Decimal("0.01"),
                "tx_max": Decimal("999999.99"),
            },
        )
        self.assertEqual(rows, rows_snapshot)

    def test_skips_matching_duplicates_in_ledger_and_batch(self):
        ledger = {"tx_1": Decimal("25.00")}
        rows = [
            {"transaction_id": "tx_1", "amount": "25"},
            {"transaction_id": "tx_2", "amount": "15.50"},
            {"transaction_id": "tx_2", "amount": "15.5"},
        ]

        added_total = apply_payments(ledger, rows)

        self.assertEqual(added_total, Decimal("15.50"))
        self.assertEqual(
            ledger,
            {"tx_1": Decimal("25.00"), "tx_2": Decimal("15.50")},
        )

    def test_rejects_conflicting_duplicates_without_mutating_ledger(self):
        ledger = {"tx_1": Decimal("25.00")}

        # Conflict against an existing ledger entry after a valid new payment
        with self.assertRaises(ValueError):
            apply_payments(
                ledger,
                [
                    {"transaction_id": "tx_new", "amount": "10.00"},
                    {"transaction_id": "tx_1", "amount": "30.00"},
                ],
            )
        self.assertEqual(ledger, {"tx_1": Decimal("25.00")})

        # Conflict within the same batch
        with self.assertRaises(ValueError):
            apply_payments(
                ledger,
                [
                    {"transaction_id": "tx_dup", "amount": "10.00"},
                    {"transaction_id": "tx_dup", "amount": "10.01"},
                ],
            )
        self.assertEqual(ledger, {"tx_1": Decimal("25.00")})

    def test_rejects_missing_fields_and_invalid_values_atomically(self):
        invalid_rows = [
            {"transaction_id": "tx_missing_amount"},
            {"amount": "5.00"},
            {"transaction_id": "", "amount": "5.00"},
            {"transaction_id": " tx_lead", "amount": "5.00"},
            {"transaction_id": "tx_trail ", "amount": "5.00"},
            {"transaction_id": "tx_zero", "amount": "0.00"},
            {"transaction_id": "tx_neg", "amount": "-5.00"},
            {"transaction_id": "tx_plus", "amount": "+5.00"},
            {"transaction_id": "tx_over", "amount": "1000000.00"},
            {"transaction_id": "tx_scale", "amount": "5.123"},
            {"transaction_id": "tx_lead_dot", "amount": ".50"},
            {"transaction_id": "tx_trail_dot", "amount": "5."},
            {"transaction_id": "tx_sci", "amount": "1e2"},
            {"transaction_id": "tx_type", "amount": Decimal("5.00")},
        ]

        for bad_row in invalid_rows:
            with self.subTest(bad_row=bad_row):
                ledger = {"tx_1": Decimal("25.00")}
                batch = [{"transaction_id": "tx_ok", "amount": "5.00"}, bad_row]

                with self.assertRaises(ValueError):
                    apply_payments(ledger, batch)

                self.assertEqual(ledger, {"tx_1": Decimal("25.00")})


if __name__ == "__main__":
    unittest.main()

```
