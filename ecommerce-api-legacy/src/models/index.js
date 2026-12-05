const CourseModel = require('./courseModel');
const UserModel = require('./userModel');
const EnrollmentModel = require('./enrollmentModel');
const PaymentModel = require('./paymentModel');
const AuditLogModel = require('./auditLogModel');

function createModels(db) {
    return {
        courses: new CourseModel(db),
        users: new UserModel(db),
        enrollments: new EnrollmentModel(db),
        payments: new PaymentModel(db),
        auditLogs: new AuditLogModel(db),
    };
}

module.exports = { createModels };
