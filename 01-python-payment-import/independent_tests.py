import copy
import importlib.util
import sys
import unittest
from decimal import Decimal
from pathlib import Path

model = sys.argv.pop(1)
path = Path(__file__).resolve().parent / model / "payments.py"
spec = importlib.util.spec_from_file_location("candidate", path)
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)
apply_payments = candidate.apply_payments


def payment(tid, amount):
    return {"transaction_id": tid, "amount": amount}


class PaymentImportTests(unittest.TestCase):
    def assert_rejected(self, rows):
        ledger = {"old": Decimal("12.00")}
        snapshot = [(key, value.as_tuple()) for key, value in ledger.items()]
        original_rows = copy.deepcopy(rows)

        with self.assertRaises(ValueError):
            apply_payments(ledger, rows)

        self.assertEqual(
            [(key, value.as_tuple()) for key, value in ledger.items()],
            snapshot,
        )
        self.assertEqual(rows, original_rows)

    def test_exact_decimal_total(self):
        ledger = {"old": Decimal("12.00")}
        total = apply_payments(ledger, [
            payment("a", "0.1"), payment("b", "0.2")
        ])
        self.assertIsInstance(total, Decimal)
        self.assertEqual(total, Decimal("0.30"))
        self.assertEqual(ledger, {
            "old": Decimal("12.00"),
            "a": Decimal("0.1"),
            "b": Decimal("0.2"),
        })

    def test_replay_of_prior_payment(self):
        ledger = {"old": Decimal("12.00")}
        self.assertEqual(
            apply_payments(ledger, [payment("old", "12")]), Decimal("0")
        )
        self.assertEqual(ledger["old"].as_tuple(), Decimal("12.00").as_tuple())
        self.assertEqual(len(ledger), 1)

    def test_duplicate_within_batch(self):
        ledger = {}
        rows = [payment("a", "1.50"), payment("a", "1.5")]
        self.assertEqual(apply_payments(ledger, rows), Decimal("1.50"))
        self.assertEqual(ledger, {"a": Decimal("1.50")})

    def test_prior_conflict_rolls_back(self):
        self.assert_rejected([payment("new", "2"), payment("old", "13")])

    def test_batch_conflict_rolls_back(self):
        self.assert_rejected([payment("new", "2"), payment("new", "3")])

    def test_missing_fields(self):
        for row in [{"transaction_id": "x"}, {"amount": "5"}]:
            with self.subTest(row=row):
                self.assert_rejected([payment("new", "2"), row])

    def test_invalid_ids(self):
        for tid in ["", " x", "x ", 42, None, False]:
            with self.subTest(tid=tid):
                self.assert_rejected([payment("new", "2"), payment(tid, "5")])

    def test_invalid_amounts(self):
        invalid = [
            ".50", "5.", "5.123", "+5", "-5", "1e2", "1_00",
            "１", "5\n", " 5", "5 ", "NaN", "Infinity",
            None, 5, 5.0, Decimal("5")
        ]
        for amount in invalid:
            with self.subTest(amount=amount):
                self.assert_rejected([
                    payment("new", "2"), payment("bad", amount)
                ])

    def test_amount_bounds(self):
        ledger = {}
        total = apply_payments(ledger, [
            payment("min", "0.01"), payment("max", "999999.99")
        ])
        self.assertEqual(total, Decimal("1000000.00"))
        for amount in ["0", "0.00", "1000000", "1000000.00"]:
            with self.subTest(amount=amount):
                self.assert_rejected([
                    payment("new", "2"), payment("bad", amount)
                ])

    def test_case_sensitive_ids(self):
        ledger = {}
        self.assertEqual(apply_payments(ledger, [
            payment("tx", "1"), payment("TX", "2")
        ]), Decimal("3"))
        self.assertEqual(ledger, {"tx": Decimal("1"), "TX": Decimal("2")})

    def test_valid_amount_forms(self):
        ledger = {}
        rows = [payment("a", "001"), payment("b", "2.5"), payment("c", "3.25")]
        self.assertEqual(apply_payments(ledger, rows), Decimal("6.75"))

    def test_input_rows_are_not_modified(self):
        rows = [payment("a", "1"), payment("a", "1.00"), payment("b", "2")]
        snapshot = copy.deepcopy(rows)
        apply_payments({}, rows)
        self.assertEqual(rows, snapshot)

    def test_empty_batch(self):
        ledger = {"old": Decimal("12.00")}
        self.assertEqual(apply_payments(ledger, []), Decimal("0"))
        self.assertEqual(ledger, {"old": Decimal("12.00")})

    def test_maximum_batch_size(self):
        ledger = {}
        rows = [payment(f"tx{i}", "999999.99") for i in range(10000)]
        self.assertEqual(apply_payments(ledger, rows), Decimal("9999999900.00"))
        self.assertEqual(len(ledger), 10000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
