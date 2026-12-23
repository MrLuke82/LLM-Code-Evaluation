Prima di mostrarti il codice ti segnalo un buco nei requisiti (un task che non si chiude mai), ma intanto scrivo implementazione e test e li eseguo.

Il tuo requisito non dice cosa succede se un task non si chiude mai: [Certo] occupa il suo posto per sempre e `runTasks` non restituisce nulla, e con `limit` task bloccati non ne partono altri. Se chiamano rete o database, metti un timeout **dentro ogni task**, meglio se annulla davvero l'operazione (per esempio con `AbortSignal.timeout()` su `fetch`). Non l'ho aggiunto perché cambierebbe il comportamento richiesto.

### `runTasks.js`

```javascript
async function runTasks(tasks, limit) {
    if (!Array.isArray(tasks)) {
        throw new TypeError('tasks must be an array');
    }
    if (!Number.isSafeInteger(limit) || limit <= 0) {
        throw new TypeError('limit must be a positive safe integer');
    }

    // Validate every entry before starting anything, and keep a private copy
    // so that later changes to the input array cannot affect this run.
    const queue = [];
    for (let i = 0; i < tasks.length; i++) {
        const task = tasks[i];
        if (typeof task !== 'function') {
            throw new TypeError(`tasks[${i}] must be a function`);
        }
        queue.push(task);
    }

    const results = new Array(queue.length);
    let next = 0;

    async function worker() {
        while (next < queue.length) {
            const index = next++;
            const task = queue[index];
            try {
                results[index] = { status: 'fulfilled', value: await task() };
            } catch (reason) {
                results[index] = { status: 'rejected', reason };
            }
        }
    }

    const workerCount = Math.min(limit, queue.length);
    await Promise.all(Array.from({ length: workerCount }, () => worker()));

    return results;
}

module.exports = { runTasks };
```

### `runTasks.test.js` (si lancia con `node --test`)

```javascript
const test = require('node:test');
const assert = require('node:assert/strict');
const { runTasks } = require('./runTasks');

function deferred() {
    let resolve, reject;
    const promise = new Promise((res, rej) => { resolve = res; reject = rej; });
    return { promise, resolve, reject };
}

// Lets all pending microtasks run.
const flush = () => new Promise(resolve => setImmediate(resolve));

test('starts in order, respects the limit, refills a free slot', async () => {
    const gates = Array.from({ length: 5 }, deferred);
    const started = [];
    const run = runTasks(gates.map((g, i) => () => {
        started.push(i);
        return g.promise;
    }), 2);

    await flush();
    assert.deepEqual(started, [0, 1]);

    gates[1].resolve('b');          // the second task finishes first
    await flush();
    assert.deepEqual(started, [0, 1, 2]);

    gates[0].reject('a');           // a failure also frees its slot
    await flush();
    assert.deepEqual(started, [0, 1, 2, 3]);

    gates[3].resolve('d');
    await flush();
    assert.deepEqual(started, [0, 1, 2, 3, 4]);

    gates[4].resolve('e');
    gates[2].resolve('c');
    assert.deepEqual(await run, [
        { status: 'rejected', reason: 'a' },
        { status: 'fulfilled', value: 'b' },
        { status: 'fulfilled', value: 'c' },
        { status: 'fulfilled', value: 'd' },
        { status: 'fulfilled', value: 'e' },
    ]);
});

test('handles all four outcomes and preserves identity', async () => {
    const value = { id: 1 };
    const error = new Error('sync');
    const reason = { code: 'ASYNC' };
    const results = await runTasks([
        () => value,
        () => Promise.resolve(undefined),
        () => { throw error; },
        () => Promise.reject(reason),
    ], 1);

    assert.deepEqual(results.map(r => r.status),
        ['fulfilled', 'fulfilled', 'rejected', 'rejected']);
    assert.equal(results[0].value, value);
    assert.deepEqual(results[1], { status: 'fulfilled', value: undefined });
    assert.equal(results[2].reason, error);
    assert.equal(results[3].reason, reason);
});

test('calls each task exactly once, even with a huge limit', async () => {
    const calls = [0, 0, 0];
    await runTasks(calls.map((_, i) => () => { calls[i]++; }),
        Number.MAX_SAFE_INTEGER);
    assert.deepEqual(calls, [1, 1, 1]);
});

test('empty input gives an empty result', async () => {
    assert.deepEqual(await runTasks([], 3), []);
});

test('rejects invalid arguments', async () => {
    for (const tasks of [undefined, null, {}, 'abc', new Set()]) {
        await assert.rejects(runTasks(tasks, 1), TypeError);
    }
    for (const limit of [undefined, null, 0, -1, 1.5, NaN, Infinity, '2',
        2n, Number.MAX_SAFE_INTEGER + 1]) {
        await assert.rejects(runTasks([], limit), TypeError);
    }
});

test('validates every entry before starting any task', async () => {
    let calls = 0;
    const task = () => { calls++; };
    const sparse = [task, , task];
    for (const tasks of [[task, 42], [task, null], sparse]) {
        await assert.rejects(runTasks(tasks, 1), TypeError);
    }
    assert.equal(calls, 0);
});

test('does not modify the input and ignores later mutations', async () => {
    let tasks;
    const first = () => { tasks.length = 0; return 1; };
    const second = () => 2;
    tasks = [first, second];
    const results = await runTasks(tasks, 1);
    assert.deepEqual(results.map(r => r.value), [1, 2]);

    const frozen = Object.freeze([second]);
    await runTasks(frozen, 1);
    assert.deepEqual(frozen, [second]);
});
```

[Certo] Con Node 22.24.0 passano tutti i 7 test.

### Cosa è cambiato
- **Limite:** [Certo] al massimo `limit` "worker" prendono il task successivo appena finiscono quello corrente, senza aspettare un intero blocco.
- **Ordine:** [Certo] ogni risultato va nella posizione del suo task (`results[index]`), invece di essere aggiunto con `push`.
- **Errori:** [Certo] ogni task ha il suo `try/catch`, quindi un errore sincrono o un rifiuto non interrompe gli altri.
- **Validazione:** [Certo] tutto viene controllato prima del primo avvio. Essendo la funzione `async`, il `TypeError` arriva come Promise rifiutata, non come eccezione sincrona: chi chiama deve usare `await` o `.catch()`.
- **Copia dell'array:** [Certo] se un task modifica l'array originale, l'esecuzione in corso non cambia.
