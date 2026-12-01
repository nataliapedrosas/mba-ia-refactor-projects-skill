# Catálogo de Anti-patterns (Fase 2)

Use este catálogo para auditar o código. Para cada problema encontrado, registre **arquivo e linhas exatas**. Um item só entra no relatório se houver evidência no código (sinal de detecção confirmado), nunca por suspeita.

## Critérios de severidade

| Severidade | Quando usar |
|---|---|
| CRITICAL | Permite invasão, perda de dados ou vazamento de dados sensíveis |
| HIGH | Compromete a segurança ou a arquitetura de forma séria |
| MEDIUM | Causa lentidão, inconsistência de dados ou dificulta muito a manutenção |
| LOW | Atrapalha a leitura e a manutenção, sem risco imediato |

## Regras gerais de detecção

- Procure os sinais com busca de texto (grep) e depois **leia o trecho** para confirmar.
- Evite falsos positivos: um valor de exemplo em dados de seed não é credencial vazada; `LIKE` com parâmetro do ORM não é SQL Injection.
- Se o mesmo problema ocorre em vários lugares, agrupe em um achado e liste todos os arquivos e linhas.
- Os sinais abaixo trazem exemplos em Python e Node.js, mas valem para qualquer linguagem.

---

## CRITICAL

### AP-01: SQL Injection
- **Sinais:** SQL montado com `+` ou f-string (`"SELECT ... WHERE id = " + str(id)`, `f"... {x}"`); template literal com `${...}` dentro de `db.run/get/all` ou `query`; uso de `text(f"...")`, `.raw()` ou `execute(` recebendo texto vindo da requisição.
- **Por que é grave:** quem controla a entrada controla o SQL (login sem senha, vazamento ou destruição de dados).
- **Correção:** PB-01.

### AP-02: Credenciais e segredos escritos no código
- **Sinais:** atribuição de valor literal a nomes como `password`, `pass`, `secret`, `SECRET_KEY`, `token`, `api_key`, `smtp_password`; valores com prefixos como `pk_live_` ou `sk_`; string de conexão com usuário e senha.
- **Por que é grave:** quem tem acesso ao repositório obtém o acesso, e o segredo fica no histórico do Git.
- **Correção:** PB-02.

### AP-03: Rotas sensíveis sem autenticação, ou autenticação falsa
- **Sinais:** rotas `/admin/*`, `reset`, `query`, e DELETE/PUT sem decorator ou middleware de autenticação; token fixo ou sem assinatura (`'fake-jwt-token-' + id`); endpoint que executa SQL recebido do cliente.
- **Por que é grave:** qualquer pessoa lê, altera ou apaga dados.
- **Correção:** PB-06.

### AP-04: Dados sensíveis expostos em respostas ou logs
- **Sinais:** campo `password`/`senha`/hash em `to_dict()` ou no JSON devolvido; endpoint de saúde (`/health`) que retorna `secret_key`, `debug` ou o caminho do banco; `print`/`console.log` com número de cartão, senha ou chave.
- **Por que é grave:** vazamento direto de dados pessoais e de acesso.
- **Correção:** PB-04.

---

## HIGH

### AP-05: Armazenamento inseguro de senha
- **Sinais:** senha gravada em texto puro; `md5` ou `sha1` sem sal; "hash" caseiro (base64, loop de concatenação); senha padrão para usuário novo; tamanho mínimo de senha muito curto.
- **Correção:** PB-03.

### AP-06: God Class / God Module
- **Sinais:** uma classe ou arquivo que cria o banco, define rotas, executa SQL **e** aplica regra de negócio (por exemplo, classe com `setupRoutes` e consultas); arquivo de entrada com rotas administrativas, regras e configuração misturadas.
- **Correção:** PB-05.

### AP-07: Lógica de negócio e acesso a dados dentro de rotas/controllers
- **Sinais:** função de rota ou controller com consultas (`Model.query`, `cursor.execute`, `db.get`), cálculos de negócio (desconto, total), envio de notificações, ou com mais de ~30 linhas; pasta `services/` inexistente ou sem uso.
- **Correção:** PB-05.

### AP-08: Escalada de privilégio por dado enviado pelo cliente
- **Sinais:** `role`, `is_admin`, `active` ou `tipo` lidos direto do corpo da requisição ao criar ou atualizar usuário, sem checar quem está pedindo.
- **Correção:** PB-06.

### AP-09: Configuração de execução insegura
- **Sinais:** `debug=True` / `DEBUG = True` fixo; `host='0.0.0.0'` fixo; `CORS(app)` sem restrição de origem; porta e caminho do banco escritos no código.
- **Correção:** PB-02.

---

## MEDIUM

### AP-10: Estado global mutável
- **Sinais:** variável global de conexão com o banco (`global db_connection`); caches e contadores globais que mudam durante a execução (`globalCache`, `totalRevenue`).
- **Correção:** PB-05 (injetar a dependência em vez de usar global).

### AP-11: Consultas N+1
- **Sinais:** consulta ao banco (`Model.query.get`, `execute`, `db.get`) dentro de `for`/`forEach`/`map`; contagem por item (`len(u.tasks)`, `count()` para cada registro).
- **Correção:** PB-07.

### AP-12: Operação em vários passos sem transação
- **Sinais:** várias gravações seguidas (pedido, itens e estoque; usuário, matrícula e pagamento) sem `rollback` em caso de erro, ou com cada passo confirmado separadamente; registros criados antes de confirmar o pagamento.
- **Correção:** PB-08.

### AP-13: Regra e validação duplicadas ou inconsistentes
- **Sinais:** o mesmo trecho (por exemplo, a regra de "tarefa atrasada") copiado em 3 ou mais lugares; validações diferentes em criar e atualizar; método de validação no model que ninguém chama.
- **Correção:** PB-10.

### AP-14: Tratamento de erros inadequado
- **Sinais:** `except:` sem tipo; `catch` vazio; parâmetro `err` ignorado em callback; `str(e)` devolvido ao cliente; entrada sem checagem de tipo ou de nulo (`data['x'] < 1` sem validar); respostas de erro sem padrão (texto puro misturado com JSON, idiomas misturados).
- **Correção:** PB-09.

### AP-15: Listagens sem paginação
- **Sinais:** `.all()` ou `SELECT * FROM` sem `LIMIT` em endpoints de listagem.
- **Correção:** PB-12.

### AP-16: Callbacks aninhados (callback hell)
- **Sinais:** 3 ou mais níveis de função dentro de função em chamadas assíncronas; contadores manuais (`pending--`) para saber quando responder.
- **Correção:** PB-11.

### AP-17: Falta de integridade referencial
- **Sinais:** `DELETE` do registro pai sem tratar os filhos (matrículas, pagamentos, itens); tabelas sem chave estrangeira ou sem `ON DELETE`; mensagem de resposta que admite dados "sujos".
- **Correção:** PB-08.

### AP-18: Código morto
- **Sinais:** funções, classes ou serviços que nunca são importados nem chamados (confirme buscando o nome no projeto); constantes definidas e não usadas; validações em helpers que as rotas ignoram.
- **Correção:** PB-15.

### AP-19: APIs obsoletas (deprecated)
- **Sinais:** uso de qualquer item da tabela "APIs obsoletas" no fim deste arquivo; avisos de depreciação ao executar o projeto.
- **Correção:** PB-14.

---

## LOW

### AP-20: Números e textos mágicos
- **Sinais:** valores soltos em regras (`> 10000`, `0.1`); status e papéis escritos como texto em vários lugares (`'PAID'`, `'pending'`); limites repetidos.
- **Correção:** PB-10.

### AP-21: Nomes pouco descritivos
- **Sinais:** variáveis de 1 ou 2 letras fora de loops curtos (`u`, `e`, `p`, `cc`, `tmp`); campos de API abreviados (`usr`, `eml`, `c_id`).
- **Correção:** PB-10 (renomear).

### AP-22: `print` / `console.log` como log
- **Sinais:** `print(...)` ou `console.log(...)` registrando eventos e erros.
- **Correção:** PB-13.

### AP-23: Imports e dependências sem uso
- **Sinais:** nomes importados que não aparecem no restante do arquivo; pacotes no `requirements.txt` ou `package.json` que o código nunca importa.
- **Correção:** PB-15.

### AP-24: Montagem manual e repetida de respostas
- **Sinais:** o mesmo dicionário, campo a campo, escrito em várias funções em vez de um método `to_dict`/serializer reutilizado.
- **Correção:** PB-04 e PB-05.

---

## APIs obsoletas (deprecated)

Confirme sempre a versão usada no projeto (`requirements.txt`, `package.json`) antes de reportar.

| Stack | API obsoleta | Equivalente moderno |
|---|---|---|
| SQLAlchemy 2.x | `Model.query.get(id)` | `db.session.get(Model, id)` |
| Python 3.12+ | `datetime.utcnow()` | `datetime.now(timezone.utc)` |
| Flask 2.3+ | `@app.before_first_request` | inicializar na criação do app (`create_app`) ou dentro de `with app.app_context()` |
| Python 3.12+ | módulos `imp` e `distutils` | `importlib` e `setuptools` |
| Node.js | `new Buffer(x)` | `Buffer.from(x)` / `Buffer.alloc(n)` |
| Node.js | `fs.exists(...)` | `fs.existsSync(...)` ou `fs.promises.access(...)` |
| Node.js | `url.parse(...)` | `new URL(...)` |
| Node.js | `crypto.createCipher` | `crypto.createCipheriv` |
| Node.js | pacote `request` | `fetch` nativo ou `axios` |
| Express | `res.json(obj, status)` / `res.send(status)` | `res.status(code).json(obj)` / `res.sendStatus(code)` |