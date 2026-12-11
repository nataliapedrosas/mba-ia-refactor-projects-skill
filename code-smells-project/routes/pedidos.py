from controllers import pedidos


def register_order_routes(app):
    app.add_url_rule("/pedidos", "criar_pedido", pedidos.criar_pedido, methods=["POST"])
    app.add_url_rule("/pedidos", "listar_todos_pedidos", pedidos.listar_todos_pedidos, methods=["GET"])
    app.add_url_rule("/pedidos/usuario/<int:user_id>", "listar_pedidos_usuario", pedidos.listar_pedidos_usuario, methods=["GET"])
    app.add_url_rule("/pedidos/<int:order_id>/status", "atualizar_status_pedido", pedidos.atualizar_status_pedido, methods=["PUT"])
    app.add_url_rule("/relatorios/vendas", "relatorio_vendas", pedidos.relatorio_vendas, methods=["GET"])
