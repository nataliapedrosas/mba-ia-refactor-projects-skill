const { transaction } = require('../database/sqlite');
const { hashPassword } = require('../utils/password');

class CheckoutService {
    constructor(models, db) {
        this.models = models;
        this.db = db;
    }

    async checkout({ name, email, password, courseId, card }) {
        let course;
        try {
            course = await this.models.courses.findActiveById(courseId);
        } catch (_) {
            throw httpError(500, 'Erro DB');
        }
        if (!course) throw httpError(404, 'Curso não encontrado');

        const status = card.startsWith('4') ? 'PAID' : 'DENIED';
        if (status === 'DENIED') throw httpError(400, 'Pagamento recusado');

        try {
            return await transaction(this.db, async () => {
                let user = await this.models.users.findByEmail(email);
                if (!user) {
                    if (typeof password !== 'string' || !password) throw httpError(400, 'Bad Request');
                    let created;
                    try {
                        created = await this.models.users.create(name, email, hashPassword(password));
                    } catch (_) {
                        throw httpError(500, 'Erro ao criar usuário');
                    }
                    user = { id: created.lastID };
                }

                let enrollment;
                try {
                    enrollment = await this.models.enrollments.create(user.id, courseId);
                } catch (_) {
                    throw httpError(500, 'Erro Matrícula');
                }
                try {
                    await this.models.payments.create(enrollment.lastID, course.price, status);
                } catch (_) {
                    throw httpError(500, 'Erro Pagamento');
                }
                try {
                    await this.models.auditLogs.recordCheckout(courseId, user.id);
                } catch (_) {
                    throw httpError(500, 'Erro DB');
                }
                return { msg: 'Sucesso', enrollment_id: enrollment.lastID };
            });
        } catch (err) {
            if (err.status) throw err;
            throw httpError(500, 'Erro DB');
        }
    }
}

function httpError(status, message) {
    const err = new Error(message);
    err.status = status;
    err.safeResponse = true;
    return err;
}

module.exports = CheckoutService;
