from database import get_db


def reset_database():
    connection = get_db()
    try:
        connection.execute("DELETE FROM itens_pedido")
        connection.execute("DELETE FROM pedidos")
        connection.execute("DELETE FROM produtos")
        connection.execute("DELETE FROM usuarios")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
