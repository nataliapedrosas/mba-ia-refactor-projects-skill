from controllers import produtos


def register_product_routes(app):
    app.add_url_rule("/produtos", "listar_produtos", produtos.listar_produtos, methods=["GET"])
    app.add_url_rule("/produtos/busca", "buscar_produtos", produtos.buscar_produtos, methods=["GET"])
    app.add_url_rule("/produtos/<int:product_id>", "buscar_produto", produtos.buscar_produto, methods=["GET"])
    app.add_url_rule("/produtos", "criar_produto", produtos.criar_produto, methods=["POST"])
    app.add_url_rule("/produtos/<int:product_id>", "atualizar_produto", produtos.atualizar_produto, methods=["PUT"])
    app.add_url_rule("/produtos/<int:product_id>", "deletar_produto", produtos.deletar_produto, methods=["DELETE"])
