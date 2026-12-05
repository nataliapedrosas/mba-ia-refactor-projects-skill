class CheckoutController {
    constructor(service) { this.service = service; }

    create = async (req, res, next) => {
        const { usr: name, eml: email, pwd: password, c_id: courseId, card } = req.body || {};
        if (!name || !email || !courseId || !card || typeof card !== 'string') {
            return res.status(400).send('Bad Request');
        }

        try {
            const result = await this.service.checkout({ name, email, password, courseId, card });
            return res.status(200).json(result);
        } catch (err) {
            return next(err);
        }
    };
}

module.exports = CheckoutController;
