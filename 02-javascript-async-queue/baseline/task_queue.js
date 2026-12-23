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
