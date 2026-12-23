const path = require('node:path');
const { runTasks } = require(path.resolve(process.env.TARGET));

async function main() {
    let calls = 0;
    const tasks = [() => 1, () => 2];

    Object.defineProperty(tasks, 0, {
        get() {
            tasks.length = 1;
            return () => {
                calls++;
                return 1;
            };
        }
    });

    try {
        const results = await runTasks(tasks, 1);
        console.log('Results:', results);
    } catch (error) {
        console.log('Error:', error);
    }

    console.log('Task calls:', calls);
    console.log('Final array length:', tasks.length);
}

main();
