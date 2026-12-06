"""Category persistence operations."""

from database import db
from models.category import Category


def create_category_record(category):
    db.session.add(category)
    db.session.commit()
    return category


def update_category_record(category_id, data):
    if not isinstance(data, dict):
        return False
    category = db.session.get(Category, category_id)
    if category is None:
        return None
    for field in ('name', 'description', 'color'):
        if field in data:
            setattr(category, field, data[field])
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return category


def delete_category_record(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return False
    db.session.delete(category)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    return True
