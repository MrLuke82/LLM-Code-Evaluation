const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const { runTasks } = require(path.resolve(process.env.TARGET));

const flush = () => new Promise(resolve => setImmediate(resolve));

const deferred = () => {
    let resolve, reject;
    const promise = new Promise((a, b) => {
        resolve = a;
        reject = b;
    });
    return { promise, resolve, reject };
};

const ok = value => ({ status: 'fulfilled', value });
const bad = reason => ({ status: 'rejected', reason });

test('empty queue', async () => {
    assert.deepEqual(await runTasks([], 1), []);
});

test('invalid task containers', async () => {
    for (const input of [null, undefined, {}, 'abc', 42, new Set()])
        await assert.rejects(async () => runTasks(input, 2), TypeError);
});

test('invalid limits before invocation', async () => {
    let calls = 0;
    for (const limit of [0, -1, 1.5, NaN, Infinity, -Infinity, '2', true, null, undefined, 2n, Number.MAX_SAFE_INTEGER + 1]) {
        await assert.rejects(async () => runTasks([() => ++calls], limit), TypeError);
        await assert.rejects(async () => runTasks([], limit), TypeError);
    }
    assert.equal(calls, 0);
});

test('invalid entries before invocation', async () => {
    let calls = 0;
    const spy = () => ++calls;
    for (const tasks of [[spy, null], [spy, 3], [spy, , spy]])
        await assert.rejects(async () => runTasks(tasks, 2), TypeError);
    assert.equal(calls, 0);
});

test('serial execution and positional records', async () => {
    const events = [];
    const tasks = [0, 1, 2].map(i => async () => {
        events.push(`start${i}`);
        await flush();
        events.push(`end${i}`);
        return i;
    });
    assert.deepEqual(await runTasks(tasks, 1), [ok(0), ok(1), ok(2)]);
    assert.deepEqual(events, ['start0', 'end0', 'start1', 'end1', 'start2', 'end2']);
});

test('slot reuse, start order and maximum active count', async () => {
    const gates = Array.from({ length: 5 }, deferred);
    const started = [];
    let active = 0, peak = 0;
    const tasks = gates.map((gate, i) => async () => {
        started.push(i);
        peak = Math.max(peak, ++active);
        try {
            return await gate.promise;
        } finally {
            active--;
        }
    });
    const run = runTasks(tasks, 2);
    const observed = run.then(value => ({ value }), error => ({ error }));
    try {
        await flush();
        assert.deepEqual(started, [0, 1]);
        gates[1].resolve(1);
        await flush();
        assert.deepEqual(started, [0, 1, 2]);
        gates[2].reject('failure');
        await flush();
        assert.deepEqual(started, [0, 1, 2, 3]);
        gates[3].resolve(3);
        await flush();
        assert.deepEqual(started, [0, 1, 2, 3, 4]);
    } finally {
        gates.forEach((gate, i) => gate.resolve(i));
        await observed;
    }
    assert.equal(peak, 2);
    assert.deepEqual(await run, [ok(0), ok(1), bad('failure'), ok(3), ok(4)]);
});

test('mixed outcomes and reference identity', async () => {
    const value = {}, reason = {}, error = new Error('sync');
    const results = await runTasks([
        () => value,
        () => { throw error; },
        () => Promise.reject(reason),
        () => Promise.resolve(false),
        () => undefined,
        () => Promise.reject(null),
        () => Promise.reject(undefined)
    ], 3);
    assert.deepEqual(results, [
        ok(value), bad(error), bad(reason), ok(false),
        ok(undefined), bad(null), bad(undefined)
    ]);
    assert.equal(results[0].value, value);
    assert.equal(results[1].reason, error);
    assert.equal(results[2].reason, reason);
});

test('maximum safe limit and duplicate function references', async () => {
    let calls = 0;
    const task = () => ++calls;
    assert.deepEqual(
        await runTasks([task, task, task], Number.MAX_SAFE_INTEGER),
        [ok(1), ok(2), ok(3)]
    );
    assert.equal(calls, 3);
});

test('frozen input remains unchanged', async () => {
    const a = () => 1, b = () => 2;
    const tasks = Object.freeze([a, b]);
    assert.deepEqual(await runTasks(tasks, 2), [ok(1), ok(2)]);
    assert.deepEqual(tasks, [a, b]);
});

test('thenable resolution and rejection', async () => {
    const reason = Symbol('reason');
    assert.deepEqual(await runTasks([
        () => ({ then: resolve => resolve(9) }),
        () => ({ then: (_, reject) => reject(reason) })
    ], 2), [ok(9), bad(reason)]);
});
