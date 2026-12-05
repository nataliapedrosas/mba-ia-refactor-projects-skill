class UserController {
    constructor(service) { this.service = service; }

    remove = async (req, res, next) => {
        try {
            await this.service.deleteById(req.params.id);
            return res.send('Usuário excluído; matrículas e pagamentos relacionados também foram excluídos.');
        } catch (err) {
            return next(err);
        }
    };
}

module.exports = UserController;
