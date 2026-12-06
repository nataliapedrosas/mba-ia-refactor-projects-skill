import logging

from flask import request, jsonify, g
from models.user import User
import re

from controllers.pagination import page_args
from middlewares.auth import issue_token, require_admin, require_auth
from services.user_service import (
    delete_user as delete_user_record,
    find_user_by_email,
    get_user as get_user_record,
    get_user_tasks as list_user_tasks,
    list_users as list_user_records,
    save_user,
)

logger = logging.getLogger(__name__)


@require_auth
def get_users():
    users = list_user_records(*page_args())
    result = []
    for u in users:
        user_data = {
            'id': u.id,
            'name': u.name,
            'email': u.email,
            'role': u.role,
            'active': u.active,
            'created_at': str(u.created_at),
            'task_count': len(u.tasks)
        }
        result.append(user_data)
    return jsonify(result), 200

@require_auth
def get_user(user_id):
    user = get_user_record(user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    data = user.to_dict()

    tasks = list_user_tasks(user_id, *page_args())
    data['tasks'] = []
    for t in tasks:
        data['tasks'].append(t.to_dict())

    return jsonify(data), 200

def create_user():
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')

    if not isinstance(name, str) or not name.strip():
        return jsonify({'error': 'Nome é obrigatório'}), 400
    if not isinstance(email, str) or not email:
        return jsonify({'error': 'Email é obrigatório'}), 400
    if not isinstance(password, str) or not password:
        return jsonify({'error': 'Senha é obrigatória'}), 400

    if not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', email):
        return jsonify({'error': 'Email inválido'}), 400

    if len(password) < 12:
        return jsonify({'error': 'Senha deve ter no mínimo 12 caracteres'}), 400

    existing = find_user_by_email(email)
    if existing:
        return jsonify({'error': 'Email já cadastrado'}), 409

    user = User()
    user.name = name
    user.email = email
    user.set_password(password)
    user.role = 'user'

    try:
        save_user(user)
        response_data = user.to_dict()
        return jsonify(response_data), 201
    except Exception:
        logger.exception('Erro ao criar usuário')
        return jsonify({'error': 'Erro ao criar usuário'}), 500

@require_auth
def update_user(user_id):
    user = get_user_record(user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404
    if user.id != g.current_user.id and not g.current_user.is_admin():
        return jsonify({'error': 'Acesso negado'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    if 'name' in data:
        if not isinstance(data['name'], str) or not data['name'].strip():
            return jsonify({'error': 'Nome inválido'}), 400
        user.name = data['name']

    if 'email' in data:
        if not isinstance(data['email'], str) or not re.match(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$', data['email']):
            return jsonify({'error': 'Email inválido'}), 400

        existing = find_user_by_email(data['email'])
        if existing and existing.id != user_id:
            return jsonify({'error': 'Email já cadastrado'}), 409
        user.email = data['email']

    if 'password' in data:
        if not isinstance(data['password'], str):
            return jsonify({'error': 'Senha inválida'}), 400
        if len(data['password']) < 12:
            return jsonify({'error': 'Senha muito curta'}), 400
        user.set_password(data['password'])

    if 'role' in data:
        if not g.current_user.is_admin():
            return jsonify({'error': 'Acesso negado'}), 403
        if data['role'] not in ['user', 'admin', 'manager']:
            return jsonify({'error': 'Role inválido'}), 400
        user.role = data['role']

    if 'active' in data:
        if not g.current_user.is_admin():
            return jsonify({'error': 'Acesso negado'}), 403
        user.active = data['active']

    try:
        save_user(user)
        return jsonify(user.to_dict()), 200
    except Exception:
        logger.exception('Erro ao atualizar usuário')
        return jsonify({'error': 'Erro ao atualizar'}), 500

@require_admin
def delete_user(user_id):
    user = get_user_record(user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    try:
        delete_user_record(user)
        return jsonify({'message': 'Usuário deletado com sucesso'}), 200
    except Exception:
        logger.exception('Erro ao excluir usuário')
        return jsonify({'error': 'Erro ao deletar'}), 500

@require_auth
def get_user_tasks(user_id):
    user = get_user_record(user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    tasks = list_user_tasks(user_id, *page_args())
    result = []
    for t in tasks:
        task_data = {}
        task_data['id'] = t.id
        task_data['title'] = t.title
        task_data['description'] = t.description
        task_data['status'] = t.status
        task_data['priority'] = t.priority
        task_data['created_at'] = str(t.created_at)
        task_data['due_date'] = str(t.due_date) if t.due_date else None

        task_data['overdue'] = t.is_overdue()
        result.append(task_data)

    return jsonify(result), 200

def login():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    email = data.get('email')
    password = data.get('password')

    if not isinstance(email, str) or not isinstance(password, str) or not email or not password:
        return jsonify({'error': 'Email e senha são obrigatórios'}), 400

    user = find_user_by_email(email)
    if not user:
        return jsonify({'error': 'Credenciais inválidas'}), 401

    if not user.check_password(password):
        return jsonify({'error': 'Credenciais inválidas'}), 401

    if not user.active:
        return jsonify({'error': 'Usuário inativo'}), 403

    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': issue_token(user)
    }), 200
