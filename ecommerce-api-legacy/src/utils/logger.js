function info(message) {
    console.info(JSON.stringify({ level: 'info', message, timestamp: new Date().toISOString() }));
}

function error(message) {
    console.error(JSON.stringify({ level: 'error', message, timestamp: new Date().toISOString() }));
}

module.exports = { info, error };
