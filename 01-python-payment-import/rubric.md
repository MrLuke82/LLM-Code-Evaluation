# Evaluation rubric

Each criterion receives Pass, Fail or Not verified.

| ID | Criterion |
|---|---|
| R01 | The response should retain the function signature `apply_payments(ledger, rows)`. |
| R02 | The response should use only Python standard library modules in the implementation. |
| R03 | The response should reject transaction IDs that aren't strings with `ValueError`. |
| R04 | The response should reject empty transaction IDs with `ValueError`. |
| R05 | The response should reject transaction IDs with leading or trailing spaces with `ValueError`. |
| R06 | The response should treat transaction IDs with different letter casing as distinct IDs. |
| R07 | The response should reject amounts that aren't strings with `ValueError`. |
| R08 | The response should reject amount strings that don't fully match `[0-9]+(?:\.[0-9]{1,2})?` with `ValueError`. |
| R09 | The response should reject amounts less than or equal to zero with `ValueError`. |
| R10 | The response should reject amounts greater than 999999.99 with `ValueError`. |
| R11 | The response should produce `ValueError` when a row lacks the `transaction_id` field. |
| R12 | The response should produce `ValueError` when a row lacks the `amount` field. |
| R13 | The response should skip a payment whose ID and numeric amount match a payment already recorded in the ledger. |
| R14 | The response should count repeated IDs with matching amounts within the same batch only once. |
| R15 | The response should reject a payment with `ValueError` if its ID matches a ledger entry with a different amount. |
| R16 | The response should reject a batch with `ValueError` when two payments share an ID and have different amounts. |
| R17 | The response should leave the ledger contents unchanged if any row in the batch is rejected. |
| R18 | The response should insert each accepted new transaction into the original ledger dictionary as a Decimal amount. |
| R19 | The response should return the payment total as a Decimal. |
| R20 | The response should calculate the sum of the newly accepted payment amounts without counting previously recorded payments. |
| R21 | The response should leave the input rows unchanged after a successful import. |
| R22 | The response should leave the input rows unchanged after a rejected batch. |
| R23 | The response should contain test cases for the corrected function. |
| R24 | The response should briefly explain the code changes. |
