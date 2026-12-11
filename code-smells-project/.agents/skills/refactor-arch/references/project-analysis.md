# Análise de Projeto (Fase 1)

Este arquivo ensina como descobrir, **sem modificar nada**, qual é a stack do projeto, para que ele serve e como está organizado. O resultado é um resumo curto impresso ao final da Fase 1.

## 1. Mapear os arquivos

1. Liste os arquivos do projeto (a partir do diretório onde a skill foi chamada), **ignorando**: `.git`, `.claude`, `node_modules`, `venv`, `.venv`, `__pycache__`, `dist`, `build`, `reports`, arquivos `*.db` e `package-lock.json`.
2. Anote a quantidade de arquivos de código-fonte e o total aproximado de linhas (por exemplo, com `wc -l`).
3. Identifique arquivos de documentação e de execução: `README*`, `Dockerfile`, `docker-compose*`, `.env*`, `Makefile`, `*.http`.

## 2. Detectar a linguagem

Procure primeiro os arquivos de dependência e depois confirme pelas extensões.

| Arquivo encontrado | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, arquivos `*.py` | Python |
| `package.json`, arquivos `*.js` / `*.ts` | JavaScript / TypeScript (Node.js) |
| `pom.xml`, `build.gradle`, arquivos `*.java` | Java |
| `go.mod`, arquivos `*.go` | Go |
| `composer.json`, arquivos `*.php` | PHP |
| `Gemfile`, arquivos `*.rb` | Ruby |
| `*.csproj`, arquivos `*.cs` | C# |

Se houver mais de uma linguagem, considere como principal a que contém as rotas/endpoints.

## 3. Detectar o framework web

Leia as dependências (`requirements.txt`, `package.json`...) e confirme no código.

| Dependência | Sinal no código | Framework |
|---|---|---|
| `flask` | `Flask(__name__)`, `@app.route`, `Blueprint`, `add_url_rule` | Flask |
| `fastapi` | `FastAPI()`, `@app.get(...)`, `APIRouter` | FastAPI |
| `django` | `urls.py`, `views.py`, `settings.py` | Django |
| `express` | `express()`, `app.get(`, `app.post(`, `Router()` | Express |
| `fastify` | `fastify()`, `fastify.get(` | Fastify |
| `@nestjs/core` | `@Controller`, `@Get` | NestJS |

Se nenhuma opção bater, escreva o que encontrou e marque o framework como "não identificado".

## 4. Detectar o banco de dados e o acesso a dados

| Sinal | Banco / acesso |
|---|---|
| `sqlite3`, `sqlite:///`, `:memory:` | SQLite |
| `psycopg2`, `asyncpg`, `pg` | PostgreSQL |
| `pymysql`, `mysqlclient`, `mysql2` | MySQL |
| `pymongo`, `mongoose` | MongoDB |
| `flask_sqlalchemy`, `SQLAlchemy`, `db.Model` | ORM SQLAlchemy |
| `sequelize`, `typeorm`, `prisma` | ORM em Node |
| `cursor.execute(`, `db.run(`, `db.get(`, `db.all(`, `query(` | SQL escrito à mão (sem ORM) |

Registre também **onde** a conexão é criada (arquivo e linha) e se ela é global.

## 5. Identificar o domínio da aplicação

Leia nomes de tabelas, models, rotas e o README. Exemplos: `produtos/pedidos/usuarios` indicam e-commerce; `cursos/matrículas/pagamentos` indicam uma plataforma de cursos (LMS); `tasks/categories/users` indicam um gerenciador de tarefas. Descreva o domínio em uma frase.

## 6. Encontrar o ponto de entrada e como executar

- Python: `app.py`, `main.py`, `wsgi.py`. Node: campo `main` e `scripts.start` do `package.json`.
- Confirme no `README` o comando de execução e a porta (procure `app.run(`, `app.listen(`, `PORT`).
- Liste os **endpoints** (método + caminho): em Flask procure `@app.route`, `@bp.route`, `add_url_rule`; em Express, `app.get/post/put/delete` e `router.*`. Essa lista é usada na Fase 3 para validar que nada quebrou.

## 7. Mapear a arquitetura atual

Classifique cada arquivo de código em um papel:

| Papel | Sinais |
|---|---|
| Rotas / Views | define URLs e métodos HTTP (`@route`, `app.get`) |
| Controllers | recebe a requisição, valida a entrada e devolve a resposta (`jsonify`, `res.json`) |
| Models / Dados | define tabelas/entidades, executa SQL ou usa o ORM |
| Services | regra de negócio independente de HTTP |
| Config / Utils | configuração, helpers, constantes |
| Mistura | o mesmo arquivo cumpre 2 ou mais papéis acima |

Depois classifique o **nível de organização** do projeto:

- **Nível 1: desestruturado.** Poucos arquivos grandes; rotas, SQL e regras misturados; nenhuma pasta de camadas.
- **Nível 2: parcialmente organizado.** Existem pastas (`models/`, `routes/`, `services/`, `utils/`), mas as camadas vazam: as rotas fazem consultas e regras, e `services/` ou `utils/` ficam sem uso.
- **Nível 3: em camadas.** Cada camada cumpre o próprio papel, com poucos desvios.

Esse nível orienta a Fase 3: no nível 1 é preciso criar a estrutura; no nível 2 o foco é mover responsabilidades para o lugar certo, sem recriar tudo.

## 8. Formato do resumo (imprimir ao final da Fase 1)

```
================================
FASE 1: ANÁLISE DO PROJETO
================================
Linguagem:      <linguagem e versão, se achar>
Framework:      <nome e versão>
Banco de dados: <tipo e onde a conexão é criada>
Domínio:        <uma frase>
Arquivos:       <N> arquivos de código, ~<N> linhas
Endpoints:      <N> (<lista resumida>)
Entrada:        <arquivo> (porta <N>)
Arquitetura:    <descrição curta> | Nível de organização: <1, 2 ou 3>
Observações:    <pontos que chamaram atenção>
================================
```

## Regras

- Não altere nenhum arquivo na Fase 1.
- Se não tiver certeza de um item, escreva "não identificado" em vez de adivinhar.
- Baseie tudo no que foi lido no código, não no nome da pasta nem em suposições.