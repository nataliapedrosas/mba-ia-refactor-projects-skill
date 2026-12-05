const CheckoutService = require('./checkoutService');
const FinancialReportService = require('./financialReportService');
const UserService = require('./userService');

function createServices(models, db) {
    return {
        checkout: new CheckoutService(models, db),
        financialReport: new FinancialReportService(models.courses),
        users: new UserService(models, db),
    };
}

module.exports = { createServices };
