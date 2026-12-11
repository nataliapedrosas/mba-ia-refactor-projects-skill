from werkzeug.security import check_password_hash, generate_password_hash

from models import usuarios as user_model
from utils.errors import ApiError


def listar(page, per_page):
    return user_model.listar(page, per_page)


def buscar_por_id(user_id):
    return user_model.buscar_por_id(user_id)


def criar(data):
    if not isinstance(data, dict):
        raise ApiError("Dados inválidos")
    name = data.get("nome", "")
    email = data.get("email", "")
    password = data.get("senha", "")
    if not all(isinstance(value, str) and value for value in (name, email, password)):
        raise ApiError("Nome, email e senha são obrigatórios")
    return user_model.criar(name, email, generate_password_hash(password))


def login(data):
    if not isinstance(data, dict):
        raise ApiError("Email e senha são obrigatórios")
    email = data.get("email", "")
    password = data.get("senha", "")
    if not email or not password:
        raise ApiError("Email e senha são obrigatórios")
    user = user_model.buscar_por_email(email)
    if user and check_password_hash(user["senha"], password):
        return {"id": user["id"], "nome": user["nome"], "email": user["email"], "tipo": user["tipo"]}
    return None
