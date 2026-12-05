const port = Number.parseInt(process.env.PORT || '3000', 10);

if (!Number.isInteger(port) || port < 1 || port > 65535) {
    throw new Error('PORT deve ser uma porta válida entre 1 e 65535');
}

module.exports = Object.freeze({
    port,
    adminToken: process.env.ADMIN_TOKEN || null,
});
