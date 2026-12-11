from database import get_db


def _public(row):
    return {key: row[key] for key in ("id", "nome", "email", "tipo", "criado_em")}


def listar(page, per_page):
    rows = get_db().execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios ORDER BY id LIMIT ? OFFSET ?",
        (per_page, (page - 1) * per_page),
    ).fetchall()
    return [_public(row) for row in rows]


def buscar_por_id(user_id):
    row = get_db().execute(
        "SELECT id, nome, email, tipo, criado_em FROM usuarios WHERE id = ?", (user_id,)
    ).fetchone()
    return _public(row) if row else None


def buscar_por_email(email):
    return get_db().execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()


def criar(nome, email, password_hash):
    cursor = get_db().execute(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, 'cliente')",
        (nome, email, password_hash),
    )
    get_db().commit()
    return cursor.lastrowid
