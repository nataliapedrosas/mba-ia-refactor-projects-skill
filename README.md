# Desafio: Skill `refactor-arch` — Refatoração Arquitetural Automatizada

Desafio do módulo **Desenvolvimento de Software e Aplicações com IA** (pós-graduação Full Cycle).

Neste repositório criei a skill **`refactor-arch`**, que analisa um projeto backend, audita o código contra um catálogo de anti-patterns, gera um relatório e, só depois da minha confirmação, refatora o projeto para o padrão MVC e valida que ele continua funcionando. Rodei a skill nos 3 projetos legados do repositório base:

| Projeto | Stack | Ferramenta usada na execução |
|---|---|---|
| `code-smells-project` | Python + Flask + SQLite (API de e-commerce) | Cursor (agente) na 1ª execução; Codex (extensão no Cursor) na reexecução |
| `ecommerce-api-legacy` | Node.js + Express + SQLite em memória (LMS com checkout) | Codex (extensão no Cursor) |
| `task-manager-api` | Python + Flask + SQLAlchemy + SQLite (gerenciador de tarefas) | Codex (extensão no Cursor) |

## Sumário

1. [Nota sobre as ferramentas usadas](#1-nota-sobre-as-ferramentas-usadas)
2. [Análise Manual](#2-análise-manual)
3. [Construção da Skill](#3-construção-da-skill)
4. [Resultados](#4-resultados)
5. [Como Executar](#5-como-executar)
6. [Estrutura do repositório](#6-estrutura-do-repositório)

---

## 1. Nota sobre as ferramentas usadas

Comecei o desafio com o **Claude Code** instalado, mas, ao fazer login, ele exigiu um plano pago (Pro, Max ou Ultra). Como o enunciado permite outra ferramenta agêntica que suporte skills, fiz o seguinte:

- **Projeto 1 (`code-smells-project`):** executei a skill no **agente do Cursor** (plano Free). A skill ficou em `.claude/skills/refactor-arch/`, que o Cursor reconhece quando a pasta do projeto é aberta como workspace (aparece como `/refactor-arch` no chat). Durante a Fase 3 o Cursor atingiu o **limite de uso do plano gratuito** ("You've hit your usage limit"). Esperei um tempo, mas o limite só seria renovado em **16/12/2026**. Concluí a validação do projeto 1 por fora do agente (testando os endpoints da versão refatorada) e fiz o commit.
- **Projetos 2 e 3:** como o limite do Cursor continuava ativo e eu não queria pagar para concluir o desafio, instalei o **Codex** (extensão da OpenAI, login com conta gratuita do ChatGPT) **dentro do próprio Cursor** e executei a skill nele.
- **Adaptação da skill para o Codex:** o Codex procura skills em `.agents/skills/`, e não em `.claude/skills/`. Por isso, nos três projetos a skill existe nas **duas pastas** (`.claude/skills/refactor-arch/` e `.agents/skills/refactor-arch/`). O conteúdo (SKILL.md + 5 arquivos de referência) é o mesmo; só muda o local. Antes da unificação descrita mais abaixo, a cópia do Codex tinha pequenos ajustes de texto (por exemplo, a regra "nunca modifique a pasta `.claude/`" virou "nunca modifique os arquivos da própria skill"); na unificação final, as seis cópias (3 projetos × `.claude` e `.agents`) ficaram idênticas, conferido por hash.
- **Exemplos do playbook:** durante a execução nos projetos 2 e 3, troquei no playbook alguns valores de exemplo que pareciam segredos reais (como `pk_live_...`) por placeholders `EXAMPLE_...` (commit `docs: sanitize refactoring playbook example`). Na reexecução do projeto 1, a skill foi unificada: as cópias dos três projetos ficaram idênticas, já com esses placeholders.
- **Reexecução do projeto 1 (retorno da correção):** o retorno apontou que, na primeira execução, o `/admin/query` (CRITICAL) só ganhou o `require_admin` na frente, e a função `executar_sql` continuou executando o SQL recebido. A causa estava na skill: o PB-06 do playbook mandava proteger com token a rota que executa SQL, e a Fase 3 aplicava só parte da recomendação do achado. Corrigi o PB-06 (endpoints que executam SQL ou comandos arbitrários devem ser eliminados) e reforcei a Fase 3 (aplicar a recomendação de cada achado por inteiro e conferir isso na validação). Copiei a skill atualizada para os 3 projetos, voltei o `code-smells-project` ao código original (commit anterior à refatoração) e rodei a skill de novo, agora no Codex, porque o limite do Cursor só renova em 16/12/2026. O novo relatório substituiu o anterior (o antigo continua no histórico do Git), e `/admin/query` e `executar_sql` não existem mais no código.

Isso fez parte do aprendizado: a skill é só Markdown, então migrar de ferramenta custou apenas copiar a pasta para o caminho que o outro agente lê.

---

## 2. Análise Manual

Antes de criar a skill, li o código dos três projetos e documentei os problemas. O detalhamento completo (com descrição e impacto de cada achado) está em [`analise_manual.md`](analise_manual.md). Os números de linha são aproximados.

### Projeto 1 — `code-smells-project` (Python/Flask) — 13 achados

**Arquitetura encontrada:** `app.py` mistura configuração, rotas e endpoints administrativos; `controllers.py` mistura validação, regra de negócio e notificações; `models.py` mistura SQL, regra de negócio e montagem de respostas; `database.py` mantém uma conexão global.

| Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|
| CRITICAL | `/admin/reset-db` apaga o banco sem autenticação | `app.py:47-57` | Qualquer pessoa destrói todos os dados com uma chamada |
| CRITICAL | `/admin/query` executa qualquer SQL enviado pelo cliente | `app.py:59-78` | Permite ler, alterar ou apagar qualquer dado, inclusive senhas |
| CRITICAL | SQL Injection por concatenação de strings | `models.py` (várias linhas) | Permite burlar o login (`' OR '1'='1' --`) e acessar/destruir dados |
| HIGH | `SECRET_KEY` no código, debug ligado e segredo exposto em `/health` | `app.py:7-8, 88`; `controllers.py:286-289` | Vaza a chave e o debug do Flask pode permitir execução remota de código |
| HIGH | Senhas salvas em texto puro | `database.py:25-33`; `models.py:109-129` | Vazamento do banco expõe todas as senhas |
| HIGH | API devolve a senha dos usuários | `models.py:83, 99` | Qualquer pessoa lista email e senha de todos |
| MEDIUM | N+1 ao listar pedidos | `models.py:187-231` | Centenas de queries onde um JOIN resolveria |
| MEDIUM | Notificações dentro do controller e cancelamento que não devolve estoque | `controllers.py:208-250` | Regra de negócio no lugar errado e bug funcional |
| MEDIUM | Criação de pedido sem transação e sem validar quantidade | `models.py:133-169` | Dados pela metade em caso de falha; quantidade negativa aumenta o estoque |
| MEDIUM | Validação duplicada e inconsistente entre criar e atualizar produto | `controllers.py:43-90` | Dá para atualizar para um estado que a criação não aceitaria |
| LOW | Números mágicos no desconto do relatório | `models.py:256-262` | Regra impossível de entender ou alterar com segurança |
| LOW | `print()` como log, inclusive com e-mail do usuário | `controllers.py` (várias) | Sem níveis de log e com vazamento de dados pessoais |
| LOW | Código repetido na montagem do dicionário de produto | `models.py:12-40, ~303` | Mudança de campo exige editar vários lugares |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express) — 12 achados

**Arquitetura encontrada:** `app.js` só inicia o servidor; `AppManager.js` é uma classe única que cria o banco, define as rotas e contém a regra de negócio; `utils.js` guarda configuração, cache global e uma função de "hash".

| Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|
| CRITICAL | Credenciais (senha do banco, chave `pk_live_...`, SMTP) escritas no código | `utils.js:1-7` | Ficam no histórico do Git mesmo depois de removidas |
| CRITICAL | Número do cartão e chave do gateway impressos no log | `AppManager.js:45` | Dado de cartão em log viola o PCI-DSS |
| HIGH | "Hash" de senha falso (`badCrypto`) e senha padrão `123456` | `utils.js:17-23`; `AppManager.js:18, 68` | Senhas com o mesmo começo geram o mesmo "hash" |
| HIGH | Rotas administrativas e de exclusão sem autenticação | `AppManager.js:80, 130` | Qualquer pessoa vê dados financeiros e apaga usuários |
| HIGH | God Class `AppManager` | `AppManager.js:4-138` | Impossível testar ou reaproveitar qualquer parte isolada |
| MEDIUM | N+1 e callbacks aninhados (6 níveis) no relatório financeiro | `AppManager.js:80-128` | Lento e fácil de errar (a resposta pode nunca ser enviada) |
| MEDIUM | Checkout sem transação (cria usuário antes de confirmar o pagamento) | `AppManager.js:43-78` | Banco inconsistente se algo falhar no meio |
| MEDIUM | Exclusão de usuário deixa dados órfãos e ignora erros | `AppManager.js:130-136` | Relatórios com "Unknown" e dados financeiros sem dono |
| MEDIUM | Estado global mutável e variáveis sem uso | `utils.js:9-15` | Cache que só cresce e dificulta testes |
| LOW | Nomes de variáveis e campos pouco claros (`u`, `e`, `p`, `usr`, `eml`) | `AppManager.js:29-33` | Atrapalha leitura e documentação da API |
| LOW | Mensagens de resposta inconsistentes | `AppManager.js` (várias) | Cliente da API não tem padrão de erro; mensagens internas ajudam atacantes |
| LOW | Valores fixos no código (`"PAID"`, `"123456"`, 10.000 repetições) | `AppManager.js:46, 68`; `utils.js:19` | Difíceis de achar e alterar com segurança |

### Projeto 3 — `task-manager-api` (Python/Flask) — 14 achados

**Arquitetura encontrada:** já existem `models/`, `routes/`, `services/` e `utils/`, mas só na aparência: as rotas concentram validação, regra de negócio e consultas, e `services/` e `utils/` quase não são usados.

| Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|
| CRITICAL | Autenticação falsa (`fake-jwt-token-<id>`) e nenhuma rota protegida | `routes/user_routes.py:185-211` | Na prática a API não tem controle de acesso |
| CRITICAL | Segredos no código, `debug=True` e CORS aberto | `app.py:13, 15, 34`; `notification_service.py:9-10` | Credenciais expostas e risco de execução remota de código |
| HIGH | Cliente escolhe o próprio `role` e `active` | `routes/user_routes.py:52, 71-125` | Qualquer pessoa vira administrador |
| HIGH | Senhas com MD5 sem sal e mínimo de 4 caracteres | `models/user.py:27-32` | Hash quebrado em segundos |
| HIGH | Hash da senha devolvido nas respostas | `models/user.py:21`; `user_routes.py` | Facilita descobrir a senha real |
| HIGH | Rotas "gordas", sem camada de serviço, categorias dentro de `report_routes.py` | `routes/*.py`; `services/` | Separação em pastas só de fachada; regra de negócio não testável |
| MEDIUM | N+1 em listagens e relatórios | `task_routes.py:41-57`; `report_routes.py:55-68` | Consultas crescem com os dados |
| MEDIUM | Regra de "tarefa atrasada" copiada em 6 lugares | `task_routes.py`, `user_routes.py`, `report_routes.py` | Mudança exige editar 6 lugares; `Task.is_overdue()` existe e não é usado |
| MEDIUM | Validação duplicada que pode causar erro 500 | `task_routes.py`, `user_routes.py`, `report_routes.py` | Tipo errado vira 500 em vez de 400 |
| MEDIUM | Listagens sem paginação | `task_routes.py:14, 266`; `user_routes.py:12` | Respostas lentas e pesadas |
| MEDIUM | Código morto (helpers, `NotificationService`, validações do model) | `utils/helpers.py`; `services/notification_service.py` | Parece que há validações e notificações, mas ninguém as chama |
| LOW | `except:` genérico e `print()` como log | `task_routes.py`, `user_routes.py` | Esconde falhas reais |
| LOW | Listas e limites repetidos (status, papéis, prioridade) | `task_routes.py:110, 177`; `models/task.py:39` | Novo status exige editar vários lugares |
| LOW | Imports e dependências sem uso | `task_routes.py:7`; `requirements.txt` | Polui o código e amplia a superfície de dependências |

**O que isso me ensinou para a skill:** os mesmos padrões se repetem nos três projetos, independente da linguagem (segredos no código, senha mal protegida, rotas sem autenticação, SQL sem parâmetro, N+1, falta de transação, God Class/rotas gordas, `print` como log). Isso guiou o catálogo de anti-patterns.

---

## 3. Construção da Skill

### Estrutura

```
.claude/skills/refactor-arch/          (e .agents/skills/refactor-arch/ nos três projetos, para o Codex)
├── SKILL.md
└── references/
    ├── project-analysis.md            # Fase 1: heurísticas de linguagem, framework, banco e arquitetura
    ├── anti-patterns-catalog.md       # Fase 2: 24 anti-patterns (AP-01 a AP-24) com sinais de detecção
    ├── audit-report-template.md       # Fase 2: formato padronizado do relatório
    ├── mvc-architecture-guidelines.md # Fase 3: regras do MVC alvo e validação obrigatória
    └── refactoring-playbook.md        # Fase 3: 15 padrões de transformação (PB-01 a PB-15) com antes/depois
```

### Decisões de design

- **`SKILL.md` como prompt de orquestração, referências como conhecimento.** O `SKILL.md` define só o fluxo (3 fases, regras gerais e situações comuns). Todo o conhecimento de domínio fica em `references/`, e a skill lê cada arquivo no início da fase que o usa. Assim o `SKILL.md` fica curto e fácil de manter.
- **Fases sequenciais com portões de segurança.** As Fases 1 e 2 são **somente leitura** (a única escrita permitida é salvar o relatório). A Fase 2 termina com a pergunta "Deseja prosseguir com a Fase 3? [s/n]" e a skill **não altera nenhum arquivo do projeto** sem resposta afirmativa. Se eu pedir ajustes, ela atualiza o relatório e pergunta de novo.
- **Evidência obrigatória.** Todo achado precisa de arquivo e linhas reais, conferidos lendo o arquivo. A skill é instruída a nunca inventar linhas nem problemas.
- **Refatoração conservadora.** A Fase 3 aplica **somente** os padrões (PB-xx) dos achados que eu confirmei, prefere **mover** código a reescrevê-lo, preserva URLs, métodos e formato das respostas e **não faz `git commit`** (eu reviso com `git diff` e commito).
- **Recomendação aplicada por inteiro.** Se a recomendação do achado é remover ou eliminar algo (por exemplo, um endpoint que executa SQL arbitrário), a Fase 3 remove em vez de apenas proteger, e a validação confere que o código apontado deixou de existir. Essa regra veio do retorno da correção (ver seção 1).
- **Validação obrigatória.** Antes de refatorar, a skill registra uma linha de base (boot e resposta dos endpoints GET). Depois, valida: boot sem erros, endpoints respondendo como na linha de base, rotas protegidas com e sem token e nova busca pelos sinais dos achados CRITICAL e HIGH. Rotas destrutivas nunca são chamadas com credenciais válidas.
- **Adaptação ao nível de organização.** Em projeto parcialmente organizado (como o `task-manager-api`), a skill reaproveita as pastas existentes em vez de recriar tudo.
- **Relatórios na raiz do repositório.** A skill salva o relatório em `reports/audit-project-<N>.md` na raiz (descoberta com `git rev-parse --show-toplevel`).

### Anti-patterns do catálogo e por quê

O catálogo tem **24 anti-patterns** (o mínimo exigido era 8), distribuídos por severidade, cada um com sinais de detecção acionáveis (como "query SQL montada com `+` ou f-string"), em vez de descrições vagas:

| Severidade | Anti-patterns |
|---|---|
| CRITICAL | AP-01 SQL Injection · AP-02 Credenciais no código · AP-03 Rotas sensíveis sem autenticação (ou autenticação falsa) · AP-04 Dados sensíveis em respostas ou logs |
| HIGH | AP-05 Senha armazenada de forma insegura · AP-06 God Class/Module · AP-07 Lógica de negócio e acesso a dados em rotas/controllers · AP-08 Escalada de privilégio por dado do cliente · AP-09 Configuração de execução insegura |
| MEDIUM | AP-10 Estado global mutável · AP-11 N+1 · AP-12 Operação multi-passo sem transação · AP-13 Regra/validação duplicada · AP-14 Tratamento de erros inadequado · AP-15 Listagem sem paginação · AP-16 Callback hell · AP-17 Falta de integridade referencial · AP-18 Código morto · **AP-19 APIs obsoletas (deprecated)** |
| LOW | AP-20 Números e textos mágicos · AP-21 Nomes pouco descritivos · AP-22 `print`/`console.log` como log · AP-23 Imports e dependências sem uso · AP-24 Montagem manual e repetida de respostas |

**Por que esses:** saíram diretamente da minha análise manual (seção 2): cada problema que encontrei virou um anti-pattern geral, formulado sem depender de linguagem. O **AP-19** atende ao requisito de detecção de APIs obsoletas: a skill confere as versões das dependências e procura usos como `before_first_request`, `datetime.utcnow()` e `Model.query.get` (Python) e equivalentes em Node.

O **playbook** tem **15 padrões de transformação** (o mínimo era 8), com exemplos antes/depois em Python e Node.js. Exemplos: PB-01 consultas parametrizadas, PB-03 hash de senha seguro, PB-05 separar em camadas, PB-06 autenticação/autorização, PB-07 eliminar N+1, PB-08 transações e integridade, PB-11 callbacks para async/await.

### Como garanti que a skill é agnóstica de tecnologia

- Os anti-patterns são descritos por **comportamento** (ex.: "valor recebido do cliente concatenado em consulta"), não por sintaxe de uma linguagem.
- Os **sinais de detecção** e os **exemplos do playbook** trazem Python e Node.js lado a lado, e o `project-analysis.md` ensina a detectar a stack lendo arquivos de manifesto (`requirements.txt`, `package.json`, etc.) em vez de assumir.
- O `SKILL.md` proíbe assumir linguagem, framework ou nome do projeto: "tudo que você afirmar deve vir do código que você leu".
- Testei a mesma skill em três cenários: monolito Python (projeto 1), monolito Node.js (projeto 2) e Python parcialmente organizado (projeto 3).

### Desafios encontrados e como resolvi

| Desafio | Como resolvi |
|---|---|
| Poucos problemas na primeira análise manual | Reli os arquivos com ajuda de revisão e completei até 12–14 achados por projeto |
| O Claude Code exigiu plano pago para logar | Usei o agente do Cursor, que lê a skill de `.claude/skills/` |
| O Cursor não reconhecia a skill com a pasta raiz do repositório aberta | Abri a pasta do projeto (`code-smells-project`) como workspace; a skill passou a aparecer como `/refactor-arch` |
| Limite do plano gratuito do Cursor durante a Fase 3 do projeto 1 | Validei o resultado por fora do agente e depois migrei para o Codex nos projetos 2 e 3 (ver [seção 1](#1-nota-sobre-as-ferramentas-usadas)) |
| O Codex lê skills de outra pasta | Copiei a skill para `.agents/skills/refactor-arch/` |
| Exemplos de segredos no playbook parecendo credenciais reais | Troquei por placeholders `EXAMPLE_...` |
| Windows/PowerShell | Incluí no `SKILL.md` a regra de usar `curl.exe`/`Invoke-RestMethod` e `$env:NOME="valor"` |
| Retorno da correção: `/admin/query` só foi protegido com token, e a função `executar_sql` continuou no código | Corrigi o PB-06 do playbook (eliminar endpoints que executam SQL arbitrário), reforcei a Fase 3 (aplicar a recomendação de cada achado por inteiro e conferir na validação), repliquei a skill nos 3 projetos e rodei de novo no projeto 1 |
| Limite do Cursor ainda ativo na reexecução do projeto 1 | Usei o Codex (extensão no Cursor) com a skill copiada para `.agents/skills/refactor-arch/` |

---

## 4. Resultados

### Resumo dos relatórios de auditoria

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total | Relatório |
|---|---:|---:|---:|---:|---:|---|
| 1 — `code-smells-project` | 2 | 5 | 4 | 0 | **11** | [`reports/audit-project-1.md`](reports/audit-project-1.md) |
| 2 — `ecommerce-api-legacy` | 0 | 5 | 4 | 1 | **10** | [`reports/audit-project-2.md`](reports/audit-project-2.md) |
| 3 — `task-manager-api` | 1 | 4 | 2 | 2 | **9** | [`reports/audit-project-3.md`](reports/audit-project-3.md) |

Os três atingem o mínimo de 5 achados com pelo menos 1 CRITICAL ou HIGH. O projeto 1 foi executado duas vezes; a tabela mostra a reexecução (a primeira, com 18 achados, está no histórico do Git).

### Comparação antes/depois

**Projeto 1 — `code-smells-project`** (4 arquivos, ~780 linhas → 31 arquivos Python, ~800 linhas)

```
ANTES                         DEPOIS
├── app.py                    ├── app.py                (entry point)
├── controllers.py            ├── config.py             (configuração por variáveis de ambiente)
├── database.py               ├── database.py
└── models.py                 ├── routes/               (admin, health, pedidos, produtos, usuarios)
                              ├── controllers/          (mesmos domínios)
                              ├── services/             (regras de negócio)
                              ├── models/               (pedidos, produtos, usuarios)
                              ├── middlewares/          (auth.py, errors.py)
                              ├── utils/                (errors, pagination)
                              └── .env.example
```

**Projeto 2 — `ecommerce-api-legacy`** (3 arquivos, ~180 linhas → 22 arquivos JS, ~450 linhas)

```
ANTES                         DEPOIS
src/                          src/
├── app.js                    ├── app.js                (composition root)
├── AppManager.js (God Class) ├── config/index.js
└── utils.js                  ├── database/             (conexão, schema, seeds, transação)
                              ├── routes/
                              ├── controllers/          (checkout, relatório financeiro, usuário)
                              ├── services/             (checkout, relatório financeiro, usuário)
                              ├── models/               (usuário, curso, matrícula, pagamento, auditoria)
                              ├── middlewares/requireAdmin.js
                              └── utils/                (logger.js, password.js)
```

**Projeto 3 — `task-manager-api`** (15 arquivos, ~970 linhas → 29 arquivos Python, ~1.670 linhas, incluindo testes)

```
ANTES                         DEPOIS
├── app.py                    ├── app.py                (fábrica create_app)
├── database.py               ├── config.py             (novo)
├── seed.py                   ├── database.py / seed.py
├── models/                   ├── models/               (sem senha em to_dict)
├── routes/ (rotas "gordas")  ├── routes/               (só URLs e métodos)
├── services/ (1 classe)      ├── controllers/          (novo: validação e resposta HTTP)
└── utils/ (código morto)     ├── services/             (task, user, category, report, pagination)
                              ├── middlewares/auth.py   (novo: token assinado e papéis)
                              ├── utils/
                              └── tests/test_auth_pagination.py
```

### Checklist de validação

Legenda: `[x]` verificado nos arquivos do repositório ou nos relatórios; `[ ]` não atendido ou ainda sem evidência (explicado na nota).

#### Projeto 1 — `code-smells-project`

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente
- [x] Framework detectado corretamente
- [x] Domínio da aplicação descrito corretamente
- [x] Número de arquivos analisados condiz com a realidade (4 arquivos)

**Fase 2 — Auditoria**
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados (11, na reexecução)
- [ ] Detecção de APIs deprecated incluída *(o relatório da reexecução não traz a seção de APIs obsoletas; a verificação foi feita por mim, ver observações)*
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (`config.py` + `.env.example`)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado (`middlewares/errors.py`, `utils/errors.py`)
- [x] Entry point claro (`app.py`)
- [x] Aplicação inicia sem erros
- [x] Endpoints originais respondem corretamente (reexecução: o Codex validou com banco temporário 18 combinações de método e rota e 9 casos inválidos ou de remoção, e conferi manualmente com `curl.exe`; a linha de base dos endpoints não foi registrada antes da refatoração, ver limitações)

#### Projeto 2 — `ecommerce-api-legacy`

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente (JavaScript/Node.js)
- [x] Framework detectado corretamente (Express 4.18.2, sqlite3 5.1.6)
- [ ] Domínio da aplicação descrito corretamente *(não aparece no relatório; conferir no log da Fase 1)*
- [x] Número de arquivos analisados condiz com a realidade (3 arquivos)

**Fase 2 — Auditoria**
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (HIGH → LOW; o relatório não tem CRITICAL)
- [x] Mínimo de 5 findings identificados (10)
- [x] Detecção de APIs deprecated incluída (seção "APIs obsoletas": nenhum uso encontrado)
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue padrão MVC
- [x] Configuração extraída para módulo de config (`src/config/index.js`)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [x] Error handling centralizado (middleware de erro em `src/app.js`)
- [x] Entry point claro (`src/app.js`)
- [x] Aplicação inicia sem erros (log abaixo)
- [x] Endpoints originais respondem corretamente (checkout e relatório financeiro testados; log abaixo)

#### Projeto 3 — `task-manager-api`

**Fase 1 — Análise**
- [x] Linguagem detectada corretamente (Python)
- [x] Framework detectado corretamente (Flask 3.0.0 + Flask-SQLAlchemy 3.1.1)
- [ ] Domínio da aplicação descrito corretamente *(não aparece no relatório; conferir no log da Fase 1)*
- [x] Número de arquivos analisados condiz com a realidade (15 arquivos)

**Fase 2 — Auditoria**
- [x] Relatório segue o template definido nos arquivos de referência
- [x] Cada finding tem arquivo e linhas exatos
- [x] Findings ordenados por severidade (CRITICAL → LOW)
- [x] Mínimo de 5 findings identificados (9)
- [ ] Detecção de APIs deprecated incluída *(o relatório não tem a seção; o código ainda usa `datetime.utcnow()`, ver observações)*
- [x] Skill pausa e pede confirmação antes da Fase 3

**Fase 3 — Refatoração**
- [x] Estrutura de diretórios segue padrão MVC (camadas existentes reaproveitadas, mais `controllers/`, `middlewares/` e `config.py`)
- [x] Configuração extraída para módulo de config (`config.py`)
- [x] Models criados para abstrair dados
- [x] Views/Routes separadas para visualização ou roteamento
- [x] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado *(não há handler global no `app.py`; AP-14 não foi apontado na auditoria)*
- [x] Entry point claro (`app.py` com `create_app`)
- [x] Aplicação inicia sem erros (registrado no encerramento da Fase 3 do relatório)
- [x] Endpoints originais respondem corretamente (registrado no relatório; regressão em `tests/test_auth_pagination.py`)

### Logs e screenshots das aplicações rodando

Testes dos projetos 2 e 3 feitos em 06/12/2026, e do projeto 1 refeitos em 10/12/2026 (depois da reexecução), no Windows (PowerShell), com `curl.exe` (Python 3.14.6 e Node.js v24).

#### Projeto 1 — `code-smells-project` (reexecução)

```
> $env:ADMIN_TOKEN = "teste123"
> py app.py
INFO __main__: Servidor iniciado em http://127.0.0.1:5000
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000

> curl.exe -i http://127.0.0.1:5000/health
HTTP/1.1 200 OK
{"database":"connected","status":"ok"}

> curl.exe -i http://127.0.0.1:5000/produtos
HTTP/1.1 200 OK
{"dados":[{"ativo":1,"categoria":"informatica", ... "nome":"Notebook Gamer","preco":5999.99}, ...],"sucesso":true}

> curl.exe -i -X POST http://127.0.0.1:5000/admin/reset-db        (sem token)
HTTP/1.1 401 UNAUTHORIZED
{"erro":"Não autorizado"}

> curl.exe -i -X POST http://127.0.0.1:5000/admin/query ...        (rota removida)
HTTP/1.1 404 NOT FOUND
{"erro":"The requested URL was not found on the server. ..."}
```

O ponto do retorno da correção está resolvido: `/admin/query` agora responde 404 porque a rota deixou de existir, e a busca por `executar_sql` e `admin/query` nos arquivos `.py` e `.md` do projeto (fora de `.claude`, `.agents` e `reports`) não encontrou ocorrências. A rota `/admin/reset-db` recusa chamadas sem token. O `/health` passou a devolver só o estado da aplicação e do banco (não expõe mais a chave secreta, o modo debug nem o caminho do banco, e os campos `counts` e `versao` da versão anterior deixaram de existir). O debug está desligado por padrão.

#### Projeto 2 — `ecommerce-api-legacy`

```
> $env:ADMIN_TOKEN = "teste123"
> npm start
{"level":"info","message":"LMS rodando na porta 3000","timestamp":"2026-12-06T16:08:04.460Z"}

> curl.exe -i -H "X-Admin-Token: teste123" http://localhost:3000/api/admin/financial-report
HTTP/1.1 200 OK
[{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":0,"students":[]}]

> curl.exe -i http://localhost:3000/api/admin/financial-report    (sem token)
HTTP/1.1 401 Unauthorized
Não autorizado

> curl.exe -i -X POST http://localhost:3000/api/checkout -H "Content-Type: application/json" -d '{"usr":"Guilherme","eml":"gui@fullcycle.com.br","pwd":"senhaforte","c_id":2,"card":"4111222233334444"}'
HTTP/1.1 200 OK
{"msg":"Sucesso","enrollment_id":2}
```

O relatório financeiro só responde com o token de administrador, e o checkout continua funcionando.

#### Projeto 3 — `task-manager-api`

```
> py app.py
 * Running on http://127.0.0.1:5000

> curl.exe -i http://127.0.0.1:5000/health
HTTP/1.1 200 OK
{"status":"ok","timestamp":"2026-12-06 13:49:51.587816"}

> curl.exe -i http://127.0.0.1:5000/tasks                         (sem token)
HTTP/1.1 401 UNAUTHORIZED
{"error":"Não autorizado"}

> curl.exe -i -X POST http://127.0.0.1:5000/users -H "Content-Type: application/json" -d '{"name":"Teste","email":"teste@teste.com","password":"senhaforte1234"}'
HTTP/1.1 201 CREATED
{"active":true,"created_at":"2026-12-06 17:50:37.157534","email":"teste@teste.com","id":1,"name":"Teste","role":"user"}

> curl.exe -i -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" -d '{"email":"teste@teste.com","password":"senhaforte1234"}'
HTTP/1.1 200 OK
{"message":"Login realizado com sucesso","token":"eyJ1c2VyX2lkIjoxfQ.axWggQ.kPUi...","user":{ ... "role":"user"}}

> curl.exe -i http://127.0.0.1:5000/tasks -H "Authorization: Bearer <token>"
HTTP/1.1 200 OK
[]
```

As rotas de tarefas exigem token (`401` sem ele, `200` com ele). O cadastro e o login não devolvem a senha nem o hash, e o token agora é assinado (antes era o texto fixo `fake-jwt-token-<id>`). Os testes automatizados do projeto estão em `tests/test_auth_pagination.py`.

> Observação: nos exemplos acima os comandos foram simplificados para leitura. No PowerShell, as aspas internas do JSON precisam ser escapadas (por exemplo, `\`"usr\`":\`"Guilherme\`"`).

### Observações sobre o comportamento da skill em stacks diferentes

- **Projeto 1 (monolito Python):** foi o caso mais "óbvio" para o catálogo. Na primeira execução (Cursor) gerou o maior relatório (18 achados, 4 CRITICAL); na reexecução (Codex, com a skill corrigida) gerou 11 achados (2 CRITICAL, 0 LOW). A mesma skill produziu relatórios de tamanhos diferentes com agentes diferentes, e em ambos o `/admin/query` aparece como CRITICAL. A Fase 3 criou a estrutura MVC do zero e, na reexecução, removeu o endpoint de SQL arbitrário por inteiro.
- **Projeto 2 (monolito Node.js):** a skill funcionou em outra linguagem sem mudar os arquivos de referência. Foi bem em segredos, rotas sem autenticação, God Class e N+1 com callbacks (AP-16). Porém classificou os segredos fixos como HIGH, e o relatório ficou com 10 achados e **0 CRITICAL**, bem abaixo da minha análise manual (12 achados, 2 CRITICAL): o número do cartão no log (que eu tinha como CRITICAL) não virou um achado próprio.
- **Projeto 3 (Python já organizado):** a skill reconheceu que a separação em pastas era só de fachada e acrescentou `controllers/`, `middlewares/` e serviços, em vez de recriar tudo. Teve o menor número de achados (9 contra 14 na análise manual).
- **APIs obsoletas (AP-19) no projeto 1:** o relatório da reexecução não trouxe a seção de APIs obsoletas, embora a skill peça essa verificação. Conferi manualmente com uma busca por `before_first_request`, `utcnow`, `.query.get(`, `JSON_AS_ASCII`, `json_encoder` e `JSONEncoder` no código original (commit `e91494f`) e no refatorado, e não houve ocorrências. Essa verificação é minha, não da skill.
- **Em geral:** a skill é mais confiável em segurança e estrutura do que em achados "pequenos" (código morto, validação duplicada, regra repetida), que ela encontrou menos que na análise manual.

### Limitações conhecidas

- **Projeto 3:** `datetime.utcnow()` (obsoleto desde o Python 3.12) continua em `controllers/task_controller.py`, `services/` e `seed.py`; a auditoria não gerou a seção de APIs obsoletas.
- **Projeto 3:** o CORS continua aberto até as origens permitidas serem definidas (documentado no README do projeto). Hashes MD5 já existentes não são migrados automaticamente (exigem redefinição de senha).
- **Projeto 1:** a primeira execução (Cursor) foi interrompida pelo limite de uso; a reexecução (Codex) concluiu as três fases. Nela, a linha de base dos endpoints não foi registrada antes da refatoração, então a validação confirma o comportamento depois das mudanças, mas não compara com os status anteriores. O relatório da reexecução também não traz a seção de APIs obsoletas (ver observações).
- **Projetos 2 e 3:** foram executados com a versão anterior da skill (antes da correção do PB-06 e da Fase 3). A correção foi replicada nas cópias dos três projetos, mas esses dois projetos não foram refatorados de novo; pela análise manual, nenhum deles tem endpoint que execute SQL arbitrário. A cópia do playbook em `.agents/` do projeto 3, que tinha problema de codificação de acentos, foi substituída pela versão unificada.

---

## 5. Como Executar

### Pré-requisitos

- Uma ferramenta agêntica com suporte a skills. Usei:
  - **Claude Code** (lê `.claude/skills/`; exige conta paga), ou
  - **Cursor** (agente; reconhece `.claude/skills/` quando a pasta do projeto é aberta como workspace), ou
  - **Codex** (lê `.agents/skills/`; funciona com conta gratuita do ChatGPT).
- **Python 3.10+** e `pip` (projetos 1 e 3).
- **Node.js** e `npm` (projeto 2). Testado com Node.js v24.
- **Git** (a skill salva os relatórios na raiz do repositório).
- Windows: use o PowerShell (a skill já adapta os comandos).

### Executar a skill em cada projeto

Abra **a pasta do projeto** (não a raiz do repositório) na ferramenta, para ela encontrar a skill. Informe o número do projeto para o relatório ser salvo com o nome certo.

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch 1"      # no Cursor ou no Codex: digite /refactor-arch 1 no chat do agente

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch 2"      # no Codex, a skill vem de .agents/skills/refactor-arch/

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch 3"
```

A skill roda a Fase 1, a Fase 2 e **para**, pedindo `[s/n]`. Leia o relatório e responda `s` para iniciar a Fase 3. O relatório fica em `reports/audit-project-<N>.md`, na raiz do repositório.

### Como validar que a refatoração funcionou

Depois da Fase 3, revise as mudanças com `git status` e `git diff` (a skill não faz commit) e rode cada aplicação.

**Projeto 1 (`code-smells-project`)**

```bash
pip install -r requirements.txt
python app.py                                   # sobe em http://127.0.0.1:5000
curl http://127.0.0.1:5000/health               # PowerShell: curl.exe ...
curl http://127.0.0.1:5000/produtos
# rotas /admin/* exigem o header X-Admin-Token (variável ADMIN_TOKEN); sem ele devem responder 401
```

**Projeto 2 (`ecommerce-api-legacy`)**

```bash
npm install
npm start                                       # sobe em http://localhost:3000
# PowerShell, com token para as rotas administrativas:
#   $env:ADMIN_TOKEN = "<valor-de-teste>"; npm start
# Teste as chamadas de api.http (POST /api/checkout, GET /api/admin/financial-report, DELETE /api/users/:id)
```

**Projeto 3 (`task-manager-api`)**

```bash
pip install -r requirements.txt
python -m unittest tests.test_auth_pagination   # testes de regressão (ajuste se usar pytest)
# Para popular o banco: defina SEED_ADMIN_PASSWORD e SEED_USER_PASSWORD (12+ caracteres) e rode: python seed.py
python app.py                                   # sobe em http://127.0.0.1:5000
```

O que conferir em todos: a aplicação inicia sem erros, os endpoints originais respondem como antes, as rotas protegidas respondem `401` sem token e nenhum segredo aparece no código (`.env.example` lista só os nomes das variáveis).

---

## 6. Estrutura do repositório

```
.
├── README.md
├── analise_manual.md                     # análise manual completa dos 3 projetos
├── reports/
│   ├── audit-project-1.md
│   ├── audit-project-2.md
│   └── audit-project-3.md
├── code-smells-project/                  # Projeto 1 (refatorado)
│   ├── .claude/skills/refactor-arch/
│   └── .agents/skills/refactor-arch/     # cópia para o Codex
├── ecommerce-api-legacy/                 # Projeto 2 (refatorado)
│   ├── .claude/skills/refactor-arch/
│   └── .agents/skills/refactor-arch/     # cópia para o Codex
└── task-manager-api/                     # Projeto 3 (refatorado)
    ├── .claude/skills/refactor-arch/
    └── .agents/skills/refactor-arch/     # cópia para o Codex
```
