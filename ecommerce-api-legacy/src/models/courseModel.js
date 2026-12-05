const { get, all } = require('../database/sqlite');

class CourseModel {
    constructor(db) { this.db = db; }

    findActiveById(id) {
        return get(this.db, 'SELECT * FROM courses WHERE id = ? AND active = 1', [id]);
    }

    getFinancialReportRows() {
        return all(this.db, `
            SELECT c.id AS course_id, c.title AS course_title,
                   e.id AS enrollment_id, u.name AS student_name,
                   p.amount AS payment_amount, p.status AS payment_status
            FROM courses c
            LEFT JOIN enrollments e ON e.course_id = c.id
            LEFT JOIN users u ON u.id = e.user_id
            LEFT JOIN payments p ON p.id = (
                SELECT p2.id
                FROM payments p2
                WHERE p2.enrollment_id = e.id
                ORDER BY p2.id
                LIMIT 1
            )
            ORDER BY c.id, e.id
        `);
    }
}

module.exports = CourseModel;
