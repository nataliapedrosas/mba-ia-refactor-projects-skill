"""HTTP controllers for reports and category management."""

import logging

from flask import jsonify, request

from controllers.pagination import page_args
from middlewares.auth import require_admin
from models.category import Category
from services import report_service
from services.category_service import create_category_record, delete_category_record, update_category_record
from database import db


logger = logging.getLogger(__name__)


@require_admin
def summary_report():
    return jsonify(report_service.summary_report()), 200


@require_admin
def user_report(user_id):
    report = report_service.user_report(user_id)
    if report is None:
        return jsonify({'error': 'Usuário não encontrado'}), 404
    return jsonify(report), 200


def get_categories():
    result = []
    for category, task_count in report_service.categories_with_task_counts(*page_args()):
        data = category.to_dict()
        data['task_count'] = task_count
        result.append(data)
    return jsonify(result), 200


@require_admin
def create_category():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400
    name = data.get('name')
    if not name:
        return jsonify({'error': 'Nome é obrigatório'}), 400

    category = Category(
        name=name,
        description=data.get('description', ''),
        color=data.get('color', '#000000'),
    )
    try:
        create_category_record(category)
        return jsonify(category.to_dict()), 201
    except Exception:
        db.session.rollback()
        logger.exception('Erro ao criar categoria')
        return jsonify({'error': 'Erro ao criar categoria'}), 500


@require_admin
def update_category(cat_id):
    try:
        category = update_category_record(cat_id, request.get_json(silent=True))
    except Exception:
        logger.exception('Erro ao atualizar categoria')
        return jsonify({'error': 'Erro ao atualizar'}), 500
    if category is None:
        return jsonify({'error': 'Categoria não encontrada'}), 404
    if category is False:
        return jsonify({'error': 'Dados inválidos'}), 400
    return jsonify(category.to_dict()), 200


@require_admin
def delete_category(cat_id):
    try:
        if not delete_category_record(cat_id):
            return jsonify({'error': 'Categoria não encontrada'}), 404
        return jsonify({'message': 'Categoria deletada'}), 200
    except Exception:
        db.session.rollback()
        logger.exception('Erro ao excluir categoria')
        return jsonify({'error': 'Erro ao deletar'}), 500
