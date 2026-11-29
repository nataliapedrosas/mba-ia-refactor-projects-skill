# Análise Manual: code-smells-project

**Stack:** Python, Flask e SQLite. API de e-commerce (produtos, usuários, pedidos, relatório de vendas).

**Arquitetura atual:** `app.py` mistura configuração, rotas e endpoints administrativos; `controllers.py` mistura validação, regra de negócio e notificações; `models.py` mistura acesso ao banco, regra de negócio e montagem de respostas; `database.py` mantém uma conexão global.

**Resumo:** 3 CRITICAL, 3 HIGH, 4 MEDIUM e 3 LOW (13 achados). Os números de linha são aproximados e devem ser conferidos no editor.

---

## CRITICAL

### [CRITICAL] Rota administrativa sem autenticação apaga o banco
Arquivo: app.py:47-57
O que é: a rota POST /admin/reset-db apaga as tabelas itens_pedido, pedidos, produtos e usuarios e não verifica quem está chamando. O projeto inteiro não tem nenhum controle de acesso.
Por que importa: qualquer pessoa com acesso à API consegue destruir todos os dados com uma única chamada.

### [CRITICAL] Rota administrativa executa qualquer SQL enviado pelo cliente
Arquivo: app.py:59-78
O que é: a rota POST /admin/query pega o texto do campo "sql" da requisição e o executa direto no banco, sem autenticação e sem limite.
Por que importa: quem chamar a rota pode ler, alterar ou apagar qualquer dado, inclusive as senhas de todos os usuários.

### [CRITICAL] SQL Injection por concatenação de texto
Arquivo: models.py:28, 47-50, 57-60, 68, 92, 109-111, 126-129, 140, 148-151, 289-297 (entre outras)
O que é: quase todas as consultas são montadas juntando strings com os valores recebidos do cliente (por exemplo, o login monta "WHERE email = '" + email + "' AND senha = '" + senha + "'").
Por que importa: com um email como ' OR '1'='1' -- a pessoa entra sem saber a senha, e em outras rotas consegue ler ou destruir dados. A correção é usar consultas parametrizadas (com ?).

---

## HIGH

### [HIGH] Configuração insegura: chave secreta no código, debug ligado e segredo exposto em /health
Arquivo: app.py:7-8 e 88; controllers.py:286-289
O que é: a SECRET_KEY está escrita no código (app.py:7), o modo debug está ligado de forma fixa (app.py:8 e 88) com host 0.0.0.0, e a rota /health devolve na resposta a secret_key, o debug e o caminho do banco.
Por que importa: quem acessar /health obtém a chave secreta, e o modo debug do Flask pode permitir execução de código remoto. Esses valores deveriam vir de variáveis de ambiente.

### [HIGH] Senhas salvas em texto puro
Arquivo: database.py:25-33 e 62-66; models.py:109-111 e 126-129
O que é: a coluna senha guarda a senha exatamente como foi digitada (os usuários de exemplo mostram isso: "admin123", "123456"), e o login compara texto com texto.
Por que importa: se o banco vazar, todas as senhas ficam expostas. O correto é guardar apenas um hash.

### [HIGH] A API devolve a senha dos usuários nas respostas
Arquivo: models.py:83 e 99 (funções get_todos_usuarios e get_usuario_por_id)
O que é: as rotas GET /usuarios e GET /usuarios/<id> (sem autenticação) incluem o campo "senha" na resposta.
Por que importa: qualquer pessoa consegue listar o email e a senha de todos os usuários, inclusive do admin.

---

## MEDIUM

### [MEDIUM] Problema N+1 ao listar pedidos
Arquivo: models.py:187-199 (get_pedidos_usuario) e 219-231 (get_todos_pedidos)
O que é: para cada pedido, o código faz uma consulta para buscar os itens e, para cada item, mais uma consulta para buscar o nome do produto.
Por que importa: com 100 pedidos de 3 itens, são mais de 400 consultas em vez de uma ou duas com JOIN. A lentidão cresce junto com os dados.

### [MEDIUM] Notificações e efeitos colaterais dentro do controller, e cancelamento que não devolve o estoque
Arquivo: controllers.py:208-210 e 247-250
O que é: o controller imprime "ENVIANDO EMAIL/SMS/PUSH" ao criar o pedido e imprime "Devolver estoque" ao cancelar, mas nada disso é feito de verdade. Ao cancelar um pedido, o estoque não volta.
Por que importa: é regra de negócio no lugar errado (o controller deveria só receber a requisição e devolver a resposta) e há um bug funcional: pedidos cancelados deixam o estoque errado para sempre.

### [MEDIUM] Criação de pedido sem transação segura e sem validar a quantidade
Arquivo: models.py:133-169
O que é: a função verifica o estoque, insere o pedido, os itens e atualiza o estoque em passos separados, sem tratar erros no meio do caminho (não há rollback). A quantidade dos itens também não é validada, então um valor negativo passa pela checagem de estoque.
Por que importa: se algo falhar no meio, o banco fica com dados pela metade (e a conexão global é compartilhada por todas as requisições). Uma quantidade negativa gera total negativo e aumenta o estoque.

### [MEDIUM] Validação duplicada e inconsistente entre criar e atualizar produto
Arquivo: controllers.py:43-54 (criar_produto) e 87-90 (atualizar_produto)
O que é: a criação valida nome curto/longo e categoria, mas a atualização valida apenas preço e estoque. Os mesmos blocos de "campo obrigatório" estão repetidos nas duas funções.
Por que importa: dá para criar um produto válido e depois atualizá-lo para um estado que a criação não aceitaria. Além disso, valores de tipo errado (texto no lugar de número) quebram a comparação e geram erro 500.

---

## LOW

### [LOW] Números mágicos na regra de desconto do relatório
Arquivo: models.py:256-262
O que é: os valores 10000, 5000, 1000 e os percentuais 0.1, 0.05 e 0.02 aparecem soltos no código, sem nome nem explicação.
Por que importa: ninguém sabe de onde vêm essas regras nem consegue mudá-las com segurança. Deveriam ser constantes nomeadas, e essa regra de negócio nem deveria estar no models.

### [LOW] Uso de print() como log, inclusive com dados do usuário
Arquivo: controllers.py (por exemplo 8, 11, 57, 61, 179 e 182)
O que é: eventos e erros são registrados com print, sem nível (info/erro) e sem formato. Os prints de login mostram o email do usuário.
Por que importa: em produção não dá para filtrar nem guardar esses registros, e dados pessoais vazam para a saída padrão. O ideal é usar o módulo logging.

### [LOW] Código repetido na montagem do dicionário de produto
Arquivo: models.py:12-21, 31-40 e dentro de buscar_produtos (~303-312)
O que é: o mesmo bloco que transforma uma linha do banco em dicionário aparece três vezes (e o equivalente de usuário e pedido também se repete).
Por que importa: qualquer mudança (um campo novo, por exemplo) precisa ser feita em vários lugares, e é fácil esquecer um.



# Análise Manual: ecommerce-api-legacy

**Stack:** Node.js, Express e SQLite (em memória). API de um LMS (cursos) com fluxo de checkout.

**Arquitetura atual:** `app.js` só inicia o servidor; `AppManager.js` é uma classe única que cria o banco, define todas as rotas e contém a regra de negócio; `utils.js` guarda configuração, cache global e uma função de "hash".

**Resumo:** 2 CRITICAL, 3 HIGH, 4 MEDIUM e 3 LOW (12 achados). Os números de linha são aproximados e devem ser conferidos no editor.

---

## CRITICAL

### [CRITICAL] Credenciais reais escritas no código
Arquivo: utils.js:1-7
O que é: o objeto `config` guarda a senha do banco (`dbPass`), a chave do gateway de pagamento (`pk_live_...`, uma chave de produção) e o usuário de SMTP direto no código-fonte.
Por que importa: qualquer pessoa com acesso ao repositório obtém essas credenciais, e elas ficam no histórico do Git mesmo depois de removidas. Devem vir de variáveis de ambiente.

### [CRITICAL] Número do cartão de crédito impresso no log, junto com a chave do gateway
Arquivo: AppManager.js:45
O que é: o checkout executa `console.log` com o número completo do cartão e a chave do gateway de pagamento.
Por que importa: dados de cartão nunca podem aparecer em logs (viola o padrão PCI-DSS), e os logs costumam ser lidos por muita gente e guardados por muito tempo.

---

## HIGH

### [HIGH] "Hash" de senha falso e senha padrão no cadastro
Arquivo: utils.js:17-23; AppManager.js:18 e 68
O que é: a função `badCrypto` não é um hash de verdade. Ela repete 10.000 vezes os 2 primeiros caracteres do base64 da senha e devolve os 10 primeiros, então o resultado depende só do começo da senha. Além disso, quem faz checkout sem informar senha recebe a senha padrão `123456`, e o usuário de exemplo tem a senha `123` em texto puro.
Por que importa: senhas diferentes que começam igual geram o mesmo "hash", o que as torna triviais de adivinhar. O correto é usar um algoritmo próprio para senhas (como bcrypt) e nunca ter senha padrão.

### [HIGH] Rotas administrativas e destrutivas sem autenticação
Arquivo: AppManager.js:80 e 130
O que é: GET /api/admin/financial-report (nomes de alunos e valores pagos) e DELETE /api/users/:id (apaga qualquer usuário) não verificam quem está chamando.
Por que importa: qualquer pessoa vê os dados financeiros e consegue apagar usuários só conhecendo a URL.

### [HIGH] Classe "faz tudo" (God Class) sem separação de camadas
Arquivo: AppManager.js:4-138
O que é: a mesma classe cria o banco, define as rotas, executa consultas SQL, aplica a regra de negócio do checkout e monta o relatório financeiro.
Por que importa: não dá para testar, trocar ou reaproveitar nenhuma parte sem mexer no resto. É exatamente o problema que a refatoração para MVC deve resolver.

---

## MEDIUM

### [MEDIUM] Relatório financeiro com N+1 consultas e callbacks aninhados
Arquivo: AppManager.js:80-128
O que é: para cada curso, o código consulta as matrículas, e para cada matrícula consulta o usuário e depois o pagamento, tudo em callbacks aninhados em até 6 níveis, com contadores manuais (`coursesPending`, `enrPending`) para saber quando responder.
Por que importa: o número de consultas cresce com os dados (lentidão), o código é difícil de ler e fácil de errar (um erro de contagem faz a resposta nunca ser enviada).

### [MEDIUM] Checkout sem transação: cria o usuário antes de confirmar o pagamento
Arquivo: AppManager.js:43-78
O que é: o usuário é inserido antes de o pagamento ser processado, e matrícula, pagamento e auditoria são gravados em passos separados, sem transação. Se o pagamento for recusado, o usuário já ficou criado. O erro da gravação do log de auditoria é ignorado (linha 57).
Por que importa: uma falha no meio deixa o banco inconsistente (usuário sem compra, matrícula sem pagamento).

### [MEDIUM] Exclusão de usuário deixa dados órfãos e ignora erros
Arquivo: AppManager.js:130-136
O que é: o DELETE remove só o usuário; matrículas e pagamentos continuam no banco, apontando para um usuário que não existe mais. O erro (`err`) da operação nunca é verificado e a resposta sempre diz que deu certo.
Por que importa: os relatórios passam a mostrar "Unknown" e os dados financeiros ficam sem dono. O banco também não tem chaves estrangeiras nem exclusão em cascata.

### [MEDIUM] Estado global mutável e variáveis sem uso
Arquivo: utils.js:9-15; AppManager.js:2
O que é: `globalCache` é um objeto global que só cresce (nunca é limpo) e `totalRevenue` é uma variável global que é importada, mas nunca usada.
Por que importa: o cache sem limite consome mais memória a cada checkout, estado global dificulta testes e pode se misturar entre requisições.

---

## LOW

### [LOW] Nomes de variáveis e campos pouco claros
Arquivo: AppManager.js:29-33
O que é: o checkout usa variáveis como `u`, `e`, `p`, `cid`, `cc`, e os campos da requisição se chamam `usr`, `eml`, `pwd`, `c_id`.
Por que importa: quem lê o código precisa adivinhar o significado de cada nome, o que atrapalha a manutenção e a documentação da API.

### [LOW] Mensagens de resposta inconsistentes
Arquivo: AppManager.js:35, 38, 41, 51, 55, 70 e 134
O que é: as respostas de erro misturam texto puro ("Bad Request", "Erro DB", "Erro Matrícula") com JSON, e misturam inglês e português. A mensagem do delete expõe detalhes internos do banco.
Por que importa: quem consome a API não tem um padrão para tratar erros, e mensagens internas ajudam atacantes.

### [LOW] Valores e regras fixos no código (magic values)
Arquivo: AppManager.js:46 e 68; utils.js:19
O que é: o status do pagamento usa textos soltos ("PAID", "DENIED"); a aprovação do cartão é simulada por `cc.startsWith("4")`; a senha padrão `"123456"` e as 10.000 repetições do "hash" aparecem sem nome nem explicação.
Por que importa: a regra de aprovação não vem de um gateway de verdade, e valores soltos são difíceis de achar e de alterar com segurança. Deveriam ser constantes nomeadas.


# Análise Manual: task-manager-api

**Stack:** Python, Flask, SQLAlchemy e SQLite. API de gerenciamento de tarefas, usuários, categorias e relatórios.

**Arquitetura atual:** já existe uma separação em pastas: `models/` (User, Task, Category), `routes/` (blueprints de tarefas, usuários e relatórios/categorias), `services/` (uma classe de notificação) e `utils/` (funções auxiliares). Na prática, as rotas concentram validação, regra de negócio e consultas ao banco, e `services/` e `utils/` quase não são usados.

**Resumo:** 2 CRITICAL, 4 HIGH, 5 MEDIUM e 3 LOW (14 achados). Os números de linha são aproximados e devem ser conferidos no editor.

---

## CRITICAL

### [CRITICAL] Autenticação falsa e rotas totalmente abertas
Arquivo: routes/user_routes.py:185-211 (e todas as rotas de routes/)
O que é: o login devolve um "token" fixo montado como `'fake-jwt-token-' + id`, e nenhuma rota do projeto verifica token, usuário ou papel. Listar, criar, alterar e apagar usuários, tarefas e categorias funciona para qualquer pessoa.
Por que importa: na prática a API não tem controle de acesso. Qualquer um pode apagar dados ou ler informações de todos os usuários.

### [CRITICAL] Segredos no código, modo debug ligado e CORS aberto
Arquivo: app.py:13, 15 e 34; services/notification_service.py:9-10
O que é: a `SECRET_KEY` (`super-secret-key-123`) e a senha do e-mail (`senha123`) estão escritas no código; a aplicação sobe com `debug=True` e `host='0.0.0.0'`; e o `CORS(app)` libera qualquer origem.
Por que importa: quem tiver acesso ao repositório obtém as credenciais, o modo debug do Flask pode permitir execução de código remoto, e o CORS aberto deixa qualquer site chamar a API. Esses valores deveriam vir de variáveis de ambiente.

---

## HIGH

### [HIGH] O cliente escolhe o próprio papel (role) e o status da conta
Arquivo: routes/user_routes.py:52, 71-78 e 119-125
O que é: ao criar um usuário, o campo `role` vem direto do corpo da requisição (`admin` é aceito), e a atualização permite trocar `role` e `active` de qualquer usuário, sem verificar quem está pedindo.
Por que importa: qualquer pessoa pode se cadastrar como administrador ou promover outro usuário (escalada de privilégio).

### [HIGH] Senhas com MD5 sem sal e política de senha fraca
Arquivo: models/user.py:27-32; routes/user_routes.py:64 e 115; seed.py (senhas de exemplo)
O que é: a senha é guardada com `hashlib.md5`, um algoritmo rápido, antigo e sem sal. O mínimo exigido é de apenas 4 caracteres, e os usuários de exemplo usam `1234`, `abcd` e `pass`.
Por que importa: hashes MD5 são quebrados em segundos com tabelas prontas. O correto é usar um algoritmo próprio para senhas (como bcrypt ou argon2) e exigir senhas mais fortes.

### [HIGH] O hash da senha é devolvido nas respostas da API
Arquivo: models/user.py:21; routes/user_routes.py:33, 85, 129 e 209
O que é: o método `to_dict()` do User inclui o campo `password`, e ele é usado nas respostas de GET /users/<id>, POST /users, PUT /users/<id> e /login. Só a listagem GET /users monta um dicionário à mão e deixa a senha de fora, o que mostra a inconsistência.
Por que importa: o hash (fraco, de MD5) vaza para quem chamar a API, e com isso fica fácil descobrir a senha real.

### [HIGH] Rotas "gordas", camada de serviço inexistente e categorias dentro de relatórios
Arquivo: routes/task_routes.py (arquivo todo); routes/user_routes.py; routes/report_routes.py:12-101 e ~157-final; services/
O que é: cada função de rota valida os dados, aplica regras de negócio, consulta o banco e monta a resposta. A pasta `services/` só tem a `NotificationService`, que nenhuma rota chama. O arquivo `report_routes.py` também contém o CRUD completo de categorias, que não tem relação com relatórios.
Por que importa: a separação em pastas existe só na aparência. Não dá para testar a regra de negócio sem subir o Flask, e o mesmo código acaba repetido em várias rotas.

---

## MEDIUM

### [MEDIUM] Problema N+1 em listagens e relatórios
Arquivo: routes/task_routes.py:41-57; routes/user_routes.py:22; routes/report_routes.py:55-68 e ~161-164
O que é: dentro de um loop, o código consulta o usuário e a categoria de cada tarefa (`User.query.get`, `Category.query.get`), conta as tarefas de cada usuário (`len(u.tasks)`) e conta as tarefas de cada categoria, uma consulta por item.
Por que importa: o número de consultas cresce junto com os dados, deixando a API lenta. Um JOIN ou carregamento antecipado resolveria com poucas consultas.

### [MEDIUM] Regra de "tarefa atrasada" copiada em seis lugares
Arquivo: routes/task_routes.py:30-39, 71-80 e 283-287; routes/user_routes.py:171-180; routes/report_routes.py:33-43 e ~132-135; models/task.py:50-59
O que é: a mesma regra (prazo vencido e status diferente de "done"/"cancelled") é reescrita em cada rota, com vários `if` aninhados. O método `Task.is_overdue()` já existe no model, mas nunca é chamado.
Por que importa: se a regra mudar, é preciso alterar seis lugares, e é fácil esquecer um e gerar resultados diferentes entre relatórios.

### [MEDIUM] Validação duplicada, inconsistente e que pode causar erro 500
Arquivo: routes/task_routes.py:96-114, 166-184, 261 e 264; routes/user_routes.py:61 e 106; routes/report_routes.py (update_category); utils/helpers.py (validate_email, process_task_data)
O que é: criar e atualizar tarefa repetem as mesmas validações com pequenas diferenças. Os testes de prioridade (`priority < 1`) e de tamanho do título quebram se o cliente enviar um tipo errado (texto no lugar de número), a busca faz `int()` sem tratar erro, e a atualização de categoria usa `'name' in data` sem checar se o corpo veio vazio. A regex de e-mail aparece em três lugares.
Por que importa: entradas inválidas geram erro 500 em vez de uma resposta 400 clara, e as regras podem divergir ao longo do tempo.

### [MEDIUM] Listagens sem paginação
Arquivo: routes/task_routes.py:14 e 266; routes/user_routes.py:12; routes/report_routes.py:30, 53 e ~159
O que é: as rotas usam `.all()` e devolvem todos os registros de uma vez (o próprio seed.py anota, numa tarefa de exemplo, que os endpoints retornam todos os registros).
Por que importa: com muitos dados a resposta fica lenta e pesada, e o servidor gasta memória à toa.

### [MEDIUM] Código morto: funções, validações e serviço que ninguém usa
Arquivo: utils/helpers.py (quase todas as funções); services/notification_service.py; models/task.py:38-48
O que é: `process_task_data`, `validate_email`, `parse_date`, `sanitize_string`, `generate_id` e `log_action` (entre outras) nunca são chamadas pelas rotas. A `NotificationService` não é importada em lugar nenhum, e `Task.validate_status` e `Task.validate_priority` também ficam sem uso.
Por que importa: quem lê o projeto acredita que essas validações e notificações funcionam, mas as rotas fazem tudo por conta própria. Isso gera confusão e custo de manutenção.

---

## LOW

### [LOW] Tratamento de erros genérico e print() como log
Arquivo: routes/task_routes.py:62, 137, 149, 153, 219, 234 e 236; routes/user_routes.py:83, 89, 130, 147 e 149; routes/report_routes.py (categorias)
O que é: vários blocos usam `except:` sem informar o tipo do erro, e alguns devolvem só "Erro interno" sem registrar o motivo. Eventos e erros são registrados com `print`.
Por que importa: o `except:` sem tipo esconde falhas reais (inclusive erros de programação), e com `print` não há níveis nem formato de log para investigar problemas em produção.

### [LOW] Listas e limites repetidos, com constantes definidas e não usadas
Arquivo: routes/task_routes.py:110 e 177; models/task.py:39; routes/user_routes.py:71 e 120; utils/helpers.py (constantes no final do arquivo)
O que é: a lista de status válidos e a de papéis aparecem escritas em vários lugares, e os limites de prioridade (1 a 5) e de tamanho do título também. O `helpers.py` já define constantes (`VALID_STATUSES`, `VALID_ROLES`, `MIN_TITLE_LENGTH`...) que ninguém importa.
Por que importa: para acrescentar um status novo é preciso achar e alterar todos os lugares onde a lista aparece.

### [LOW] Imports e dependências sem uso
Arquivo: routes/task_routes.py:7; routes/report_routes.py:7-8; app.py:7; utils/helpers.py:1-7; requirements.txt
O que é: há imports que nunca são usados (`json, os, sys, time`, `format_date`, `calculate_percentage`, entre outros), e o `requirements.txt` lista `marshmallow`, `requests` e `python-dotenv`, que o código não usa.
Por que importa: polui o código, confunde quem lê (parece que o projeto usa essas bibliotecas) e aumenta a superfície de dependências sem necessidade.