import importlib.util
import sys
from decimal import Decimal, localcontext
from pathlib import Path

base = Path(__file__).resolve().parent

print("Python:", sys.version.split()[0])

for model in ("model_a", "model_b"):
    spec = importlib.util.spec_from_file_location(
        model, base / model / "payments.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    for precision in (28, 4):
        with localcontext() as ctx:
            ctx.prec = precision
            ledger = {}
            rows = [
                {"transaction_id": "x", "amount": "123456.78"},
                {"transaction_id": "y", "amount": "0.01"},
            ]

            result = module.apply_payments(ledger, rows)
            print(model, "precision:", precision,
                  "total:", result,
                  "exact:", result == Decimal("123456.79"))
