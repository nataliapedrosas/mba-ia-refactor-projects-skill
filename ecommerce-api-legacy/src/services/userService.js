const { transaction } = require('../database/sqlite');

class UserService {
    constructor(models, db) {
        this.models = models;
        this.db = db;
    }

    async deleteById(id) {
        return transaction(this.db, () => this.models.users.deleteById(id));
    }
}

module.exports = UserService;
