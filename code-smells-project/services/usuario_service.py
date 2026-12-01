import logging
from werkzeug.security import generate_password_hash, check_password_hash
from models import usuario as usuario_model
from utils.errors import AppError

logger = logging.getLogger(__name__)


def listar(page, per_page):
    return usuario_model.get_todos(page, per_page)


def buscar_por_id(usuario_id):
    usuario = usuario_model.get_por_id(usuario_id)
    if not usuario:
        raise AppError("Usuário não encontrado", 404)
    return usuario


def criar(dados):
    if not dados:
        raise AppError("Dados inválidos")
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not nome or not email or not senha:
        raise AppError("Nome, email e senha são obrigatórios")
    usuario_id = usuario_model.criar(nome, email, generate_password_hash(senha), "cliente")
    logger.info("Usuário criado")
    return usuario_id


def login(dados):
    if not dados:
        raise AppError("Dados inválidos")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not email or not senha:
        raise AppError("Email e senha são obrigatórios")

    row = usuario_model.get_por_email(email)
    if not row or not check_password_hash(row["senha"], senha):
        logger.info("Login falhou")
        raise AppError("Email ou senha inválidos", 401, extra={"sucesso": False})

    logger.info("Login bem-sucedido")
    return usuario_model.to_login_dict(row)
