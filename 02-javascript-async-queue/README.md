# JavaScript Async Task Queue

This case compares two AI solutions to a JavaScript programming
task involving asynchronous execution with a concurrency limit.

The starting implementation contains bugs in task scheduling,
result ordering and error management.

## Evaluation results

| Implementation | Independent tests | Rubric score |
|---|---:|---:|
| Baseline | 2/10 | Not scored |
| Claude | 10/10 | 28/28 |
| Gemini | 10/10 | 28/28 |

Claude passed all seven of its own tests. Gemini passed all five.

Both solutions satisfy the original task requirements for
ordinary array inputs. An additional diagnostic exposed a
difference in how they copy an array that changes during
validation.

## Files

- [Prompt](prompt.md)
- [Baseline](baseline/)
- [Rubric](rubric.md)
- [Evaluation](evaluation.md)
- [Independent tests](independent_tests.js)
- [Array mutation diagnostic](diagnostic_array_mutation.js)
- [Execution evidence](evidence/)
- [Claude's response and code](model_a/)
- [Gemini's response and code](model_b/)

## Running the tests

From this directory:

    TARGET=baseline/task_queue.js node --test independent_tests.js
    TARGET=model_a/runTasks.js node --test independent_tests.js
    TARGET=model_b/runTasks.js node --test independent_tests.js

To run the tests supplied by each model:

    node --test model_a/runTasks.test.js
    node --test model_b/runTasks.test.js

To reproduce the array mutation diagnostic:

    TARGET=model_a/runTasks.js node diagnostic_array_mutation.js
    TARGET=model_b/runTasks.js node diagnostic_array_mutation.js

## Environment

Tested on Ubuntu (WSL) with Node.js v24.13.0 and npm 11.6.2.
No external dependencies are required.
