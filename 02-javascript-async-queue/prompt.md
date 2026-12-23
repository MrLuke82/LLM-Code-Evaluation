I have a JavaScript function that runs a list of asynchronous tasks. It works with small lists until I need to limit how many operations run at the same time. Right now it starts everything at once. The order of the results depends on which task finishes first and a single failure can stop the function from returning the other results. I'd like to fix this without adding any dependencies. The tasks argument must be an array of functions and limit must be a positive safe integer. Check both arguments and every array entry before starting any work. Invalid input should cause a TypeError. Each task must be called exactly once and tasks should start in their original order, with no more than limit running at any given time. Start the next task as soon as a slot becomes free. A task may return a value, resolve a promise, throw an error or reject a promise. Keep processing the remaining tasks even when one fails. I'd like the result to follow the same format as Promise.allSettled, with each entry in the same position as its original task. Preserve the values and rejection reasons without converting them. An empty array should produce an empty result. Don't modify the input array. Keep the function signature and CommonJS export below. Show me the corrected implementation and some tests using Node.js built-in modules. Briefly explain what you changed.

```javascript
async function runTasks(tasks, limit) {
    const results = [];

    await Promise.all(
        tasks.map(async task => {
            const result = await task();
            results.push(result);
        })
    );

    return results;
}

module.exports = { runTasks };
```
