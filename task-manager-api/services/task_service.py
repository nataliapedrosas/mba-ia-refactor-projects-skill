"""Task query operations shared by task controllers."""

from datetime import datetime

from sqlalchemy.orm import joinedload

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from services.pagination import paginate


def list_tasks(page, per_page):
    query = Task.query.options(joinedload(Task.user), joinedload(Task.category)).order_by(Task.id)
    return paginate(query, page, per_page)


def search_tasks(search_term, status, priority, user_id, page, per_page):
    query = Task.query
    if search_term:
        query = query.filter(
            db.or_(
                Task.title.like(f'%{search_term}%'),
                Task.description.like(f'%{search_term}%'),
            )
        )
    if status:
        query = query.filter(Task.status == status)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    if user_id is not None:
        query = query.filter(Task.user_id == user_id)
    return paginate(query.order_by(Task.id), page, per_page)


def find_task(task_id):
    return db.session.get(Task, task_id)


def find_user(user_id):
    return db.session.get(User, user_id)


def find_category(category_id):
    return db.session.get(Category, category_id)


def persist_task(task):
    try:
        db.session.add(task)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return task


def create_task_record(**fields):
    return persist_task(Task(**fields))


def remove_task(task):
    try:
        db.session.delete(task)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def task_statistics():
    counts = {
        status: Task.query.filter_by(status=status).count()
        for status in ('pending', 'in_progress', 'done', 'cancelled')
    }
    now = datetime.utcnow()
    overdue_count = Task.query.filter(
        Task.due_date < now,
        Task.status.notin_(('done', 'cancelled')),
    ).count()
    total = Task.query.count()
    return {
        'total': total,
        **counts,
        'overdue': overdue_count,
        'completion_rate': round((counts['done'] / total) * 100, 2) if total else 0,
    }
