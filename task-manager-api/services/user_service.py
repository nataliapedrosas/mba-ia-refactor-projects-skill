"""User persistence operations used by HTTP controllers."""

from sqlalchemy.orm import selectinload

from database import db
from models.user import User
from models.task import Task
from services.pagination import paginate


def list_users(page, per_page):
    query = User.query.options(selectinload(User.tasks)).order_by(User.id)
    return paginate(query, page, per_page)


def get_user(user_id):
    return db.session.get(User, user_id)


def find_user_by_email(email):
    return User.query.filter_by(email=email).first()


def get_user_tasks(user_id, page, per_page):
    query = Task.query.filter_by(user_id=user_id).order_by(Task.id)
    return paginate(query, page, per_page)


def save_user(user):
    try:
        db.session.add(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return user


def delete_user(user):
    try:
        Task.query.filter_by(user_id=user.id).delete(synchronize_session=False)
        db.session.delete(user)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
