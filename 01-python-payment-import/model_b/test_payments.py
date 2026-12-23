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