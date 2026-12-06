import logging

from flask import request, jsonify, g
from datetime import datetime
from controllers.pagination import page_args
from middlewares.auth import require_auth
from services.task_service import (
    create_task_record,
    find_category,
    find_task,
    find_user,
    list_tasks,
    persist_task,
    remove_task,
    search_tasks as search_task_records,
    task_statistics,
)

logger = logging.getLogger(__name__)


@require_auth
def get_tasks():
    try:
        tasks = list_tasks(*page_args())
        result = []
        for t in tasks:
            task_data = {}
            task_data['id'] = t.id
            task_data['title'] = t.title
            task_data['description'] = t.description
            task_data['status'] = t.status
            task_data['priority'] = t.priority
            task_data['user_id'] = t.user_id
            task_data['category_id'] = t.category_id
            task_data['created_at'] = str(t.created_at)
            task_data['updated_at'] = str(t.updated_at)
            task_data['due_date'] = str(t.due_date) if t.due_date else None
            task_data['tags'] = t.tags.split(',') if t.tags else []

            task_data['overdue'] = t.is_overdue()
            task_data['user_name'] = t.user.name if t.user else None
            task_data['category_name'] = t.category.name if t.category else None

            result.append(task_data)

        return jsonify(result), 200
    except Exception:
        logger.exception('Erro ao listar tasks')
        return jsonify({'error': 'Erro interno'}), 500

@require_auth
def get_task(task_id):
    task = find_task(task_id)
    if task:
        data = task.to_dict()
        data['overdue'] = task.is_overdue()
        return jsonify(data), 200
    else:
        return jsonify({'error': 'Task não encontrada'}), 404

@require_auth
def create_task():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    title = data.get('title')
    if not title:
        return jsonify({'error': 'Título é obrigatório'}), 400
    if not isinstance(title, str):
        return jsonify({'error': 'Título inválido'}), 400

    if len(title) < 3:
        return jsonify({'error': 'Título muito curto'}), 400

    if len(title) > 200:
        return jsonify({'error': 'Título muito longo'}), 400

    description = data.get('description', '')
    status = data.get('status', 'pending')
    priority = data.get('priority', 3)
    try:
        priority = int(priority)
    except (TypeError, ValueError):
        return jsonify({'error': 'Prioridade inválida'}), 400
    user_id = data.get('user_id')
    category_id = data.get('category_id')
    due_date = data.get('due_date')
    tags = data.get('tags')

    if status not in ['pending', 'in_progress', 'done', 'cancelled']:
        return jsonify({'error': 'Status inválido'}), 400

    if priority < 1 or priority > 5:
        return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400

    if user_id:
        user = find_user(user_id)
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        if user_id != g.current_user.id and not g.current_user.is_admin():
            return jsonify({'error': 'Acesso negado'}), 403

    if category_id:
        cat = find_category(category_id)
        if not cat:
            return jsonify({'error': 'Categoria não encontrada'}), 404

    parsed_due_date = None
    if due_date:
        try:
            parsed_due_date = datetime.strptime(due_date, '%Y-%m-%d')
        except:
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400

    try:
        task = create_task_record(
            title=title,
            description=description,
            status=status,
            priority=priority,
            user_id=user_id or g.current_user.id,
            category_id=category_id,
            due_date=parsed_due_date,
            tags=','.join(tags) if isinstance(tags, list) else tags,
        )
        logger.info('Task criada: id=%s', task.id)
        return jsonify(task.to_dict()), 201
    except Exception:
        logger.exception('Erro ao criar task')
        return jsonify({'error': 'Erro ao criar task'}), 500

@require_auth
def update_task(task_id):
    task = find_task(task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404
    if task.user_id != g.current_user.id and not g.current_user.is_admin():
        return jsonify({'error': 'Acesso negado'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    if 'title' in data:
        if not isinstance(data['title'], str):
            return jsonify({'error': 'Título inválido'}), 400
        if len(data['title']) < 3:
            return jsonify({'error': 'Título muito curto'}), 400
        if len(data['title']) > 200:
            return jsonify({'error': 'Título muito longo'}), 400
        task.title = data['title']

    if 'description' in data:
        task.description = data['description']

    if 'status' in data:
        if data['status'] not in ['pending', 'in_progress', 'done', 'cancelled']:
            return jsonify({'error': 'Status inválido'}), 400
        task.status = data['status']

    if 'priority' in data:
        try:
            priority = int(data['priority'])
        except (TypeError, ValueError):
            return jsonify({'error': 'Prioridade inválida'}), 400
        if priority < 1 or priority > 5:
            return jsonify({'error': 'Prioridade deve ser entre 1 e 5'}), 400
        task.priority = priority

    if 'user_id' in data:
        if data['user_id'] != g.current_user.id and not g.current_user.is_admin():
            return jsonify({'error': 'Acesso negado'}), 403
        if data['user_id']:
            user = find_user(data['user_id'])
            if not user:
                return jsonify({'error': 'Usuário não encontrado'}), 404
        task.user_id = data['user_id']

    if 'category_id' in data:
        if data['category_id']:
            cat = find_category(data['category_id'])
            if not cat:
                return jsonify({'error': 'Categoria não encontrada'}), 404
        task.category_id = data['category_id']

    if 'due_date' in data:
        if data['due_date']:
            try:
                task.due_date = datetime.strptime(data['due_date'], '%Y-%m-%d')
            except:
                return jsonify({'error': 'Formato de data inválido'}), 400
        else:
            task.due_date = None

    if 'tags' in data:
        if type(data['tags']) == list:
            task.tags = ','.join(data['tags'])
        else:
            task.tags = data['tags']

    task.updated_at = datetime.utcnow()

    try:
        persist_task(task)
        logger.info('Task atualizada: id=%s', task.id)
        return jsonify(task.to_dict()), 200
    except Exception:
        logger.exception('Erro ao atualizar task')
        return jsonify({'error': 'Erro ao atualizar'}), 500

@require_auth
def delete_task(task_id):
    task = find_task(task_id)
    if not task:
        return jsonify({'error': 'Task não encontrada'}), 404
    if task.user_id != g.current_user.id and not g.current_user.is_admin():
        return jsonify({'error': 'Acesso negado'}), 403

    try:
        remove_task(task)
        logger.info('Task deletada: id=%s', task_id)
        return jsonify({'message': 'Task deletada com sucesso'}), 200
    except Exception:
        logger.exception('Erro ao excluir task')
        return jsonify({'error': 'Erro ao deletar'}), 500

@require_auth
def search_tasks():
    search_term = request.args.get('q', '')
    status = request.args.get('status', '')
    priority = request.args.get('priority', type=int)
    user_id = request.args.get('user_id', type=int)
    results = search_task_records(search_term, status, priority, user_id, *page_args())
    return jsonify([task.to_dict() for task in results]), 200

@require_auth
def task_stats():
    return jsonify(task_statistics()), 200
