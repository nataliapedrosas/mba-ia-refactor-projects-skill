const crypto = require('node:crypto');
const config = require('../config');

function requireAdmin(req, res, next) {
    const supplied = req.get('X-Admin-Token');
    const expected = config.adminToken;
    if (!expected || !supplied) return res.status(401).send('Não autorizado');

    const suppliedBuffer = Buffer.from(supplied);
    const expectedBuffer = Buffer.from(expected);
    if (suppliedBuffer.length !== expectedBuffer.length || !crypto.timingSafeEqual(suppliedBuffer, expectedBuffer)) {
        return res.status(401).send('Não autorizado');
    }
    return next();
}

module.exports = requireAdmin;
