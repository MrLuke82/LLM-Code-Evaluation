# Evaluation: Python Payment Import

Author: Luca Amonti  
Date: December 23, 2026  
Environment: Python 3.14.4 on WSL

## Models

- Model A: Claude Sonnet 5.6
- Model B: Gemini Carbon (Thinking High)

## Test results

| Check | Model A | Model B |
|---|---|---|
| Independent test suite | 14/14 | 14/14 |
| Model supplied tests | 4/4 | Execution error |
| Model B tests with function binding | N/A | 4/4 |
| Decimal precision of 28 | Pass | Pass |
| Decimal precision of 4 | Fail | Fail |

The original implementation failed the independent suite with 30 assertion failures and 3 errors, including subtests. Both corrected versions passed all 14 test methods.

## Rubric assessment

| Criterion | A | B | Evidence |
|---|---|---|---|
| R01 | Pass | Pass | Function signature inspection |
| R02 | Pass | Pass | Implementation imports |
| R03 | Pass | Pass | test_invalid_ids |
| R04 | Pass | Pass | test_invalid_ids |
| R05 | Pass | Pass | test_invalid_ids |
| R06 | Pass | Pass | test_case_sensitive_ids |
| R07 | Pass | Pass | test_invalid_amounts |
| R08 | Pass | Pass | test_invalid_amounts and test_valid_amount_forms |
| R09 | Pass | Pass | test_amount_bounds |
| R10 | Pass | Pass | test_amount_bounds |
| R11 | Pass | Pass | test_missing_fields |
| R12 | Pass | Pass | test_missing_fields |
| R13 | Pass | Pass | test_replay_of_prior_payment |
| R14 | Pass | Pass | test_duplicate_within_batch |
| R15 | Pass | Pass | test_prior_conflict_rolls_back |
| R16 | Pass | Pass | test_batch_conflict_rolls_back |
| R17 | Pass | Pass | Ledger comparisons after rejected batches |
| R18 | Pass | Pass | test_exact_decimal_total |
| R19 | Pass | Pass | Decimal type assertion |
| R20 | Pass | Pass | test_exact_decimal_total and test_maximum_batch_size |
| R21 | Pass | Pass | test_input_rows_are_not_modified |
| R22 | Pass | Pass | Input comparisons after rejected batches |
| R23 | Pass | Pass | Model supplied test files |
| R24 | Pass | Pass | Written explanations |

Rubric result under the default Decimal context: 24/24 for both models.

## Model A

The `pending` dictionary holds new payments until the batch passes validation. Its use of `None` as a sentinel works here because every valid ledger entry contains a Decimal. The supplied unittest file ran successfully without any changes.

The answer mentions thread safety, which is worth knowing if the same dictionary is shared by multiple threads. The prompt doesn't require synchronization.

## Model B

The implementation checks the ledger and the staged payments separately. The logic is easy to follow and the shared test suite found no failure under normal conditions.

The first run of the supplied test file produced 17 NameError instances because `apply_payments` wasn't defined in its namespace. Binding the function from `payments.py` resolved the execution problem. All four test methods then passed without changing either source file. This is a test setup issue and not a defect in the payment import function.

## Shared limitation

Both implementations depend on the active Decimal context when adding amounts. With a precision of 28, the sum of 123456.78 and 0.01 is 123456.79. Reducing the precision to 4 changes the result to 123500.

It would be safer to perform the addition using integer cents or a suitable local Decimal context. Neither improvement was implemented or tested here.

The prompt doesn't specify a custom arithmetic context. This diagnostic is recorded separately from the main rubric result.

## Final preference

Model A has a small advantage in test reproducibility. Both implementations meet the criteria under the default Decimal context and the independent checks don't justify ranking one payment importer above the other on correctness alone.

## Method and scope

The first responses were collected separately. Source files and model replies were retained for comparison. The rubric was prepared after collecting the responses. Tests were run locally and the logs are available in the evidence directory.

AI assistance was used to prepare the case, verification suite and evaluation draft. The local execution results were collected by Luca Amonti.

