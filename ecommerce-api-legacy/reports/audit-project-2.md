================================
RELATÓRIO DE AUDITORIA ARQUITETURAL
================================
Projeto:   ecommerce-api-legacy
Stack:     JavaScript (Node.js) + Express 4.18.2 + SQLite (sqlite3 5.1.6, banco em memória)
Data:      2026-12-05
Arquivos analisados: 3 arquivos de código, ~180 linhas

## Resumo
| Severidade | Quantidade |
|---|---|
| CRITICAL | 0 |
| HIGH     | 5 |
| MEDIUM   | 4 |
| LOW      | 1 |
| Total    | 10 |

## Achados

### [HIGH] AP-02: Segredos e credenciais fixos no código
Arquivo: src/utils.js:1-6
O que é: O objeto `config` contém usuário e senha de banco, uma chave de gateway com prefixo `pk_live_` e usuário SMTP como literais no código.
Por que importa: Se os valores forem válidos, sua exposição pode permitir acesso a serviços associados; além disso, literais com aparência de credenciais permanecem no histórico do Git. A validade não foi confirmada.
Como corrigir: Carregar configuração de variáveis de ambiente e remover/rotacionar os segredos expostos (PB-02). Os valores têm aparência de exemplos (incluindo usuário/email genéricos), e a auditoria não consegue confirmar se estão ativos; o achado registra a presença de literais com nomes de credencial e prefixo de chave live, não afirma que os serviços aceitam esses valores.

### [HIGH] AP-03: Rotas administrativas e de exclusão sem autenticação
Arquivo: src/AppManager.js:80-80,131-136
O que é: O relatório financeiro administrativo e a exclusão de usuário são registrados diretamente sem middleware ou verificação de identidade/autorização.
Por que importa: Qualquer cliente que alcance a API pode consultar dados financeiros e excluir usuários.
Como corrigir: Aplicar autenticação e autorização nas rotas sensíveis, com regras explícitas para administração (PB-06).

### [HIGH] AP-05: Armazenamento de senha com hash caseiro e senha padrão
Arquivo: src/utils.js:17-23; src/AppManager.js:68-69
O que é: `badCrypto` repete Base64 e trunca o resultado, sem algoritmo próprio para senhas; quando `pwd` falta, o cadastro usa a senha literal `123456` antes de aplicar esse hash.
Por que importa: O resultado não oferece proteção adequada contra recuperação de senhas e o valor padrão é previsível.
Como corrigir: Exigir senha válida e usar algoritmo de hash de senha resistente, com salt e parâmetros adequados (PB-03).

### [HIGH] AP-06: Módulo concentra responsabilidades de banco, rotas e negócio
Arquivo: src/AppManager.js:4-25,28-78,80-129,131-137
O que é: A classe cria a conexão, inicializa tabelas e seeds, registra endpoints e implementa checkout, relatório e exclusão no mesmo módulo.
Por que importa: Mudanças em persistência, HTTP ou regras de negócio ficam acopladas, elevando o risco e o custo de manutenção.
Como corrigir: Separar rotas/controllers, serviços de negócio e acesso a dados, mantendo a estrutura `src/` existente (PB-05).

### [HIGH] AP-07: Regras e acesso a dados dentro dos handlers HTTP
Arquivo: src/AppManager.js:28-78,80-129,131-136
O que é: Handlers consultam e gravam diretamente no banco, decidem status do pagamento, criam usuário/matrícula/pagamento e agregam relatório financeiro.
Por que importa: A lógica de negócio depende do ciclo de requisição e fica difícil de testar ou reutilizar sem Express e SQLite.
Como corrigir: Mover orquestração para serviços e persistência para repositórios/modelos, deixando handlers focados em entrada e resposta (PB-05).

### [MEDIUM] AP-11: Consultas N+1 no relatório financeiro
Arquivo: src/AppManager.js:83-84,89-106
O que é: Após listar cursos, o handler consulta matrículas por curso e, para cada matrícula, consulta usuário e pagamento individualmente.
Por que importa: O número de consultas cresce com cursos e matrículas, aumentando latência e carga do banco.
Como corrigir: Buscar os dados relacionados em consultas agrupadas/joins e agregar o resultado em memória (PB-07).

### [MEDIUM] AP-12: Checkout grava vários registros sem transação
Arquivo: src/AppManager.js:50-60,66-72
O que é: O fluxo grava usuário (quando novo), matrícula, pagamento e log de auditoria em chamadas sucessivas, sem transação ou rollback coordenado.
Por que importa: Uma falha entre etapas pode deixar cadastro ou matrícula sem pagamento correspondente, ou pagamento sem log.
Como corrigir: Executar o conjunto de gravações numa transação com rollback em qualquer falha (PB-08).

### [MEDIUM] AP-14: Erros de callbacks ignorados e respostas inconsistentes
Arquivo: src/AppManager.js:54-60,92-106,131-136
O que é: Há callbacks que não verificam `err` (gravação do log e consultas do relatório) e a exclusão sempre responde sucesso sem checar a falha da operação. O endpoint também mistura texto simples e JSON para respostas de erro/sucesso.
Por que importa: Falhas podem ser comunicadas como sucesso ou causar exceções ao acessar resultados ausentes, e clientes precisam tratar formatos variados.
Como corrigir: Verificar erros em cada operação e padronizar respostas HTTP/JSON e códigos de status (PB-09).

### [MEDIUM] AP-17: Integridade referencial ausente na exclusão
Arquivo: src/AppManager.js:12-16,131-136
O que é: As tabelas relacionadas não declaram chaves estrangeiras; a rota remove o usuário sem tratar matrículas e pagamentos, e a própria mensagem confirma que os registros relacionados ficam no banco.
Por que importa: A exclusão deixa dados órfãos e relatórios com relações inconsistentes.
Como corrigir: Definir chaves estrangeiras e política de exclusão coerente, aplicando as alterações relacionadas atomicamente (PB-08).

### [LOW] AP-21: Campos da API abreviados
Arquivo: src/AppManager.js:29-33
O que é: O handler lê `usr`, `eml`, `pwd`, `cid` e `cc`, e o contrato de exemplo usa nomes abreviados como `c_id`.
Por que importa: Os nomes reduzem a clareza do código e tornam o contrato menos autoexplicativo.
Como corrigir: Adotar nomes descritivos de forma consistente no código e no contrato, preservando compatibilidade por migração controlada (PB-10).

## Verificações adicionais
- Endpoints: foram encontrados 3 handlers: `POST /api/checkout` (`src/AppManager.js:28`), `GET /api/admin/financial-report` (`:80`) e `DELETE /api/users/:id` (`:131`). O plano foi corrigido para três; não há um quarto endpoint no código examinado.
- Autenticação: não foi localizada implementação de autenticação/autorização. `src/app.js:5-10` instala apenas o parser JSON e registra as rotas; os três handlers não verificam token, usuário ou papel. A busca abrangeu todos os arquivos do projeto fora de diretórios ignorados.
- Testes: não foram encontrados arquivos ou scripts de teste nem dependências de teste. `package.json:5-12` declara somente o comando `start` e dependências `express` e `sqlite3`. A busca por nomes/extensões e referências a frameworks de teste não encontrou cobertura. Isso documenta ausência no estado inspecionado, sem inferir que nunca existiram testes fora do projeto.
- Evidências: as linhas de cada achado foram relidas em `src/AppManager.js` e `src/utils.js`; os intervalos citados correspondem às declarações e operações descritas. AP-02 confirma literais identificados como credenciais, mas não permite confirmar que sejam segredos válidos/ativos.
## APIs obsoletas
As dependências declaradas são Express `^4.18.2` e sqlite3 `^5.1.6` em `package.json:9-12`. Não identifiquei no código-fonte chamadas das APIs obsoletas listadas no catálogo para essas stacks. A auditoria não executou a aplicação nem instalou dependências.

## Plano da refatoração (Fase 3)
Estrutura proposta: `src/app.js`; `src/routes/` para declarar endpoints; `src/controllers/` para tratar HTTP; `src/services/` para checkout e relatório; `src/models/` ou `src/repositories/` para SQLite; `src/config/` para configuração; `src/utils/` para utilitários reutilizáveis.
Principais mudanças:
- Retirar de `AppManager` a criação do app e a definição de endpoints, preservando os três caminhos e métodos atuais.
- Separar operações SQL e regras do checkout/relatório em módulos próprios.
- Externalizar configuração e eliminar segredos do código; rever credenciais expostas.
- Corrigir autenticação/autorização das rotas sensíveis e o fluxo de hash de senhas.
- Adicionar transação e integridade referencial ao checkout e à exclusão.
- Reduzir consultas do relatório e padronizar tratamento de erros.
Itens que NÃO serão alterados: O contrato público (métodos e caminhos `/api/checkout`, `/api/admin/financial-report`, `/api/users/:id`) e o uso de SQLite em memória/seed de boot serão preservados nesta proposta, salvo aprovação explícita de mudança de comportamento.

================================
Fase 2 concluída. Foram encontrados 10 achados (0 CRITICAL, 5 HIGH, 4 MEDIUM, 1 LOW).
Deseja prosseguir com a Fase 3 (refatoração)? [s/n]
================================
