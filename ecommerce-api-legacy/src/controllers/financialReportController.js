class FinancialReportController {
    constructor(service) { this.service = service; }

    get = async (req, res, next) => {
        try {
            return res.json(await this.service.getReport());
        } catch (err) {
            return next(err);
        }
    };
}

module.exports = FinancialReportController;
