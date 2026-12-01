from database import get_db
from utils.pagination import offset
from utils.serializers import usuario_to_dict, usuario_login_to_dict


def get_todos(page, per_page):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM usuarios LIMIT ? OFFSET ?",
        (per_page, offset(page, per_page)),
    )
    return [usuario_to_dict(row) for row in cursor.fetchall()]


def get_por_id(usuario_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    row = cursor.fetchone()
    return usuario_to_dict(row) if row else None


def get_por_email(email):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
    return cursor.fetchone()


def criar(nome, email, senha_hash, tipo="cliente"):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        (nome, email, senha_hash, tipo),
    )
    db.commit()
    return cursor.lastrowid


def to_login_dict(row):
    return usuario_login_to_dict(row)
