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
