# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` por padrão. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo.

## Variáveis de ambiente

Defina estas variáveis no ambiente antes de iniciar a aplicação. O projeto não carrega arquivos `.env` automaticamente.

| Variável | Descrição |
|---|---|
| `SECRET_KEY` | Chave estável para sessões Flask; se omitida, uma chave temporária é gerada ao iniciar. |
| `FLASK_DEBUG` | Use `1` para habilitar debug; padrão `0`. |
| `HOST` | Endereço de bind; padrão `127.0.0.1`. |
| `PORT` | Porta HTTP; padrão `5000`. |
| `DATABASE_PATH` | Caminho do banco SQLite; padrão `loja.db`. |
| `ADMIN_TOKEN` | Token obrigatório no header `X-Admin-Token` para `POST /admin/reset-db`. Sem valor, a rota responde 401. |
| `CORS_ORIGINS` | Origens CORS permitidas separadas por vírgula. Sem valor, CORS fica desabilitado. |

O endpoint de execução de SQL arbitrário foi removido. As demais rotas de escrita mantêm o contrato sem autenticação.

Os logins de exemplo continuam disponíveis após o seed: `admin@loja.com` / `admin123`, `joao@email.com` / `123456` e `maria@email.com` / `senha123`.
