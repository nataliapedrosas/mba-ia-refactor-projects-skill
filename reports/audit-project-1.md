================================
RELATÓRIO DE AUDITORIA ARQUITETURAL
================================
Projeto:   code-smells-project
Stack:     Python + Flask 3.1.1 + SQLite
Data:      09/12/2026
Arquivos analisados: 4 arquivos de código, ~780 linhas

## Resumo
| Severidade | Quantidade |
|---|---|
| CRITICAL | 2 |
| HIGH     | 5 |
| MEDIUM   | 4 |
| LOW      | 0 |
| Total    | 11 |

## Achados

### [CRITICAL] AP-01: SQL Injection em consultas
Arquivo: models.py:28-28, 47-50, 58-60, 68-68, 109-111, 127-129, 140-140, 149-151, 155-166, 174-174, 188-192, 220-224, 280-281, 289-299
O que é: valores de produtos, usuários, pedidos, status e filtros são concatenados diretamente às instruções SQL. A busca em products também incorpora o termo e a categoria enviados pela requisição (models.py:289-299); no login, email e senha entram diretamente no SQL (models.py:109-111).
Por que importa: entradas maliciosas podem alterar as consultas, contornar login, ler dados ou modificar/excluir registros.
Como corrigir: substituir concatenação por parâmetros SQL em todas as consultas e validar tipos e formatos de entrada (PB-01).

### [CRITICAL] AP-03: Rotas administrativas sem autenticação
Arquivo: app.py:47-78
O que é: POST /admin/reset-db apaga os dados das tabelas sem autenticação (linhas 47-57), e POST /admin/query executa SQL fornecido no corpo da requisição também sem autenticação (linhas 59-78).
Por que importa: qualquer cliente que alcance a API pode apagar ou alterar os dados e executar consultas arbitrárias no banco.
Como corrigir: remover o endpoint de SQL arbitrário; restringir operações administrativas e de escrita a autenticação e autorização reais (PB-06).

### [HIGH] AP-02: Chave secreta fixa no código
Arquivo: app.py:7-7
O que é: SECRET_KEY recebe o valor literal "minha-chave-super-secreta-123".
Por que importa: quem obtiver acesso ao repositório pode conhecer a chave usada pela aplicação; o mesmo valor também é exposto pela resposta de health em controllers.py:285-290.
Como corrigir: carregar a chave de configuração segura fora do código e remover sua exposição da resposta (PB-02).

### [HIGH] AP-04: Senhas e segredo expostos em respostas
Arquivo: models.py:72-86, 89-103; controllers.py:276-290
O que é: as funções que listam e buscam usuários incluem o campo senha nos objetos retornados (models.py:72-86 e 89-103), que são enviados pelas rotas correspondentes. A resposta de /health inclui secret_key, caminho do banco e estado de debug (controllers.py:276-290).
Por que importa: respostas acessíveis pela API revelam credenciais e detalhes internos que facilitam abuso do sistema.
Como corrigir: excluir senhas e detalhes internos dos serializers e das respostas públicas; limitar health a estado operacional mínimo (PB-04).

### [HIGH] AP-05: Senhas armazenadas em texto puro
Arquivo: database.py:27-34, 75-83; models.py:105-120, 122-131
O que é: a tabela guarda senha sem hash; a inicialização grava senhas de exemplo literalmente, a criação de usuário persiste a senha recebida, e o login compara o texto diretamente.
Por que importa: uma cópia do banco ou acesso de leitura revela as senhas dos usuários, inclusive se forem reutilizadas em outros serviços.
Como corrigir: armazenar hashes seguros de senha com salt por meio de biblioteca apropriada e validar credenciais usando a função de verificação correspondente (PB-03).

### [HIGH] AP-07: Regras de negócio concentradas nos controllers
Arquivo: controllers.py:24-62, 188-220, 237-255, 264-292
O que é: controllers fazem validação e regras de produto/pedido, simulam notificações e alteram status; health_check também abre conexão e executa consultas diretamente.
Por que importa: responsabilidades HTTP, regras e acesso a dados ficam acoplados, dificultando manutenção e testes isolados.
Como corrigir: manter nos controllers a tradução entre HTTP e aplicação, mover regras para serviços e acesso a dados para a camada de dados (PB-05).

### [HIGH] AP-09: Configuração de execução insegura
Arquivo: app.py:8-9, 88-88
O que é: debug está fixado como ativo, CORS é habilitado sem restrição de origem, e o servidor escuta em 0.0.0.0 com debug=True (a porta 5000 também está fixa).
Por que importa: modo debug pode revelar informações internas e aceitar execução indevida de código em ambientes expostos; CORS amplo permite que qualquer origem faça chamadas de navegador.
Como corrigir: controlar debug, host, porta e origens via configuração por ambiente e restringir CORS às origens autorizadas (PB-02).

### [MEDIUM] AP-10: Conexão SQLite mantida em estado global
Arquivo: database.py:4-11
O que é: db_connection é um global mutável, reutilizado por todas as chamadas; a conexão usa check_same_thread=False.
Por que importa: o ciclo de vida e o compartilhamento da conexão ficam implícitos, dificultando isolamento entre requisições e aumentando risco de conflitos concorrentes.
Como corrigir: gerenciar a conexão por contexto de requisição ou injetar a dependência com encerramento definido (PB-05).

### [MEDIUM] AP-11: Consultas N+1 ao montar pedidos
Arquivo: models.py:171-200, 203-233
O que é: cada pedido provoca uma consulta aos itens e, para cada item, outra consulta ao produto, em ambas as funções de listagem.
Por que importa: o número de consultas cresce com pedidos e itens, tornando as listagens progressivamente mais lentas.
Como corrigir: buscar pedidos, itens e produtos em consultas agrupadas e montar os resultados em memória (PB-07).

### [MEDIUM] AP-14: Erros internos retornados ao cliente
Arquivo: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292; app.py:77-78
O que é: exceções capturadas são devolvidas diretamente ao cliente com str(e); alguns trechos também imprimem a exceção.
Por que importa: mensagens de exceção podem expor consultas, caminhos e detalhes de implementação; o formato do erro fica dependente da exceção.
Como corrigir: registrar detalhes no logger do servidor e devolver respostas de erro consistentes sem dados internos (PB-09).

### [MEDIUM] AP-15: Listagens sem paginação
Arquivo: models.py:4-8, 72-76, 171-175, 203-207, 285-300
O que é: listagens de produtos, usuários, pedidos e busca carregam todos os registros sem LIMIT ou parâmetros de paginação.
Por que importa: o tempo e a memória necessários crescem junto com o banco, podendo degradar ou indisponibilizar os endpoints.
Como corrigir: adicionar paginação com limites máximos e manter o formato de resposta documentado (PB-12).

## Plano da refatoração (Fase 3)
Estrutura proposta: preservar a separação atual e organizar configuração, rotas, controllers, services, models/repositórios e utilitários em camadas explícitas, sem alterar o banco SQLite existente.
Principais mudanças:
- Remover a rota que executa SQL arbitrário e proteger operações administrativas e de escrita.
- Parametrizar todas as consultas SQL.
- Hash de senhas e remoção de senha/chave/detalhes internos das respostas.
- Extrair regras de negócio e acesso a dados dos controllers.
- Configurar segredos, debug e CORS com valores de ambiente; introduzir gestão por contexto da conexão.
- Otimizar listagens de pedidos e adicionar paginação às listagens.
Itens que NÃO serão alterados: o arquivo .claude/, bancos *.db/*.sqlite e contratos HTTP existentes fora do escopo dos achados confirmados.

================================
Fase 2 concluída. Foram encontrados 11 achados (2 CRITICAL, 5 HIGH, 4 MEDIUM, 0 LOW).
Deseja prosseguir com a Fase 3 (refatoração)? [s/n]
================================

