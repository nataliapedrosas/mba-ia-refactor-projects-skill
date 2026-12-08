# Playbook de Refatoração (Fase 3)

Cada padrão corresponde a um anti-pattern do catálogo (AP-xx). Aplique **apenas** os padrões dos achados confirmados pelo usuário, um por vez, mantendo o comportamento da API (veja as guidelines, seção "Escopo e preservação de comportamento"). Os exemplos mostram Python e Node.js; adapte à stack do projeto.

---

## PB-01: Consultas parametrizadas (resolve AP-01)

Nunca monte SQL juntando texto. Passe os valores como parâmetros. Nomes de tabela e coluna não podem ser parâmetros: use uma lista de valores permitidos.

Antes (Python):
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
```
Depois (Python):
```python
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
# a senha é verificada depois, comparando o hash (PB-03)
```

Consulta com filtros opcionais:
```python
query = "SELECT * FROM produtos WHERE 1=1"
params = []
if termo:
    query += " AND (nome LIKE ? OR descricao LIKE ?)"
    params += [f"%{termo}%", f"%{termo}%"]
if preco_min is not None:
    query += " AND preco >= ?"
    params.append(preco_min)
cursor.execute(query, params)
```

Antes (Node):
```javascript
db.get(`SELECT * FROM users WHERE email = '${email}'`, cb);
```
Depois (Node):
```javascript
db.get("SELECT * FROM users WHERE email = ?", [email], cb);
```

---

## PB-02: Configuração e segredos por variável de ambiente (resolve AP-02 e AP-09)

Antes (Python):
```python
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.run(host="0.0.0.0", port=5000, debug=True)
```
Depois (Python), em `config.py`:
```python
import os

SECRET_KEY = os.environ.get("SECRET_KEY", "troque-em-producao")
DEBUG = os.environ.get("FLASK_DEBUG", "0") == "1"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5000"))
DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
```
```python
# app.py
import config
app.config["SECRET_KEY"] = config.SECRET_KEY
app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
```

Antes (Node):
```javascript
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_123", port: 3000 };
```
Depois (Node), em `src/config/index.js`:
```javascript
module.exports = {
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY,
  port: Number(process.env.PORT) || 3000,
};
```

Regras: dê valores padrão **apenas de desenvolvimento** para a aplicação subir sem configuração; nunca copie segredos reais para o novo código; crie um arquivo `.env.example` listando os nomes das variáveis (sem valores reais). Restrinja o CORS às origens necessárias quando o projeto indicar quais são; se não indicar, registre como recomendação.

---

## PB-03: Hash de senha seguro (resolve AP-05)

Antes (Python):
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```
Depois (Python, sem dependência nova: o Werkzeug já vem com o Flask):
```python
from werkzeug.security import generate_password_hash, check_password_hash

def set_password(self, pwd):
    self.password = generate_password_hash(pwd)

def check_password(self, pwd):
    return check_password_hash(self.password, pwd)
```

Depois (Node, sem dependência nova, com `crypto`):
```javascript
const crypto = require("crypto");

function hashPassword(pwd) {
  const salt = crypto.randomBytes(16).toString("hex");
  const hash = crypto.scryptSync(pwd, salt, 64).toString("hex");
  return `${salt}:${hash}`;
}

function verifyPassword(pwd, stored) {
  const [salt, hash] = stored.split(":");
  const test = crypto.scryptSync(pwd, salt, 64);
  return crypto.timingSafeEqual(Buffer.from(hash, "hex"), test);
}
```

Regras: remova senhas padrão ("123456"); atualize os dados de exemplo (seed) para gravar senhas já com hash, assim os logins de exemplo continuam funcionando.

---

## PB-04: Serialização segura e reutilizável (resolve AP-04 e AP-24)

Antes:
```python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password, "role": self.role}
```
Depois:
```python
def to_dict(self):
    # campos sensíveis (senha, hash) nunca saem na resposta
    return {"id": self.id, "email": self.email, "role": self.role}
```
Reutilize esse método (ou uma função serializadora) em todas as rotas, em vez de montar o dicionário campo a campo em cada função.

Antes (endpoint de saúde):
```python
return jsonify({"status": "ok", "secret_key": "...", "debug": True, "db_path": "loja.db"})
```
Depois:
```python
return jsonify({"status": "ok", "database": "connected"})
```

Node:
```javascript
const toPublicUser = ({ pass, ...safe }) => safe; // remove o campo da senha
```
Nunca registre em log número de cartão, senha ou chaves.

---

## PB-05: Separar em camadas (Route, Controller, Service, Model) (resolve AP-06, AP-07, AP-10 e AP-24)

Antes (tudo na rota):
```python
@app.route("/pedidos", methods=["POST"])
def criar_pedido():
    dados = request.get_json()
    cursor.execute("SELECT * FROM produtos WHERE id = " + str(item["produto_id"]))  # SQL na rota
    total = produto["preco"] * item["quantidade"]                                    # regra na rota
    print("ENVIANDO EMAIL ...")                                                     # efeito colateral na rota
    return jsonify(...), 201
```
Depois:
```python
# routes/pedido_routes.py        -> só liga URL e controller
pedido_bp.add_url_rule("/pedidos", view_func=pedido_controller.criar, methods=["POST"])

# controllers/pedido_controller.py -> só HTTP
def criar():
    dados = request.get_json()
    resultado = pedido_service.criar_pedido(dados["usuario_id"], dados["itens"])
    return jsonify(resultado), 201

# services/pedido_service.py       -> só regra de negócio
def criar_pedido(usuario_id, itens):
    total = calcular_total(itens)
    return pedido_model.inserir(usuario_id, itens, total)

# models/pedido_model.py           -> só acesso a dados (SQL parametrizado, PB-01)
```

God Class em Node (`AppManager` que cria banco, rotas e regras): divida em `database/` (conexão e tabelas), `models/` (consultas), `services/` (regras, ex.: `checkoutService`), `controllers/` (recebe `req`, chama o service e responde) e `routes/` (liga URL e controller).

Estado global (AP-10): troque a variável global de conexão ou cache por um módulo `database` que exporte uma função `get_db()` (ou um objeto único criado uma vez e importado), sem `global` solto e sem variáveis soltas que mudam. Cache sem limite deve ser removido ou limitado.

---

## PB-06: Autenticação e autorização nas rotas sensíveis (resolve AP-03 e AP-08)

Proteja os endpoints **administrativos ou destrutivos** (reset de banco, exclusão, relatórios financeiros) com um token de administrador vindo de variável de ambiente. Se `ADMIN_TOKEN` não estiver definido, a rota nega o acesso (seguro por padrão).

**Exceção: endpoints que executam SQL ou comandos arbitrários vindos da requisição (ex.: `/admin/query`) NÃO devem ser protegidos com token. Devem ser ELIMINADOS.** Proteger não resolve, porque quem tiver o token (ou conseguir vazá-lo) continua podendo rodar qualquer SQL no banco. Remova por inteiro:
1. a rota e o controller que recebem o SQL;
2. a função que o executa (ex.: `executar_sql` em `database.py`), se nada mais a usa;
3. toda referência a ela (imports, README, documentação, testes).
Se houver uma necessidade real por trás do endpoint, registre como recomendação futura criar endpoints específicos com consultas parametrizadas, mas não mantenha o endpoint genérico.

Python:
```python
import os
from functools import wraps
from flask import request, jsonify

def require_admin(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        expected = os.environ.get("ADMIN_TOKEN")
        if not expected or request.headers.get("X-Admin-Token") != expected:
            return jsonify({"erro": "Não autorizado"}), 401
        return f(*args, **kwargs)
    return wrapper

@app.route("/admin/reset-db", methods=["POST"])
@require_admin
def reset_database():
    ...
```

Node:
```javascript
function requireAdmin(req, res, next) {
  const expected = process.env.ADMIN_TOKEN;
  if (!expected || req.get("X-Admin-Token") !== expected) {
    return res.status(401).json({ error: "Não autorizado" });
  }
  next();
}
router.delete("/api/users/:id", requireAdmin, userController.remove);
```

Escalada de privilégio (AP-08): no cadastro público, **ignore** o `role`/`is_admin` enviado e use o valor padrão; alterar papel só em rota protegida por `require_admin`.
```python
role = "user"  # antes: role = data.get("role", "user")
```

Token de login falso (`'fake-jwt-token-' + id`): se o projeto já tem uma biblioteca de assinatura disponível (por exemplo `itsdangerous`, que vem com o Flask), gere um token assinado com ela. Se exigir dependência nova, registre como recomendação futura.

Exigir login em **todas** as rotas muda o contrato da API: registre como recomendação, não aplique automaticamente.

---

## PB-07: Eliminar consultas N+1 (resolve AP-11)

Antes (ORM):
```python
for t in tasks:
    user = User.query.get(t.user_id)          # 1 consulta por tarefa
    cat = Category.query.get(t.category_id)   # mais 1 por tarefa
```
Depois (ORM, carregamento antecipado):
```python
from sqlalchemy.orm import joinedload
tasks = Task.query.options(joinedload(Task.user), joinedload(Task.category)).all()
for t in tasks:
    user_name = t.user.name if t.user else None
```

Antes (SQL à mão):
```python
for pedido in pedidos:
    cursor.execute("SELECT * FROM itens_pedido WHERE pedido_id = ?", (pedido["id"],))
```
Depois (uma consulta com JOIN, agrupando no código):
```python
cursor.execute("""
    SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario, pr.nome
    FROM itens_pedido ip JOIN produtos pr ON pr.id = ip.produto_id
""")
itens_por_pedido = {}
for row in cursor.fetchall():
    itens_por_pedido.setdefault(row["pedido_id"], []).append(dict(row))
```

Contagens por registro: use `GROUP BY` com `COUNT(*)` em uma única consulta.

---

## PB-08: Transações, rollback e integridade (resolve AP-12 e AP-17)

Valide tudo **antes** de gravar; grave tudo junto e desfaça se algo falhar.

Antes:
```python
cursor.execute("INSERT INTO pedidos ...")
cursor.execute("INSERT INTO itens_pedido ...")
cursor.execute("UPDATE produtos SET estoque = ...")
db.commit()   # se algo falhar no meio, o banco fica pela metade
```
Depois:
```python
try:
    cursor.execute("INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
                   (usuario_id, "pendente", total))
    pedido_id = cursor.lastrowid
    for item in itens:
        cursor.execute("INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
                       (pedido_id, item["produto_id"], item["quantidade"], item["preco"]))
        cursor.execute("UPDATE produtos SET estoque = estoque - ? WHERE id = ?",
                       (item["quantidade"], item["produto_id"]))
    db.commit()
except Exception:
    db.rollback()
    raise
```
Valide também a quantidade (`quantidade > 0`) antes de gravar, e crie usuário e matrícula **depois** de confirmar o pagamento.

Node (sqlite3 com `dbRun` do PB-11):
```javascript
await dbRun("BEGIN");
try {
  /* inserts e updates */
  await dbRun("COMMIT");
} catch (err) {
  await dbRun("ROLLBACK");
  throw err;
}
```

Integridade ao excluir o registro pai: apague (ou cancele) os filhos na mesma transação.
```python
cursor.execute("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", (user_id,))
cursor.execute("DELETE FROM enrollments WHERE user_id = ?", (user_id,))
cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
db.commit()
```
Se uma ação promete efeito (por exemplo, "cancelado: devolver estoque"), faça o efeito de verdade, dentro da mesma transação.

---

## PB-09: Tratamento de erros centralizado (resolve AP-14)

Antes:
```python
try:
    ...
except Exception as e:
    return jsonify({"erro": str(e)}), 500   # vaza detalhes internos
```
```python
except:          # engole qualquer erro
    return jsonify({"error": "Erro interno"}), 500
```
Depois (Flask):
```python
import logging
logger = logging.getLogger(__name__)

class AppError(Exception):
    def __init__(self, message, status=400):
        self.message, self.status = message, status

@app.errorhandler(AppError)
def handle_app_error(e):
    return jsonify({"erro": e.message}), e.status

@app.errorhandler(Exception)
def handle_unexpected(e):
    logger.exception("Erro inesperado")
    return jsonify({"erro": "Erro interno do servidor"}), 500
```
Depois (Express):
```javascript
app.use((err, req, res, next) => {
  logger.error("Erro inesperado", { message: err.message });
  res.status(err.status || 500).json({ error: err.status ? err.message : "Erro interno do servidor" });
});
```
Regras: capture exceções específicas (`ValueError`, `KeyError`) quando souber tratar; valide tipo e nulo da entrada antes de usá-la (resposta 400, nunca 500); sempre verifique o `err` nos callbacks; mantenha o formato de erro que a API já usa e deixe todos os erros no mesmo padrão.

---

## PB-10: Constantes nomeadas e regras em um só lugar (resolve AP-13, AP-20 e AP-21)

Antes (números soltos):
```python
if faturamento > 10000:
    desconto = faturamento * 0.1
elif faturamento > 5000:
    desconto = faturamento * 0.05
elif faturamento > 1000:
    desconto = faturamento * 0.02
```
Depois:
```python
FAIXAS_DESCONTO = [(10000, 0.10), (5000, 0.05), (1000, 0.02)]

def calcular_desconto(faturamento):
    for limite, taxa in FAIXAS_DESCONTO:
        if faturamento > limite:
            return faturamento * taxa
    return 0
```

Regra copiada em vários lugares (AP-13): use a única implementação. Se já existe (por exemplo `Task.is_overdue()` no model), **passe a usá-la** nas rotas em vez de copiar os `if` aninhados.
```python
# antes: 4 níveis de if repetidos em cada rota
task_data["overdue"] = t.is_overdue()
```

Listas e textos repetidos:
```python
STATUS_VALIDOS = ("pending", "in_progress", "done", "cancelled")   # definido uma vez, importado onde precisar
```
```javascript
const PAYMENT_STATUS = Object.freeze({ PAID: "PAID", DENIED: "DENIED" });
```

Nomes: renomeie variáveis curtas para o que representam (`u` -> `userName`, `cc` -> `cardNumber`). Se o nome vem de um campo da API (`usr`, `eml`), **mantenha o campo externo** para não quebrar quem consome a API, e use o nome claro dentro do código.

---

## PB-11: Callbacks para async/await (resolve AP-16)

Antes:
```javascript
db.get("SELECT * FROM courses WHERE id = ?", [id], (err, course) => {
  db.get("SELECT id FROM users WHERE email = ?", [email], (err, user) => {
    db.run("INSERT INTO enrollments ...", [userId, id], function (err) { /* mais níveis */ });
  });
});
```
Depois (funções auxiliares que devolvem Promise):
```javascript
const dbGet = (sql, params = []) => new Promise((resolve, reject) =>
  db.get(sql, params, (err, row) => (err ? reject(err) : resolve(row))));
const dbAll = (sql, params = []) => new Promise((resolve, reject) =>
  db.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows))));
const dbRun = (sql, params = []) => new Promise((resolve, reject) =>
  db.run(sql, params, function (err) { err ? reject(err) : resolve(this); }));

async function checkout(req, res, next) {
  try {
    const course = await dbGet("SELECT * FROM courses WHERE id = ? AND active = 1", [courseId]);
    if (!course) return res.status(404).json({ error: "Curso não encontrado" });
    const user = await dbGet("SELECT id FROM users WHERE email = ?", [email]);
    // ...
  } catch (err) {
    next(err);
  }
}
```
Contadores manuais como `pending--` somem: use `await` em sequência ou `Promise.all` quando as consultas forem independentes, ou, melhor ainda, uma única consulta com JOIN (PB-07).

---

## PB-12: Paginação sem quebrar o contrato (resolve AP-15)

Antes:
```python
tasks = Task.query.all()
```
Depois:
```python
page = request.args.get("page", 1, type=int)
per_page = min(request.args.get("per_page", 100, type=int), 500)
tasks = Task.query.paginate(page=page, per_page=per_page, error_out=False).items
```
SQL à mão:
```python
cursor.execute("SELECT * FROM produtos LIMIT ? OFFSET ?", (per_page, (page - 1) * per_page))
```
Regras: mantenha o formato atual da resposta (uma lista continua sendo uma lista); os parâmetros `page` e `per_page` são opcionais; escolha um padrão alto o bastante para não alterar o resultado dos dados de exemplo.

---

## PB-13: Logging no lugar de print (resolve AP-22)

Antes:
```python
print("ERRO ao criar produto: " + str(e))
```
Depois (Python):
```python
import logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

logger.info("Produto criado: id=%s", produto_id)
logger.exception("Erro ao criar produto")
```
Depois (Node, sem dependência nova), em `src/utils/logger.js`:
```javascript
const log = (level, msg, meta = {}) =>
  console.log(JSON.stringify({ level, msg, ...meta, ts: new Date().toISOString() }));
module.exports = {
  info: (msg, meta) => log("info", msg, meta),
  error: (msg, meta) => log("error", msg, meta),
};
```
Nunca registre dados sensíveis (senha, cartão, chaves, e-mail completo quando não for necessário).

---

## PB-14: Substituir APIs obsoletas (resolve AP-19)

```python
# SQLAlchemy 2.x
user = User.query.get(user_id)            # antes
user = db.session.get(User, user_id)      # depois

# datetime.utcnow() (obsoleto no Python 3.12)
datetime.utcnow()                          # antes
```
Atenção: `datetime.now(timezone.utc)` devolve data **com fuso**, e o banco guarda datas **sem fuso**; comparar as duas causa `TypeError`. Para manter o comportamento, crie um auxiliar único em `utils/`:
```python
from datetime import datetime, timezone

def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)   # mesmo valor, sem fuso
```
e use `default=utcnow` nas colunas e `utcnow()` nas comparações.

```javascript
const b = new Buffer(data);       // antes
const b = Buffer.from(data);      // depois
```
Consulte a tabela "APIs obsoletas" do catálogo para os demais casos.

---

## PB-15: Limpeza de código morto, imports e dependências (resolve AP-18 e AP-23)

1. Para cada função, classe, constante ou import suspeito, **busque o nome no projeto todo**. Se não houver nenhuma referência, ele é candidato à remoção.
2. Se o código "morto" contém a versão correta de uma regra (por exemplo `Task.is_overdue()` ou validações em `helpers.py`), **passe a usá-lo** (PB-10) em vez de apagá-lo.
3. Remova imports sem uso (`import json, os, sys, time`).
4. Remova do `requirements.txt` ou `package.json` só os pacotes que a busca confirmar que nunca são importados.

Antes:
```python
import json, os, sys, time
```
Depois (apenas o que o arquivo usa):
```python
from datetime import datetime
```