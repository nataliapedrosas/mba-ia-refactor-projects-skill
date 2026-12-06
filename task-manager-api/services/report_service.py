"""Database-backed report calculations."""

from datetime import datetime, timedelta

from sqlalchemy import and_, case, func

from database import db
from models.category import Category
from models.task import Task
from models.user import User

MAX_OVERDUE_REPORT_ITEMS = 500


def summary_report():
    statuses = {
        status: Task.query.filter_by(status=status).count()
        for status in ('pending', 'in_progress', 'done', 'cancelled')
    }
    priorities = {
        f'p{priority}': Task.query.filter_by(priority=priority).count()
        for priority in range(1, 6)
    }
    now = datetime.utcnow()
    overdue_query = Task.query.filter(
        Task.due_date < now,
        Task.status.notin_(('done', 'cancelled')),
    )
    overdue_count = overdue_query.count()
    overdue_tasks = overdue_query.order_by(Task.due_date, Task.id).limit(
        MAX_OVERDUE_REPORT_ITEMS
    ).all()
    seven_days_ago = now - timedelta(days=7)
    task_counts = dict(
        db.session.query(Task.user_id, func.count(Task.id))
        .filter(Task.user_id.isnot(None))
        .group_by(Task.user_id)
        .all()
    )
    completed_counts = dict(
        db.session.query(Task.user_id, func.count(Task.id))
        .filter(Task.user_id.isnot(None), Task.status == 'done')
        .group_by(Task.user_id)
        .all()
    )
    user_productivity = []
    for user in User.query.order_by(User.id).all():
        total = task_counts.get(user.id, 0)
        completed = completed_counts.get(user.id, 0)
        user_productivity.append({
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': round(completed / total * 100, 2) if total else 0,
        })

    total_tasks = Task.query.count()
    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': total_tasks,
            'total_users': User.query.count(),
            'total_categories': Category.query.count(),
        },
        'tasks_by_status': statuses,
        'tasks_by_priority': {
            'critical': priorities['p1'],
            'high': priorities['p2'],
            'medium': priorities['p3'],
            'low': priorities['p4'],
            'minimal': priorities['p5'],
        },
        'overdue': {
            'count': overdue_count,
            'tasks': [
                {
                    'id': task.id,
                    'title': task.title,
                    'due_date': str(task.due_date),
                    'days_overdue': (now - task.due_date).days,
                }
                for task in overdue_tasks
            ],
        },
        'recent_activity': {
            'tasks_created_last_7_days': Task.query.filter(Task.created_at >= seven_days_ago).count(),
            'tasks_completed_last_7_days': Task.query.filter(
                Task.status == 'done', Task.updated_at >= seven_days_ago
            ).count(),
        },
        'user_productivity': user_productivity,
    }


def user_report(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return None

    now = datetime.utcnow()
    aggregates = db.session.query(
        func.count(Task.id),
        func.sum(case((Task.status == 'done', 1), else_=0)),
        func.sum(case((Task.status == 'pending', 1), else_=0)),
        func.sum(case((Task.status == 'in_progress', 1), else_=0)),
        func.sum(case((Task.status == 'cancelled', 1), else_=0)),
        func.sum(case((and_(
            Task.due_date < now,
            Task.status.notin_(('done', 'cancelled')),
        ), 1), else_=0)),
        func.sum(case((Task.priority <= 2, 1), else_=0)),
    ).filter(Task.user_id == user_id).one()
    total, done, pending, in_progress, cancelled, overdue, high_priority = (
        int(value or 0) for value in aggregates
    )
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': total,
            'done': done,
            'pending': pending,
            'in_progress': in_progress,
            'cancelled': cancelled,
            'overdue': overdue,
            'high_priority': high_priority,
            'completion_rate': round(done / total * 100, 2) if total else 0,
        },
    }


def categories_with_task_counts(page, per_page):
    from services.pagination import paginate

    categories = paginate(Category.query.order_by(Category.id), page, per_page)
    counts = dict(
        db.session.query(Task.category_id, func.count(Task.id))
        .filter(Task.category_id.isnot(None))
        .group_by(Task.category_id)
        .all()
    )
    return [(category, counts.get(category.id, 0)) for category in categories]
