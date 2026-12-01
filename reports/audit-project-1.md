================================
RELATÓRIO DE AUDITORIA ARQUITETURAL
================================
Projeto:   code-smells-project
Stack:     Python + Flask 3.1.1 + SQLite (loja.db)
Data:      29/11/2026
Arquivos analisados: 4 arquivos de código, ~664 linhas

## Resumo
| Severidade | Quantidade |
|---|---|
| CRITICAL | 4 |
| HIGH     | 4 |
| MEDIUM   | 6 |
| LOW      | 4 |
| Total    | 18 |

## Achados

### [CRITICAL] AP-01: SQL Injection por concatenação de strings
Arquivo: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-166, 174, 188, 192, 220, 224, 279-281, 289-299; app.py:59-69
O que é: quase todas as consultas em `models.py` montam o SQL com `+` e valores vindos da aplicação/requisição; `/admin/query` executa literalmente o SQL enviado no JSON (`dados.get("sql")`).
Por que importa: um atacante pode ler, alterar ou apagar qualquer dado (incluindo bypass de login com `' OR '1'='1'`).
Como corrigir: usar sempre placeholders parametrizados (`?`) e remover a execução de SQL arbitrário (PB-01).

### [CRITICAL] AP-02: Credenciais e segredos escritos no código
Arquivo: app.py:7; controllers.py:289; database.py:75-78
O que é: `SECRET_KEY` está hardcoded como `"minha-chave-super-secreta-123"`; o mesmo valor reaparece no health; usuários seed usam senhas literais (`admin123`, `123456`, `senha123`).
Por que importa: qualquer pessoa com acesso ao repositório (ou ao `/health`) obtém o segredo e credenciais de exemplo reutilizáveis.
Como corrigir: ler segredos de variáveis de ambiente e documentar em `.env.example` (PB-02).

### [CRITICAL] AP-03: Rotas sensíveis sem autenticação
Arquivo: app.py:47-78; app.py:11-28 (rotas DELETE/PUT/POST sem middleware)
O que é: `/admin/reset-db` apaga todas as tabelas e `/admin/query` executa SQL arbitrário, ambos sem autenticação; mutações de produtos, pedidos e listagem de usuários também não exigem token.
Por que importa: qualquer cliente HTTP pode destruir o banco, executar SQL e alterar dados de produção.
Como corrigir: exigir autenticação/autorização nas rotas sensíveis e eliminar ou restringir drasticamente endpoints administrativos (PB-06).

### [CRITICAL] AP-04: Dados sensíveis expostos em respostas
Arquivo: models.py:79-86, 95-102; controllers.py:128-134, 264-290
O que é: `get_todos_usuarios` e `get_usuario_por_id` devolvem o campo `senha` em texto puro; `/health` retorna `secret_key`, `debug`, `db_path` e `ambiente`.
Por que importa: vazamento direto de credenciais e de configuração interna da aplicação.
Como corrigir: serializar usuários sem senha e restringir o payload de health a status mínimo (PB-04).

### [HIGH] AP-05: Armazenamento inseguro de senha
Arquivo: models.py:122-131, 105-120; database.py:75-83
O que é: senhas são gravadas e comparadas em texto puro (`INSERT ... senha` e `WHERE ... senha = '...'`), sem hash nem salt.
Por que importa: um vazamento do banco compromete imediatamente todas as contas.
Como corrigir: hashear com algoritmo moderno (ex.: werkzeug/bcrypt) e comparar hashes (PB-03).

### [HIGH] AP-06: God Module no ponto de entrada e no models
Arquivo: app.py:1-88; models.py:133-273
O que é: `app.py` mistura criação do app, registro de rotas, configuração e lógica administrativa com SQL; `models.py` concentra acesso a dados e regras (estoque, totais, descontos do relatório).
Por que importa: mudanças em um domínio quebram outros; o arquivo fica difícil de testar e evoluir.
Como corrigir: separar rotas, controllers, services e models/repositories (PB-05).

### [HIGH] AP-07: Lógica de negócio e SQL dentro de controllers
Arquivo: controllers.py:24-62, 188-220, 237-255, 264-290
O que é: controllers validam regras de produto, simulam notificações (email/SMS/push), atualizam status com efeitos colaterais e o `health_check` executa SQL direto; não existe camada `services/`.
Por que importa: a camada HTTP fica acoplada às regras e ao banco, impedindo reuso e testes isolados.
Como corrigir: extrair regras para services e deixar controllers só orquestrando request/response (PB-05).

### [HIGH] AP-09: Configuração de execução insegura
Arquivo: app.py:8-9, 88; controllers.py:286-289
O que é: `DEBUG = True` e `debug=True` fixos, `host="0.0.0.0"`, `CORS(app)` sem origem restrita e health marca `ambiente: producao` com debug ligado.
Por que importa: debug em produção vaza stack traces; CORS aberto e bind em todas as interfaces ampliam a superfície de ataque.
Como corrigir: configurar via ambiente (DEBUG, HOST, CORS_ORIGINS, DB_PATH) (PB-02).

### [MEDIUM] AP-10: Estado global mutável da conexão
Arquivo: database.py:4-10, 86
O que é: `db_connection` global compartilhada com `check_same_thread=False`.
Por que importa: em múltiplas threads/requests há risco de condições de corrida e estado inconsistente.
Como corrigir: obter conexão por request/contexto (ou factory) em vez de global (PB-05).

### [MEDIUM] AP-11: Consultas N+1 ao listar pedidos
Arquivo: models.py:171-201, 203-233
O que é: para cada pedido há `SELECT` em `itens_pedido` e, para cada item, outro `SELECT` em `produtos`.
Por que importa: a latência cresce com o volume de pedidos/itens.
Como corrigir: usar JOIN (ou eager load) em uma ou poucas consultas (PB-07).

### [MEDIUM] AP-12: Operação multi-passo sem rollback
Arquivo: models.py:133-169
O que é: `criar_pedido` insere pedido, itens e atualiza estoque em sequência e só faz `commit` no final, sem `try/except` com `rollback` se um passo falhar no meio.
Por que importa: falha parcial pode deixar pedido sem itens ou estoque inconsistente.
Como corrigir: envolver a operação em transação com rollback explícito (PB-08).

### [MEDIUM] AP-14: Tratamento de erros inadequado
Arquivo: controllers.py:10-12, 21-22, 60-62 (e padrão repetido até 292); app.py:77-78
O que é: quase todos os handlers capturam `Exception` genérica e devolvem `str(e)` ao cliente.
Por que importa: detalhes internos (SQL, paths) vazam e o cliente não recebe erros padronizados.
Como corrigir: mapear exceções de domínio para respostas HTTP padronizadas, sem detalhe interno (PB-09).

### [MEDIUM] AP-15: Listagens sem paginação
Arquivo: models.py:4-22, 72-87, 203-233; controllers.py:5-12, 128-134, 229-235
O que é: `SELECT * FROM produtos|usuarios|pedidos` sem `LIMIT`/`OFFSET` nas listagens.
Por que importa: com crescimento dos dados a API fica lenta e consome memória.
Como corrigir: adicionar paginação por query params (PB-12).

### [MEDIUM] AP-17: Falta de integridade referencial
Arquivo: database.py:14-53; models.py:65-70
O que é: tabelas criadas sem `FOREIGN KEY`; `deletar_produto` remove o produto sem tratar `itens_pedido` filhos.
Por que importa: pedidos podem apontar para produtos inexistentes e o banco fica inconsistente.
Como corrigir: declarar FKs e definir política ON DELETE / checagem antes de apagar (PB-08).

### [LOW] AP-20: Números mágicos nas regras de desconto
Arquivo: models.py:256-262
O que é: limiares `10000`/`5000`/`1000` e percentuais `0.1`/`0.05`/`0.02` soltos no relatório.
Por que importa: dificulta ajuste de regra de negócio e compreensão do código.
Como corrigir: extrair constantes nomeadas ou config (PB-10).

### [LOW] AP-22: Uso de print como log
Arquivo: app.py:56, 83-86; controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
O que é: eventos, erros e “notificações” são registrados com `print`.
Por que importa: sem níveis, correlação nem destino adequado de logs.
Como corrigir: usar o módulo `logging` (PB-13).

### [LOW] AP-23: Imports sem uso
Arquivo: models.py:2; database.py:2
O que é: `import sqlite3` em `models.py` e `import os` em `database.py` não são usados.
Por que importa: ruído e falsa dependência na leitura do arquivo.
Como corrigir: remover imports mortos (PB-15).

### [LOW] AP-24: Montagem manual e repetida de dicionários
Arquivo: models.py:12-21, 31-40, 79-86, 95-102, 178-199, 211-231, 304-313
O que é: o mesmo mapeamento campo a campo de `Row` → dict é repetido em várias funções.
Por que importa: alteração de campo exige editar muitos lugares e aumenta inconsistência (ex.: senha esquecida no serializer).
Como corrigir: centralizar serializers/`to_dict` por entidade (PB-04, PB-05).

### Observação (AP-19)
Versões checadas em `requirements.txt` (Flask 3.1.1, flask-cors 5.0.1). Não foram encontrados usos das APIs obsoletas listadas no catálogo (`before_first_request`, `datetime.utcnow`, `Model.query.get`, etc.).

## Plano da refatoração (Fase 3)
Estrutura proposta:
```
app.py
config.py
database.py
models/
  produto.py, usuario.py, pedido.py
controllers/  (ou routes/)
  produtos.py, usuarios.py, pedidos.py, health.py
services/
  produto_service.py, usuario_service.py, pedido_service.py, auth_service.py
utils/
  serializers.py, errors.py
.env.example
```
Principais mudanças:
- Parametrizar todo SQL e remover/proteger `/admin/query` e `/admin/reset-db`
- Extrair segredos e flags (DEBUG, CORS, DB) para ambiente
- Hash de senhas; nunca devolver senha nas respostas; health mínimo
- Criar camada services e mover regras/notificações/validações para lá
- Corrigir N+1, transações com rollback, FKs e paginação nas listagens
- Trocar `print` por logging e unificar serializers

Itens que NÃO serão alterados:
- URLs, métodos HTTP e formato geral das respostas públicas (`dados`/`sucesso`/`erro`)
- Domínio de negócio (produtos, usuários, pedidos, relatório)
- Banco SQLite como tecnologia (sem migração para outro SGBD)
- Pasta `.claude/`, arquivos `.db` existentes e `.env` reais

================================
Fase 2 concluída. Foram encontrados 18 achados (4 CRITICAL, 4 HIGH, 6 MEDIUM, 4 LOW).
Deseja prosseguir com a Fase 3 (refatoração)? [s/n]
================================
