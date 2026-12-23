# LLM Code Evaluation

I'm Luca Amonti, an AI coding evaluator with a background in programming and IT operations.

I started this repository to show how I approach code evaluation. A convincing explanation doesn't necessarily mean a solution works. I want to see what the code does, how it responds to invalid data and which claims I can verify through testing.

## Case studies

| Project | Language | Results |
|---|---|---|
| [Payment Import](01-python-payment-import/) | Python | Both models passed 14 independent test methods |
| [Async Task Queue](02-javascript-async-queue/) | JavaScript | Both models passed 10 independent tests and scored 28/28 |

### Payment Import

The first case compares Claude Sonnet 5.6 and Gemini Carbon on a payment importer with problems involving duplicate transactions and partial updates.

[Read the full evaluation](01-python-payment-import/evaluation.md) or view the [test evidence](01-python-payment-import/evidence/).

### Async Task Queue

The second case examines two solutions to a task scheduling problem involving concurrency limits, result order and error isolation. Both models meet the task requirements. An additional diagnostic reveals a difference in how they copy the input array during validation.

[Read the full evaluation](02-javascript-async-queue/evaluation.md) or view the [test evidence](02-javascript-async-queue/evidence/).

The exercises are created for this portfolio with AI assistance. Model responses and local test results are included. No material from client projects is used.
