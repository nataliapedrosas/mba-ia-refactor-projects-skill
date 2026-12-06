# Playbook de RefatoraÃ§Ã£o (Fase 3)

Cada padrÃ£o corresponde a um anti-pattern do catÃ¡logo (AP-xx). Aplique **apenas** os padrÃµes dos achados confirmados pelo usuÃ¡rio, um por vez, mantendo o comportamento da API (veja as guidelines, seÃ§Ã£o "Escopo e preservaÃ§Ã£o de comportamento"). Os exemplos mostram Python e Node.js; adapte Ã  stack do projeto.

---

## PB-01: Consultas parametrizadas (resolve AP-01)

Nunca monte SQL juntando texto. Passe os valores como parÃ¢metros. Nomes de tabela e coluna nÃ£o podem ser parÃ¢metros: use uma lista de valores permitidos.

Antes (Python):
```python
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")
```
Depois (Python):
```python
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))
# a senha Ã© verificada depois, comparando o hash (PB-03)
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

## PB-02: ConfiguraÃ§Ã£o e segredos por variÃ¡vel de ambiente (resolve AP-02 e AP-09)

Antes (Python):
```python
app.config["SECRET_KEY"] = "EXAMPLE_SECRET_KEY"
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
const config = { dbPass: "EXAMPLE_DB_PASSWORD", paymentGatewayKey: "EXAMPLE_PAYMENT_KEY", port: 3000 };
```
Depois (Node), em `src/config/index.js`:
```javascript
module.exports = {
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY,
  port: Number(process.env.PORT) || 3000,
};
```

Regras: dÃª valores padrÃ£o **apenas de desenvolvimento** para a aplicaÃ§Ã£o subir sem configuraÃ§Ã£o; nunca copie segredos reais para o novo cÃ³digo; crie um arquivo `.env.example` listando os nomes das variÃ¡veis (sem valores reais). Restrinja o CORS Ã s origens necessÃ¡rias quando o projeto indicar quais sÃ£o; se nÃ£o indicar, registre como recomendaÃ§Ã£o.

---

## PB-03: Hash de senha seguro (resolve AP-05)

Antes (Python):
```python
self.password = hashlib.md5(pwd.encode()).hexdigest()
```
Depois (Python, sem dependÃªncia nova: o Werkzeug jÃ¡ vem com o Flask):
```python
from werkzeug.security import generate_password_hash, check_password_hash

def set_password(self, pwd):
    self.password = generate_password_hash(pwd)

def check_password(self, pwd):
    return check_password_hash(self.password, pwd)
```

Depois (Node, sem dependÃªncia nova, com `crypto`):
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

Regras: remova senhas padrÃ£o ("123456"); atualize os dados de exemplo (seed) para gravar senhas jÃ¡ com hash, assim os logins de exemplo continuam funcionando.

---

## PB-04: SerializaÃ§Ã£o segura e reutilizÃ¡vel (resolve AP-04 e AP-24)

Antes:
```python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password, "role": self.role}
```
Depois:
```python
def to_dict(self):
    # campos sensÃ­veis (senha, hash) nunca saem na resposta
    return {"id": self.id, "email": self.email, "role": self.role}
```
Reutilize esse mÃ©todo (ou uma funÃ§Ã£o serializadora) em todas as rotas, em vez de montar o dicionÃ¡rio campo a campo em cada funÃ§Ã£o.

Antes (endpoint de saÃºde):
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
Nunca registre em log nÃºmero de cartÃ£o, senha ou chaves.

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
# routes/pedido_routes.py        -> sÃ³ liga URL e controller
pedido_bp.add_url_rule("/pedidos", view_func=pedido_controller.criar, methods=["POST"])

# controllers/pedido_controller.py -> sÃ³ HTTP
def criar():
    dados = request.get_json()
    resultado = pedido_service.criar_pedido(dados["usuario_id"], dados["itens"])
    return jsonify(resultado), 201

# services/pedido_service.py       -> sÃ³ regra de negÃ³cio
def criar_pedido(usuario_id, itens):
    total = calcular_total(itens)
    return pedido_model.inserir(usuario_id, itens, total)

# models/pedido_model.py           -> sÃ³ acesso a dados (SQL parametrizado, PB-01)
```

God Class em Node (`AppManager` que cria banco, rotas e regras): divida em `database/` (conexÃ£o e tabelas), `models/` (consultas), `services/` (regras, ex.: `checkoutService`), `controllers/` (recebe `req`, chama o service e responde) e `routes/` (liga URL e controller).

Estado global (AP-10): troque a variÃ¡vel global de conexÃ£o ou cache por um mÃ³dulo `database` que exporte uma funÃ§Ã£o `get_db()` (ou um objeto Ãºnico criado uma vez e importado), sem `global` solto e sem variÃ¡veis soltas que mudam. Cache sem limite deve ser removido ou limitado.

---

## PB-06: AutenticaÃ§Ã£o e autorizaÃ§Ã£o nas rotas sensÃ­veis (resolve AP-03 e AP-08)

Proteja os endpoints **administrativos ou destrutivos** (reset de banco, execuÃ§Ã£o de SQL, exclusÃ£o, relatÃ³rios financeiros) com um token de administrador vindo de variÃ¡vel de ambiente. Se `ADMIN_TOKEN` nÃ£o estiver definido, a rota nega o acesso (seguro por padrÃ£o).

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
            return jsonify({"erro": "NÃ£o autorizado"}), 401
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
    return res.status(401).json({ error: "NÃ£o autorizado" });
  }
  next();
}
router.delete("/api/users/:id", requireAdmin, userController.remove);
```

Escalada de privilÃ©gio (AP-08): no cadastro pÃºblico, **ignore** o `role`/`is_admin` enviado e use o valor padrÃ£o; alterar papel sÃ³ em rota protegida por `require_admin`.
```python
role = "user"  # antes: role = data.get("role", "user")
```

Token de login falso (`'fake-jwt-token-' + id`): se o projeto jÃ¡ tem uma biblioteca de assinatura disponÃ­vel (por exemplo `itsdangerous`, que vem com o Flask), gere um token assinado com ela. Se exigir dependÃªncia nova, registre como recomendaÃ§Ã£o futura.

Exigir login em **todas** as rotas muda o contrato da API: registre como recomendaÃ§Ã£o, nÃ£o aplique automaticamente.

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

Antes (SQL Ã  mÃ£o):
```python
for pedido in pedidos:
    cursor.execute("SELECT * FROM itens_pedido WHERE pedido_id = ?", (pedido["id"],))
```
Depois (uma consulta com JOIN, agrupando no cÃ³digo):
```python
cursor.execute("""
    SELECT ip.pedido_id, ip.produto_id, ip.quantidade, ip.preco_unitario, pr.nome
    FROM itens_pedido ip JOIN produtos pr ON pr.id = ip.produto_id
""")
itens_por_pedido = {}
for row in cursor.fetchall():
    itens_por_pedido.setdefault(row["pedido_id"], []).append(dict(row))
```

Contagens por registro: use `GROUP BY` com `COUNT(*)` em uma Ãºnica consulta.

---

## PB-08: TransaÃ§Ãµes, rollback e integridade (resolve AP-12 e AP-17)

Valide tudo **antes** de gravar; grave tudo junto e desfaÃ§a se algo falhar.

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
Valide tambÃ©m a quantidade (`quantidade > 0`) antes de gravar, e crie usuÃ¡rio e matrÃ­cula **depois** de confirmar o pagamento.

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

Integridade ao excluir o registro pai: apague (ou cancele) os filhos na mesma transaÃ§Ã£o.
```python
cursor.execute("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", (user_id,))
cursor.execute("DELETE FROM enrollments WHERE user_id = ?", (user_id,))
cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
db.commit()
```
Se uma aÃ§Ã£o promete efeito (por exemplo, "cancelado: devolver estoque"), faÃ§a o efeito de verdade, dentro da mesma transaÃ§Ã£o.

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
Regras: capture exceÃ§Ãµes especÃ­ficas (`ValueError`, `KeyError`) quando souber tratar; valide tipo e nulo da entrada antes de usÃ¡-la (resposta 400, nunca 500); sempre verifique o `err` nos callbacks; mantenha o formato de erro que a API jÃ¡ usa e deixe todos os erros no mesmo padrÃ£o.

---

## PB-10: Constantes nomeadas e regras em um sÃ³ lugar (resolve AP-13, AP-20 e AP-21)

Antes (nÃºmeros soltos):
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

Regra copiada em vÃ¡rios lugares (AP-13): use a Ãºnica implementaÃ§Ã£o. Se jÃ¡ existe (por exemplo `Task.is_overdue()` no model), **passe a usÃ¡-la** nas rotas em vez de copiar os `if` aninhados.
```python
# antes: 4 nÃ­veis de if repetidos em cada rota
task_data["overdue"] = t.is_overdue()
```

Listas e textos repetidos:
```python
STATUS_VALIDOS = ("pending", "in_progress", "done", "cancelled")   # definido uma vez, importado onde precisar
```
```javascript
const PAYMENT_STATUS = Object.freeze({ PAID: "PAID", DENIED: "DENIED" });
```

Nomes: renomeie variÃ¡veis curtas para o que representam (`u` -> `userName`, `cc` -> `cardNumber`). Se o nome vem de um campo da API (`usr`, `eml`), **mantenha o campo externo** para nÃ£o quebrar quem consome a API, e use o nome claro dentro do cÃ³digo.

---

## PB-11: Callbacks para async/await (resolve AP-16)

Antes:
```javascript
db.get("SELECT * FROM courses WHERE id = ?", [id], (err, course) => {
  db.get("SELECT id FROM users WHERE email = ?", [email], (err, user) => {
    db.run("INSERT INTO enrollments ...", [userId, id], function (err) { /* mais nÃ­veis */ });
  });
});
```
Depois (funÃ§Ãµes auxiliares que devolvem Promise):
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
    if (!course) return res.status(404).json({ error: "Curso nÃ£o encontrado" });
    const user = await dbGet("SELECT id FROM users WHERE email = ?", [email]);
    // ...
  } catch (err) {
    next(err);
  }
}
```
Contadores manuais como `pending--` somem: use `await` em sequÃªncia ou `Promise.all` quando as consultas forem independentes, ou, melhor ainda, uma Ãºnica consulta com JOIN (PB-07).

---

## PB-12: PaginaÃ§Ã£o sem quebrar o contrato (resolve AP-15)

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
SQL Ã  mÃ£o:
```python
cursor.execute("SELECT * FROM produtos LIMIT ? OFFSET ?", (per_page, (page - 1) * per_page))
```
Regras: mantenha o formato atual da resposta (uma lista continua sendo uma lista); os parÃ¢metros `page` e `per_page` sÃ£o opcionais; escolha um padrÃ£o alto o bastante para nÃ£o alterar o resultado dos dados de exemplo.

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
Depois (Node, sem dependÃªncia nova), em `src/utils/logger.js`:
```javascript
const log = (level, msg, meta = {}) =>
  console.log(JSON.stringify({ level, msg, ...meta, ts: new Date().toISOString() }));
module.exports = {
  info: (msg, meta) => log("info", msg, meta),
  error: (msg, meta) => log("error", msg, meta),
};
```
Nunca registre dados sensÃ­veis (senha, cartÃ£o, chaves, e-mail completo quando nÃ£o for necessÃ¡rio).

---

## PB-14: Substituir APIs obsoletas (resolve AP-19)

```python
# SQLAlchemy 2.x
user = User.query.get(user_id)            # antes
user = db.session.get(User, user_id)      # depois

# datetime.utcnow() (obsoleto no Python 3.12)
datetime.utcnow()                          # antes
```
AtenÃ§Ã£o: `datetime.now(timezone.utc)` devolve data **com fuso**, e o banco guarda datas **sem fuso**; comparar as duas causa `TypeError`. Para manter o comportamento, crie um auxiliar Ãºnico em `utils/`:
```python
from datetime import datetime, timezone

def utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)   # mesmo valor, sem fuso
```
e use `default=utcnow` nas colunas e `utcnow()` nas comparaÃ§Ãµes.

```javascript
const b = new Buffer(data);       // antes
const b = Buffer.from(data);      // depois
```
Consulte a tabela "APIs obsoletas" do catÃ¡logo para os demais casos.

---

## PB-15: Limpeza de cÃ³digo morto, imports e dependÃªncias (resolve AP-18 e AP-23)

1. Para cada funÃ§Ã£o, classe, constante ou import suspeito, **busque o nome no projeto todo**. Se nÃ£o houver nenhuma referÃªncia, ele Ã© candidato Ã  remoÃ§Ã£o.
2. Se o cÃ³digo "morto" contÃ©m a versÃ£o correta de uma regra (por exemplo `Task.is_overdue()` ou validaÃ§Ãµes em `helpers.py`), **passe a usÃ¡-lo** (PB-10) em vez de apagÃ¡-lo.
3. Remova imports sem uso (`import json, os, sys, time`).
4. Remova do `requirements.txt` ou `package.json` sÃ³ os pacotes que a busca confirmar que nunca sÃ£o importados.

Antes:
```python
import json, os, sys, time
```
Depois (apenas o que o arquivo usa):
```python
from datetime import datetime
```
