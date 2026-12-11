from database import get_db


def _serialize(row):
    return {key: row[key] for key in row.keys()}


def listar(page, per_page):
    rows = get_db().execute(
        "SELECT * FROM produtos ORDER BY id LIMIT ? OFFSET ?",
        (per_page, (page - 1) * per_page),
    ).fetchall()
    return [_serialize(row) for row in rows]


def buscar_por_id(product_id):
    row = get_db().execute("SELECT * FROM produtos WHERE id = ?", (product_id,)).fetchone()
    return _serialize(row) if row else None


def buscar(termo, categoria, preco_min, preco_max, page, per_page):
    clauses = []
    parameters = []
    if termo:
        clauses.append("(nome LIKE ? OR descricao LIKE ?)")
        parameters.extend((f"%{termo}%", f"%{termo}%"))
    if categoria:
        clauses.append("categoria = ?")
        parameters.append(categoria)
    if preco_min is not None:
        clauses.append("preco >= ?")
        parameters.append(preco_min)
    if preco_max is not None:
        clauses.append("preco <= ?")
        parameters.append(preco_max)
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    connection = get_db()
    total = connection.execute("SELECT COUNT(*) FROM produtos" + where, parameters).fetchone()[0]
    rows = connection.execute(
        "SELECT * FROM produtos" + where + " ORDER BY id LIMIT ? OFFSET ?",
        (*parameters, per_page, (page - 1) * per_page),
    ).fetchall()
    return [_serialize(row) for row in rows], total


def criar(nome, descricao, preco, estoque, categoria):
    cursor = get_db().execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    get_db().commit()
    return cursor.lastrowid


def atualizar(product_id, nome, descricao, preco, estoque, categoria):
    get_db().execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
        (nome, descricao, preco, estoque, categoria, product_id),
    )
    get_db().commit()


def deletar(product_id):
    get_db().execute("DELETE FROM produtos WHERE id = ?", (product_id,))
    get_db().commit()
