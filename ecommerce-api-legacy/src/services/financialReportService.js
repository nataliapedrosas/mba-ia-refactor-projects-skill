class FinancialReportService {
    constructor(courseModel) { this.courseModel = courseModel; }

    async getReport() {
        const rows = await this.courseModel.getFinancialReportRows();
        const report = new Map();

        for (const row of rows) {
            if (!report.has(row.course_id)) {
                report.set(row.course_id, { course: row.course_title, revenue: 0, students: [] });
            }
            if (row.enrollment_id === null) continue;

            const course = report.get(row.course_id);
            if (row.payment_status === 'PAID') course.revenue += row.payment_amount;
            course.students.push({
                student: row.student_name || 'Unknown',
                paid: row.payment_amount ?? 0,
            });
        }

        return Array.from(report.values());
    }
}

module.exports = FinancialReportService;
