const CheckoutController = require('./checkoutController');
const FinancialReportController = require('./financialReportController');
const UserController = require('./userController');

function createControllers(services) {
    return {
        checkout: new CheckoutController(services.checkout),
        financialReport: new FinancialReportController(services.financialReport),
        users: new UserController(services.users),
    };
}

module.exports = { createControllers };
