from database import get_db
from utils.pagination import offset
from utils.serializers import pedido_to_dict, item_pedido_to_dict


def _itens_por_pedidos(pedido_ids):
    if not pedido_ids:
        return {}
    db = get_db()
    cursor = db.cursor()
    placeholders = ",".join("?" * len(pedido_ids))
    cursor.execute(
        f"""
        SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario, p.nome AS produto_nome
        FROM itens_pedido ip
        LEFT JOIN produtos p ON p.id = ip.produto_id
        WHERE ip.pedido_id IN ({placeholders})
        """,
        pedido_ids,
    )
    agrupados = {}
    for row in cursor.fetchall():
        agrupados.setdefault(row["pedido_id"], []).append(item_pedido_to_dict(row))
    return agrupados


def _montar_pedidos(rows):
    itens = _itens_por_pedidos([row["id"] for row in rows])
    return [pedido_to_dict(row, itens.get(row["id"], [])) for row in rows]


def get_por_usuario(usuario_id, page, per_page):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM pedidos WHERE usuario_id = ? LIMIT ? OFFSET ?",
        (usuario_id, per_page, offset(page, per_page)),
    )
    return _montar_pedidos(cursor.fetchall())


def get_todos(page, per_page):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM pedidos LIMIT ? OFFSET ?",
        (per_page, offset(page, per_page)),
    )
    return _montar_pedidos(cursor.fetchall())


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE pedidos SET status = ? WHERE id = ?",
        (novo_status, pedido_id),
    )
    db.commit()
    return True


def criar_com_itens(usuario_id, itens):
    db = get_db()
    cursor = db.cursor()
    try:
        total = 0
        produtos = []
        for item in itens:
            cursor.execute("SELECT * FROM produtos WHERE id = ?", (item["produto_id"],))
            produto = cursor.fetchone()
            if produto is None:
                return {"erro": "Produto " + str(item["produto_id"]) + " não encontrado"}
            if produto["estoque"] < item["quantidade"]:
                return {"erro": "Estoque insuficiente para " + produto["nome"]}
            total = total + (produto["preco"] * item["quantidade"])
            produtos.append(produto)

        cursor.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, "pendente", total),
        )
        pedido_id = cursor.lastrowid

        for item, produto in zip(itens, produtos):
            cursor.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, item["produto_id"], item["quantidade"], produto["preco"]),
            )
            cursor.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], item["produto_id"]),
            )

        db.commit()
        return {"pedido_id": pedido_id, "total": total}
    except Exception:
        db.rollback()
        raise


def estatisticas_vendas():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT COUNT(*) FROM pedidos")
    total_pedidos = cursor.fetchone()[0]

    cursor.execute("SELECT SUM(total) FROM pedidos")
    faturamento = cursor.fetchone()[0]
    if faturamento is None:
        faturamento = 0

    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'pendente'")
    pendentes = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'aprovado'")
    aprovados = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM pedidos WHERE status = 'cancelado'")
    cancelados = cursor.fetchone()[0]

    return {
        "total_pedidos": total_pedidos,
        "faturamento": faturamento,
        "pendentes": pendentes,
        "aprovados": aprovados,
        "cancelados": cancelados,
    }
