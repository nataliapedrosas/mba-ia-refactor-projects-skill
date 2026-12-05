const transactionQueues = new WeakMap();

function run(db, sql, params = []) {
    return new Promise((resolve, reject) => {
        db.run(sql, params, function onRun(err) {
            if (err) return reject(err);
            return resolve({ lastID: this.lastID, changes: this.changes });
        });
    });
}

function get(db, sql, params = []) {
    return new Promise((resolve, reject) => {
        db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
    });
}

function all(db, sql, params = []) {
    return new Promise((resolve, reject) => {
        db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
    });
}

function transaction(db, work) {
    const previous = transactionQueues.get(db) || Promise.resolve();
    const current = previous.catch(() => {}).then(() => runTransaction(db, work));
    transactionQueues.set(db, current.then(() => undefined, () => undefined));
    return current;
}

async function runTransaction(db, work) {
    await run(db, 'BEGIN IMMEDIATE');
    try {
        const result = await work();
        await run(db, 'COMMIT');
        return result;
    } catch (err) {
        try {
            await run(db, 'ROLLBACK');
        } catch (_) {
            // Preserve the original operation error.
        }
        throw err;
    }
}

module.exports = { run, get, all, transaction };
