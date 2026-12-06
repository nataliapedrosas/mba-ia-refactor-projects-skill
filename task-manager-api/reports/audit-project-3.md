================================
RELATÓRIO DE AUDITORIA ARQUITETURAL
================================
Projeto:   task-manager-api
Stack:     Python (versão não identificada) + Flask 3.0.0 + SQLite / Flask-SQLAlchemy 3.1.1
Data:      05/12/2026
Arquivos analisados: 15 arquivos de código, ~969 linhas

## Resumo
| Severidade | Quantidade |
|---|---|
| CRITICAL | 1 |
| HIGH     | 4 |
| MEDIUM   | 2 |
| LOW      | 2 |
| Total    | 9 |

## Achados

### [CRITICAL] AP-04: Hash de senha exposto nas respostas
Arquivo: models/user.py:16-25
O que é: `to_dict()` inclui o campo `password`; as rotas de detalhe e criação de usuário e o login devolvem esse dicionário em JSON. O valor atual é um hash, mas continua sendo material de autenticação.
Por que importa: qualquer consumidor autorizado ou não das rotas públicas pode obter hashes e tentar quebrá-los offline; no login, isso ocorre junto com uma autenticação falsa.
Como corrigir: remover `password` de toda serialização de usuário e usar um serializer de saída com campos explicitamente permitidos (PB-04).

### [HIGH] AP-03: Rotas de alteração sem autenticação real
Arquivo: routes/user_routes.py:10-10,27-28,42-43,92-93,134-135,185-186; routes/task_routes.py:11-12,85-86,156-157,225-226; routes/report_routes.py:12-13,103-104,167-168,190-191,211-212
O que é: as rotas de leitura e escrita são registradas sem middleware/decorator de autenticação; o login retorna em `routes/user_routes.py:207-211` o texto `fake-jwt-token-<id>`, sem emissão ou validação de token assinado.
Por que importa: clientes podem ler, criar, alterar e excluir usuários, tasks e categorias sem comprovar identidade; o token apresentado não protege as operações.
Como corrigir: implementar autenticação com token assinado e exigir autorização nas rotas conforme o recurso e o papel do usuário (PB-06).

### [HIGH] AP-08: Cliente pode atribuir privilégios administrativos
Arquivo: routes/user_routes.py:49-52,71-78,119-125
O que é: criação aceita `role` do corpo e atualização aceita `role` e `active`; não há autenticação ou verificação do papel de quem solicita essas alterações.
Por que importa: qualquer cliente pode criar ou promover uma conta para `admin` e ativar contas, ampliando acesso indevidamente.
Como corrigir: definir papel e estado inicial no servidor e permitir mudanças privilegiadas apenas a um administrador autenticado (PB-06).

### [HIGH] AP-05: Senhas protegidas com MD5 sem sal
Arquivo: models/user.py:27-32
O que é: `set_password` e `check_password` usam MD5 diretamente e sem salt.
Por que importa: MD5 é rápido e inadequado para armazenamento de senhas, facilitando ataques de tentativa offline caso os hashes sejam obtidos.
Como corrigir: usar uma função própria para senhas, com salt e custo configurável, como Argon2id, scrypt ou bcrypt (PB-03).

### [HIGH] AP-02: Credencial SMTP escrita no código
Arquivo: services/notification_service.py:7-10
O que é: host, usuário e senha SMTP estão definidos como literais na classe, incluindo uma senha fraca em texto claro.
Por que importa: quem acessa o repositório pode obter a credencial e tentar usá-la para enviar mensagens ou acessar a conta configurada.
Como corrigir: carregar credenciais de variáveis de ambiente/gerenciador de segredos e rotacionar qualquer credencial real que tenha sido exposta (PB-02).

### [MEDIUM] AP-11: Consultas N+1 na listagem de tasks
Arquivo: routes/task_routes.py:14-16,41-55
O que é: depois de carregar todas as tasks, a rota consulta usuário e categoria separadamente para cada item.
Por que importa: a quantidade de consultas cresce com o número de tasks, aumentando latência e carga no banco.
Como corrigir: carregar relações com eager loading ou buscar os dados relacionados em lote (PB-07).

### [MEDIUM] AP-15: Endpoints de listagem sem paginação
Arquivo: routes/task_routes.py:11-15,240-271,273-283; routes/user_routes.py:10-14,153-161; routes/report_routes.py:53-56,157-165
O que é: listagens usam `.all()` e não limitam nem paginam resultados; `/tasks` e `/tasks/search` incluem todos os registros retornados.
Por que importa: com o crescimento dos dados, essas rotas podem consumir memória e tempo excessivos e devolver respostas muito grandes.
Como corrigir: adicionar paginação com limites máximos e metadados de página, preservando os filtros existentes (PB-12).

### [LOW] AP-22: `print` usado para registrar eventos da aplicação
Arquivo: routes/task_routes.py:149-153,219,234; routes/user_routes.py:83,89,147; services/notification_service.py:21,24; utils/helpers.py:36-41
O que é: operações e erros da aplicação são registrados com chamadas diretas a `print`, sem níveis, configuração ou integração com o sistema de logging.
Por que importa: a saída fica difícil de filtrar e padronizar entre ambientes, o que atrapalha a leitura e manutenção dos registros operacionais.
Como corrigir: substituir os `print` por um logger configurado, usando níveis apropriados e evitando registrar dados desnecessários (PB-13).

### [LOW] AP-23: Imports e dependências declaradas sem uso
Arquivo: app.py:7; utils/helpers.py:3-7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8; requirements.txt:4-6
O que é: há imports sem uso, como `os`, `sys`, `json`, `time`, `hashlib`, `format_date` e `calculate_percentage`; `marshmallow`, `requests` e `python-dotenv` também aparecem nas dependências sem uso encontrado no código-fonte.
Por que importa: itens sem uso aumentam ruído e custo de manutenção e podem confundir sobre integrações ou capacidades realmente necessárias.
Como corrigir: remover imports e dependências não utilizados, mantendo apenas os que forem necessários ao comportamento da aplicação (PB-15).

## Plano da refatoração (Fase 3)
Estrutura proposta: manter `routes/`, `models/`, `services/` e `utils/`; acrescentar serviços de aplicação para usuários, tasks, categorias e relatórios, serializers dedicados e configuração centralizada; conservar `app.py` como fábrica/composição da aplicação e `database.py` para inicialização do ORM.
Principais mudanças:
- Remover senha/hash das respostas e adotar serialização explícita.
- Implementar emissão/validação de token e autorização por rota e papel.
- Substituir MD5 por hash de senha apropriado e retirar credenciais SMTP do código.
- Mover consultas e regras das rotas para serviços e otimizar carregamento de relações.
- Paginar listagens e preservar caminhos, métodos e formatos públicos quando compatível.
Itens que NÃO serão alterados: domínio, tabelas e comportamento funcional não relacionado aos achados; manter SQLite e os endpoints atuais, salvo ajustes estritamente necessários para aplicar os itens confirmados.

================================
Fase 2 concluída. Foram encontrados 9 achados (1 CRITICAL, 4 HIGH, 2 MEDIUM, 2 LOW).
Deseja prosseguir com a Fase 3 (refatoração)? [s/n]
================================

## Encerramento da Fase 3

As severidades, descricoes e contagem abaixo permanecem o registro original da Fase 2; esta secao registra apenas a resolucao.

| Achado | Situacao | Resolucao |
|---|---|---|
| AP-04 | Corrigido | `User.to_dict()` nao inclui senha/hash; criacao, detalhe e login usam a serializacao segura. |
| AP-03 | Corrigido | Leituras de usuarios e tarefas, consultas relacionadas e relatorios exigem token; relatorios e operacoes administrativas exigem papel admin. Cadastro/login e `/` e `/health` permanecem publicos como pontos de entrada. |
| AP-08 | Corrigido | Cadastro ignora `role` e `active`; alteracoes desses campos e operacoes administrativas exigem administrador autenticado. |
| AP-05 | Parcialmente corrigido | Novas senhas usam hash seguro do Werkzeug e minimo de 12 caracteres. Hashes MD5 existentes nao sao migrados automaticamente; exigem redefinicao ou recriacao, conforme documentado no README. |
| AP-02 | Corrigido | Credenciais SMTP sao lidas do ambiente e nao ha credencial SMTP literal no codigo. |
| AP-11 | Corrigido | Listagem de tarefas carrega usuario/categoria antecipadamente; consultas de produtividade e contagens usam agregacoes. |
| AP-15 | Corrigido | Listagens usam `page`/`per_page`, com maximo de 500 itens por pagina; `overdue.tasks` tambem fica limitado a 500, enquanto `overdue.count` preserva o total. |
| AP-22 | Corrigido | Eventos e erros usam logging em vez de `print`. |
| AP-23 | Corrigido | Imports e dependencias sem uso identificados na auditoria foram removidos. |

Validacao final: compilacao Python, inicializacao, autenticacao/autorizacao, paginacao, respostas dos endpoints e `git diff --check` foram executados. Testes de regressao: `tests/test_auth_pagination.py`.
