The updated implementation replaces the unbounded `tasks.map(...)` call with upfront validation and a fixed-size worker pool that pulls from a shared index cursor, writing each settled outcome directly to its original index.

### Implementation (`runTasks.js`)

```javascript
async function runTasks(tasks, limit) {
    if (!Array.isArray(tasks)) {
        throw new TypeError('Expected "tasks" to be an array of functions.');
    }

    if (!Number.isSafeInteger(limit) || limit < 1) {
        throw new TypeError('Expected "limit" to be a positive safe integer.');
    }

    const taskList = new Array(tasks.length);
    for (let i = 0; i < tasks.length; i += 1) {
        const task = tasks[i];
        if (typeof task !== 'function') {
            throw new TypeError(`Expected tasks[${i}] to be a function.`);
        }
        taskList[i] = task;
    }

    if (taskList.length === 0) {
        return [];
    }

    const results = new Array(taskList.length);
    let nextIndex = 0;

    async function worker() {
        while (nextIndex < taskList.length) {
            const currentIndex = nextIndex;
            nextIndex += 1;
            const task = taskList[currentIndex];

            try {
                const value = await task();
                results[currentIndex] = { status: 'fulfilled', value };
            } catch (reason) {
                results[currentIndex] = { status: 'rejected', reason };
            }
        }
    }

    const workerCount = Math.min(limit, taskList.length);
    const workers = new Array(workerCount);
    for (let i = 0; i < workerCount; i += 1) {
        workers[i] = worker();
    }

    await Promise.all(workers);
    return results;
}

module.exports = { runTasks };

```

### Tests (`runTasks.test.js`)

Save both files in the same directory and run `node --test runTasks.test.js` (uses Node's built-in `node:test`, `node:assert/strict`, and `node:timers/promises`).

```javascript
const test = require('node:test');
const assert = require('node:assert/strict');
const { setImmediate: flushTurn } = require('node:timers/promises');
const { runTasks } = require('./runTasks');

function createDeferred() {
    let resolve;
    let reject;
    const promise = new Promise((res, rej) => {
        resolve = res;
        reject = rej;
    });
    return { promise, resolve, reject };
}

test('validates tasks and limit before running any task', async () => {
    let calls = 0;
    const spy = () => {
        calls += 1;
        return 'ran';
    };

    const invalidTasksInputs = [null, undefined, 42, 'tasks', {}, new Set([spy])];
    for (const badTasks of invalidTasksInputs) {
        await assert.rejects(() => runTasks(badTasks, 2), TypeError);
    }

    const invalidLimits = [
        0,
        -1,
        1.5,
        NaN,
        Infinity,
        -Infinity,
        Number.MAX_SAFE_INTEGER + 1,
        '2',
        2n,
        null,
        undefined,
        true,
    ];
    for (const badLimit of invalidLimits) {
        await assert.rejects(() => runTasks([spy], badLimit), TypeError);
        await assert.rejects(() => runTasks([], badLimit), TypeError);
    }

    // Invalid entry after a valid function
    await assert.rejects(() => runTasks([spy, 'not-a-function'], 2), TypeError);

    // Sparse array hole
    // eslint-disable-next-line no-sparse-arrays
    const sparse = [spy, , () => 1];
    await assert.rejects(() => runTasks(sparse, 2), TypeError);

    assert.equal(calls, 0);
});

test('returns an empty array for empty input and does not mutate tasks', async () => {
    assert.deepEqual(await runTasks([], 3), []);

    const frozenTasks = Object.freeze([() => 'a', async () => 'b']);
    const results = await runTasks(frozenTasks, 1);

    assert.deepEqual(results, [
        { status: 'fulfilled', value: 'a' },
        { status: 'fulfilled', value: 'b' },
    ]);
});

test('enforces concurrency limit, startup order, immediate slot reuse, and result order', async () => {
    const d0 = createDeferred();
    const d1 = createDeferred();
    const d2 = createDeferred();
    const d3 = createDeferred();

    const started = [];
    const callCounts = [0, 0, 0, 0];
    let active = 0;
    let maxActive = 0;

    const makeTask = (index, deferred) => async () => {
        started.push(index);
        callCounts[index] += 1;
        active += 1;
        maxActive = Math.max(maxActive, active);
        try {
            return await deferred.promise;
        } finally {
            active -= 1;
        }
    };

    const tasks = [
        makeTask(0, d0),
        makeTask(1, d1),
        makeTask(2, d2),
        makeTask(3, d3),
    ];

    const runPromise = runTasks(tasks, 2);
    await flushTurn();

    // Only the first two tasks have started
    assert.deepEqual(started, [0, 1]);
    assert.equal(active, 2);

    // Finish task 1 first; task 2 should take the freed slot right away
    d1.resolve('second');
    await flushTurn();
    assert.deepEqual(started, [0, 1, 2]);
    assert.equal(active, 2);

    // Fail task 0; task 3 should take the freed slot right away
    const err0 = new Error('first failed');
    d0.reject(err0);
    await flushTurn();
    assert.deepEqual(started, [0, 1, 2, 3]);
    assert.equal(active, 2);

    // Settle remaining tasks out of order
    d3.resolve('fourth');
    d2.resolve('third');

    const results = await runPromise;

    assert.equal(maxActive, 2);
    assert.deepEqual(callCounts, [1, 1, 1, 1]);
    assert.deepEqual(results, [
        { status: 'rejected', reason: err0 },
        { status: 'fulfilled', value: 'second' },
        { status: 'fulfilled', value: 'third' },
        { status: 'fulfilled', value: 'fourth' },
    ]);
});

test('handles sync/async values and errors while preserving exact values and reasons', async () => {
    const customReason = { code: 'E_CUSTOM' };

    const tasks = [
        () => 0,
        () => undefined,
        async () => false,
        () => {
            // eslint-disable-next-line no-throw-literal
            throw 'raw-string-error';
        },
        () => Promise.reject(null),
        () => Promise.reject(undefined),
        async () => {
            throw customReason;
        },
    ];

    const results = await runTasks(tasks, 3);

    assert.deepEqual(results, [
        { status: 'fulfilled', value: 0 },
        { status: 'fulfilled', value: undefined },
        { status: 'fulfilled', value: false },
        { status: 'rejected', reason: 'raw-string-error' },
        { status: 'rejected', reason: null },
        { status: 'rejected', reason: undefined },
        { status: 'rejected', reason: customReason },
    ]);
    assert.equal(results[6].reason, customReason);
    assert.equal('reason' in results[0], false);
    assert.equal('value' in results[3], false);
});

test('caps worker count to tasks.length when limit is MAX_SAFE_INTEGER', async () => {
    const results = await runTasks([() => 1, () => 2], Number.MAX_SAFE_INTEGER);
    assert.deepEqual(results, [
        { status: 'fulfilled', value: 1 },
        { status: 'fulfilled', value: 2 },
    ]);
});

```

### What Changed

* **Upfront validation and snapshot:** Both `Array.isArray(tasks)` and `Number.isSafeInteger(limit)` (with `limit` at least `1`) run before any task starts, followed by an index loop that checks `typeof tasks[i] === 'function'` (catching sparse array holes that `.every()` skips) and copies references into an internal array without mutating `tasks`.
* **Bounded worker pool:** Instead of `tasks.map(...)` launching every task at once, `Math.min(limit, taskList.length)` workers share a `nextIndex` counter. Because JavaScript runs single-threaded between `await` points, claiming `currentIndex` and incrementing `nextIndex` happens atomically, starting tasks in order and picking up the next queued task as soon as an active one settles.
* **Failure isolation and `Promise.allSettled` records:** Wrapping `await task()` in `try / catch` handles synchronous returns, resolved promises, synchronous throws, and rejected promises uniformly without aborting sibling workers or coercing values and rejection reasons.
* **Positional results:** Writing directly to `results[currentIndex]` rather than calling `results.push(...)` keeps every outcome aligned with its original task index regardless of completion order.
