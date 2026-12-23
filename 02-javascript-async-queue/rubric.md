# Evaluation Rubric

Each criterion is worth one point. Award a point only when the implementation or response satisfies the criterion. Use source inspection and test results as evidence.

## Input validation

- R01. The response should reject a non-array tasks argument with a TypeError.
- R02. The response should reject any limit that isn't a positive safe integer with a TypeError.
- R03. The response should reject an array containing a non-function entry with a TypeError.
- R04. The response should reject a sparse array containing an empty slot with a TypeError.
- R05. The response should complete input validation before invoking any task.

## Task execution

- R06. The response should keep the number of active tasks at or below limit.
- R07. The response should invoke each task entry exactly once.
- R08. The response should start tasks in their input order.
- R09. The response should start the next queued task when an execution slot becomes free without waiting for the other active tasks to finish.
- R10. The response should support tasks that produce synchronous values.
- R11. The response should support tasks that resolve promises.
- R12. The response should capture exceptions thrown synchronously by tasks.
- R13. The response should capture promise rejections.
- R14. The response should continue processing queued tasks after a task fails.

## Results and input integrity

- R15. The response should produce one result entry per task.
- R16. The response should place each result at its corresponding input index.
- R17. The response should represent successful outcomes using the Promise.allSettled fulfilled record format.
- R18. The response should represent failed outcomes using the Promise.allSettled rejected record format.
- R19. The response should preserve fulfillment values without conversion.
- R20. The response should preserve rejection reasons without conversion.
- R21. The response should produce an empty array for valid empty input.
- R22. The response should leave the input array unchanged.

## Implementation and supporting material

- R23. The response should retain the runTasks(tasks, limit) function signature.
- R24. The response should retain the CommonJS export.
- R25. The response should introduce no external dependencies.
- R26. The response should include tests for the corrected implementation.
- R27. The response should use Node.js built-in modules for testing.
- R28. The response should briefly explain the implementation changes.

## Scoring scope

Maximum score: 28 points.

The independent test suite provides a common functional check for both implementations. Source inspection covers requirements that aren't fully established by test output alone.

Additional diagnostic findings are documented separately. They don't reduce the score unless they establish a violation of a requirement in the original prompt.
