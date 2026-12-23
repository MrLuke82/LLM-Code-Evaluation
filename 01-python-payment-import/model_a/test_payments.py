import unittest
from decimal import Decimal

from payments import apply_payments


def row(tid, amount):
    return {"transaction_id": tid, "amount": amount}


class ApplyPaymentsTests(unittest.TestCase):
    def test_duplicates_are_counted_once(self):
        ledger = {"old": Decimal("5.00")}
        rows = [row("old", "5"), row("new", "10.5"), row("new", "10.50")]
        original = [dict(r) for r in rows]

        self.assertEqual(apply_payments(ledger, rows), Decimal("10.50"))
        self.assertEqual(ledger, {"old": Decimal("5.00"), "new": Decimal("10.50")})
        self.assertEqual(rows, original)

    def test_ids_are_case_sensitive(self):
        ledger = {}
        total = apply_payments(ledger, [row("a", "1"), row("A", "2")])
        self.assertEqual(total, Decimal("3"))
        self.assertEqual(len(ledger), 2)

    def test_bad_batches_leave_ledger_untouched(self):
        bad_rows = [
            row("old", "6.00"),
            row("new", "2.00"),
            {"amount": "1"},
            {"transaction_id": "x"},
            None,
            row("", "1"),
            row(" x", "1"),
            row(123, "1"),
        ] + [
            row("x", a)
            for a in ["0", "0.00", "-1", "+1", "1.234", "1000000", "1e3",
                      "NaN", ".5", "1.", "1\n", "\u0661", 1, None]
        ]
        for bad in bad_rows:
            with self.subTest(bad=bad):
                ledger = {"old": Decimal("5.00")}
                with self.assertRaises(ValueError):
                    apply_payments(ledger, [row("new", "1.00"), bad])
                self.assertEqual(ledger, {"old": Decimal("5.00")})

    def test_maximum_amount_and_empty_batch(self):
        self.assertEqual(apply_payments({}, [row("m", "999999.99")]),
                         Decimal("999999.99"))
        self.assertEqual(apply_payments({}, []), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
