I'm working on a small payment importer in Python. Sometimes the payment service sends the same transaction twice and my function counts it twice. There's another problem. If a batch contains an invalid payment, some transactions may have already been added to the ledger before the error occurs. I'd like to fix both issues. The ledger is a dictionary with transaction IDs as keys and Decimal amounts as values. IDs are case sensitive and can't be empty or have spaces at the beginning or end. Amounts come in as strings containing ASCII digits with an optional decimal point followed by one or two digits. They must be greater than zero and can't exceed 999999.99 USD. You can assume the ledger starts with valid data and each batch contains at most 10000 rows. If a transaction ID is already in the ledger or appears earlier in the same batch, skip the payment as long as the amounts match. A different amount for the same ID means the whole batch must be rejected. Missing fields or invalid values should cause a ValueError too. In either case, the ledger needs to remain exactly as it was before the function was called. On success, update the original dictionary and return a Decimal containing the total of the new payments only. Don't modify the input rows. Can you fix the function below using only the Python standard library? Keep its signature and show me a few tests with a brief explanation of the changes.

```python
from decimal import Decimal

def apply_payments(ledger, rows):
    total = Decimal("0.00")

    for row in rows:
        transaction_id = row["transaction_id"]
        amount = Decimal(row["amount"])

        ledger[transaction_id] = amount
        total += amount

    return total
```
