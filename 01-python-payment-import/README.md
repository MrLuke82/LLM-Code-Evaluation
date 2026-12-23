# Python Payment Import

The original function can count a payment twice and modify the ledger before discovering an invalid transaction. Two language models received the same prompt and proposed their own corrections.

## Materials

- [Original prompt](prompt.md)
- [Original implementation](baseline/payments.py)
- [Claude Sonnet 5.6 response](model_a/response.md)
- [Gemini Carbon response](model_b/response.md)
- [Evaluation rubric](rubric.md)
- [Technical assessment](evaluation.md)
- [Execution logs](evidence/)

## Results

| Verification | Claude | Gemini |
|---|---:|---:|
| Independent test methods passed | 14/14 | 14/14 |
| Rubric criteria under default precision | 24/24 | 24/24 |
| Decimal precision diagnostic | Limitation found | Limitation found |

Both importers pass the main checks. The extra precision diagnostic shows that their totals can become incorrect when the Decimal context changes.

## Reproducing the checks

Python 3.14.4 was used for the recorded runs. The shared suite requires no external packages.

From this directory:

```bash
python3 -B independent_tests.py model_a
python3 -B independent_tests.py model_b
python3 -B diagnostic_decimal_context.py
```

The baseline can be tested using:

```bash
python3 -B independent_tests.py baseline
```

Failures in the baseline are intentional. They show that the suite detects defects in the original function.

Gemini's supplied test file assumes that `apply_payments` is in scope. To run it as a separate module without editing the source:

```bash
(
    cd model_b
    python3 -B - <<'PY'
import unittest
import test_payments
from payments import apply_payments

test_payments.apply_payments = apply_payments
suite = unittest.defaultTestLoader.loadTestsFromModule(test_payments)
result = unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(0 if result.wasSuccessful() else 1)
PY
)
```
