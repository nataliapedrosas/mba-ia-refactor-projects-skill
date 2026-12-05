const express = require('express');
const requireAdmin = require('../middlewares/requireAdmin');

function createRoutes(controllers) {
    const router = express.Router();
    router.post('/api/checkout', controllers.checkout.create);
    router.get('/api/admin/financial-report', requireAdmin, controllers.financialReport.get);
    router.delete('/api/users/:id', requireAdmin, controllers.users.remove);
    return router;
}

module.exports = createRoutes;
