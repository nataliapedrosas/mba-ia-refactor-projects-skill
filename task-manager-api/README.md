# task-manager-api

API de gerenciamento de tarefas em Python e Flask. A aplicação usa uma estrutura MVC com rotas, controllers, serviços e models separados.

## Arquitetura

- `app.py` cria a aplicação e registra as rotas.
- `config.py` centraliza configuração de ambiente.
- `routes/` declara URLs e métodos HTTP.
- `controllers/` valida requisições e monta respostas HTTP.
- `services/` reúne consultas, regras e operações de negócio.
- `models/` define entidades e relacionamentos SQLAlchemy.
- `middlewares/` implementa autenticação e autorização.
- `utils/` contém funções auxiliares.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

Configure as variáveis de ambiente antes de executar `seed.py`: `SEED_ADMIN_PASSWORD` e `SEED_USER_PASSWORD` devem ter pelo menos 12 caracteres. O seed apaga e recria os dados do banco configurado. Execute-o somente quando quiser reinicializar os dados de demonstração. Por padrão, a aplicação usa SQLite em `tasks.db` e inicia em `http://127.0.0.1:5000`.

## Segurança e configuração

Configure as variáveis listadas em `.env.example` no ambiente antes de iniciar a aplicação. O processo não carrega arquivos `.env` automaticamente. Em produção, defina `SECRET_KEY` com um valor aleatório forte e persistente; se não for definida, a aplicação gera uma chave temporária para desenvolvimento e tokens deixam de funcionar após reiniciar o processo. Também é possível configurar `DATABASE_URI`, `TOKEN_MAX_AGE_SECONDS`, `HOST`, `PORT` e `FLASK_DEBUG`.

`/`, `/health`, o login, `POST /users` (cadastro público) e a leitura de categorias não exigem autenticação. O cadastro sempre cria um usuário comum; valores `role` e `active` enviados pelo cliente são ignorados. O login retorna um token assinado, que deve ser enviado como `Authorization: Bearer <token>` nas demais operações protegidas de usuários e tarefas: leituras, atualizações e exclusões. Qualquer usuário autenticado pode consultar esses recursos; usuários só podem alterar os próprios dados e tarefas. Alterações de papel, exclusão de usuários, alterações em categorias e relatórios que expõem dados de usuários exigem uma conta `admin`.

As rotas protegidas respondem `401` sem token válido e `403` quando o token pertence a um usuário autenticado sem a autorização necessária. O token expira após `TOKEN_MAX_AGE_SECONDS` (padrão: 3600 segundos).

## Paginação

As listagens de tarefas, usuários, tarefas de um usuário e categorias aceitam `page` e `per_page`. `page` começa em 1; o padrão é 1. `per_page` tem padrão 100 e é limitado ao intervalo de 1 a 500. Valores não inteiros usam o padrão. As respostas continuam sendo arrays JSON, sem metadados de paginação.

No relatório `/reports/summary`, `overdue.count` informa o total de tarefas vencidas e `overdue.tasks` retorna no máximo 500 itens, ordenados por vencimento e ID.

As senhas são armazenadas com o gerador seguro do Werkzeug e devem ter pelo menos 12 caracteres. Contas existentes com hashes MD5 não são migradas automaticamente; precisam de redefinição de senha ou recriação. Credenciais SMTP são opcionais e devem ser fornecidas por `SMTP_USER` e `SMTP_PASSWORD`; sem elas, os envios ficam desativados.

O processo não carrega arquivos `.env` automaticamente. Em produção, defina uma `SECRET_KEY` forte e persistente; sem ela, a aplicação gera uma chave temporária e tokens deixam de funcionar após reiniciar o processo. A origem do CORS permanece irrestrita até que as origens permitidas sejam definidas para o ambiente.
