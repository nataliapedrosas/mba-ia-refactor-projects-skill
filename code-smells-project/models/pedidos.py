from database import get_db


def criar(usuario_id, total, itens):
    connection = get_db()
    try:
        cursor = connection.execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, 'pendente', ?)",
            (usuario_id, total),
        )
        pedido_id = cursor.lastrowid
        for item, produto in itens:
            connection.execute(
                "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                (pedido_id, produto["id"], item["quantidade"], produto["preco"]),
            )
            connection.execute(
                "UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                (item["quantidade"], produto["id"]),
            )
        connection.commit()
        return pedido_id
    except Exception:
        connection.rollback()
        raise


def _listar(where_clause="", params=(), page=1, per_page=100):
    connection = get_db()
    pedidos = connection.execute(
        "SELECT * FROM pedidos" + where_clause + " ORDER BY id LIMIT ? OFFSET ?",
        (*params, per_page, (page - 1) * per_page),
    ).fetchall()
    ids = [row["id"] for row in pedidos]
    items_by_order = {order_id: [] for order_id in ids}
    if ids:
        placeholders = ",".join("?" for _ in ids)
        items = connection.execute(
            "SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario, p.nome "
            "FROM itens_pedido ip LEFT JOIN produtos p ON p.id = ip.produto_id "
            f"WHERE ip.pedido_id IN ({placeholders}) ORDER BY ip.id",
            ids,
        ).fetchall()
        for item in items:
            items_by_order[item["pedido_id"]].append({
                "produto_id": item["produto_id"],
                "produto_nome": item["nome"] or "Desconhecido",
                "quantidade": item["quantidade"],
                "preco_unitario": item["preco_unitario"],
            })
    return [{
        "id": row["id"], "usuario_id": row["usuario_id"], "status": row["status"],
        "total": row["total"], "criado_em": row["criado_em"], "itens": items_by_order[row["id"]],
    } for row in pedidos]


def listar_todos(page=1, per_page=100):
    return _listar(page=page, per_page=per_page)


def listar_por_usuario(user_id, page=1, per_page=100):
    return _listar(" WHERE usuario_id = ?", (user_id,), page, per_page)


def atualizar_status(order_id, status):
    cursor = get_db().execute("UPDATE pedidos SET status = ? WHERE id = ?", (status, order_id))
    get_db().commit()
    return cursor.rowcount > 0


def resumo_vendas():
    connection = get_db()
    row = connection.execute(
        "SELECT COUNT(*) AS total, COALESCE(SUM(total), 0) AS faturamento FROM pedidos"
    ).fetchone()
    statuses = connection.execute(
        "SELECT status, COUNT(*) AS quantidade FROM pedidos GROUP BY status"
    ).fetchall()
    counts = {entry["status"]: entry["quantidade"] for entry in statuses}
    faturamento = row["faturamento"]
    total_pedidos = row["total"]
    desconto = 0
    if faturamento > 10000:
        desconto = faturamento * 0.1
    elif faturamento > 5000:
        desconto = faturamento * 0.05
    elif faturamento > 1000:
        desconto = faturamento * 0.02
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": counts.get("pendente", 0),
        "pedidos_aprovados": counts.get("aprovado", 0),
        "pedidos_cancelados": counts.get("cancelado", 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos else 0,
    }
