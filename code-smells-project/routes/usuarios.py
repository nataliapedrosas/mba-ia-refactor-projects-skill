from controllers import usuarios


def register_user_routes(app):
    app.add_url_rule("/usuarios", "listar_usuarios", usuarios.listar_usuarios, methods=["GET"])
    app.add_url_rule("/usuarios/<int:user_id>", "buscar_usuario", usuarios.buscar_usuario, methods=["GET"])
    app.add_url_rule("/usuarios", "criar_usuario", usuarios.criar_usuario, methods=["POST"])
    app.add_url_rule("/login", "login", usuarios.login, methods=["POST"])
