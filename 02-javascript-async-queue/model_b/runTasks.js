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