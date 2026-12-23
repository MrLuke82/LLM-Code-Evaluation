from decimal import Decimal

def apply_payments(ledger, rows):
    total = Decimal("0.00")

    for row in rows:
        transaction_id = row["transaction_id"]
        amount = Decimal(row["amount"])

        ledger[transaction_id] = amount
        total += amount

    return total
