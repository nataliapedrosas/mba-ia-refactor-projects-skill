# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` por padrão. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Variáveis de ambiente

Copie `.env.example` e defina os valores no ambiente (o projeto não carrega `.env` automaticamente).

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | Chave da sessão Flask |
| `FLASK_DEBUG` | `1` para debug; padrão `0` |
| `HOST` | Host de bind; padrão `127.0.0.1` |
| `PORT` | Porta; padrão `5000` |
| `DATABASE_PATH` | Caminho do SQLite |
| `ADMIN_TOKEN` | Token exigido no header `X-Admin-Token` para `/admin/reset-db` e `/admin/query`. Sem valor, essas rotas recusam acesso. |
| `CORS_ORIGINS` | Origens permitidas (lista separada por vírgula) ou `*` |

Logins de exemplo (após o seed): `admin@loja.com` / `admin123`, `joao@email.com` / `123456`, `maria@email.com` / `senha123`.
