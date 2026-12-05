const { run } = require('../database/sqlite');

class AuditLogModel {
    constructor(db) { this.db = db; }

    recordCheckout(courseId, userId) {
        return run(this.db, "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [
            `Checkout curso ${courseId} por ${userId}`,
        ]);
    }
}

module.exports = AuditLogModel;
