# ecommerce-api-legacy

API de cursos com fluxo de checkout, implementada em Node.js, Express e SQLite. O banco é criado em memória e os dados de exemplo são carregados a cada inicialização.

## Arquitetura

```text
src/
├── app.js
├── config/
├── controllers/
├── database/
├── middlewares/
├── models/
├── routes/
├── services/
└── utils/
```

- `app.js`: inicializa o banco, conecta as camadas, configura o Express e inicia o servidor.
- `config/`: lê e valida configurações do ambiente.
- `routes/`: declara métodos, caminhos e ligação com controllers.
- `controllers/`: valida os dados HTTP, chama services e monta respostas.
- `services/`: implementa as regras de negócio e coordena operações e transações.
- `models/`: executa consultas e gravações parametrizadas no SQLite.
- `database/`: cria a conexão em memória, schema, seeds e utilitários de acesso/transação.
- `middlewares/`: aplica verificações transversais; atualmente protege as rotas administrativas.
- `utils/`: contém hashing de senha e logging.

## Pré-requisitos

- Node.js e npm instalados. O projeto não declara uma versão mínima em `package.json`.
- A instalação das dependências requer acesso ao registry npm, salvo se elas já estiverem disponíveis localmente.

## Instalação e execução

Na pasta do projeto:

```bash
npm install
npm start
```

Por padrão, a API inicia em `http://localhost:3000`. O banco SQLite em memória e os seeds são inicializados no boot; os dados são recriados quando o processo reinicia. Exemplos de chamadas estão em [`api.http`](api.http).

## Configuração de ambiente

- `PORT`: porta HTTP; padrão `3000`.
- `ADMIN_TOKEN`: token compartilhado exigido nas rotas administrativas. Não há valor padrão; se não estiver configurado, essas rotas respondem `401`.

Envie o token no cabeçalho `X-Admin-Token` para:

- `GET /api/admin/financial-report`
- `DELETE /api/users/:id`

Exemplo em PowerShell:

```powershell
$env:PORT = "3000"
$env:ADMIN_TOKEN = "<configure-um-valor-seguro-no-ambiente>"
npm start
```

Exemplo em bash:

```bash
PORT=3000 ADMIN_TOKEN='<configure-um-valor-seguro-no-ambiente>' npm start
```

[`.env.example`](.env.example) lista os nomes das variáveis, mas não é carregado automaticamente pelo projeto. Configure os valores no ambiente de execução ou em um gerenciador de segredos. Os valores de credenciais/chave que estavam literais no código foram removidos; se algum deles era válido, rotacione-o no serviço correspondente.

## Endpoints

| Método | Caminho | Acesso |
|---|---|---|
| `POST` | `/api/checkout` | Público |
| `GET` | `/api/admin/financial-report` | Requer `X-Admin-Token` |
| `DELETE` | `/api/users/:id` | Requer `X-Admin-Token` |

O checkout de demonstração decide aprovação pelo prefixo do cartão; não integra um gateway de pagamento real. Cartões e chaves não são escritos nos logs.

## Validações realizadas na Fase 3

As verificações abaixo foram feitas manualmente em processos e bancos SQLite em memória; não há uma suíte automatizada configurada.

- Inicialização com `npm start`: subiu sem erro.
- Sintaxe: `node --check` passou nos 22 arquivos JavaScript da refatoração.
- Checkout: caminho aprovado respondeu `200` com `msg` e `enrollment_id`; cartão recusado respondeu `400`. Foram exercitados cadastros novos e checkout de usuário existente.
- Rollback do checkout: uma falha de pagamento provocada por trigger temporário em banco de teste retornou `500`; usuário, matrícula e log daquela operação não permaneceram no banco.
- Relatório financeiro: resposta `200` manteve o formato de lista. Foram verificados curso sem matrícula, matrícula sem pagamento (`paid: 0`) e matrícula com múltiplos pagamentos; nesse caso, o relatório usa o primeiro pagamento por ID, preservando o resultado observado na implementação original.
- Exclusão: DELETE autorizado respondeu `200`; usuário, matrículas e pagamentos relacionados foram removidos em cascata dentro da transação.
- Autorização administrativa: token temporário apenas no processo de teste recebeu `200`; token inválido ou ausente recebeu `401` para as rotas administrativas. Nenhum token de produção foi fornecido ou gravado.
- `git diff --check` passou.

## Limitações conhecidas

- Não há suíte automatizada nem script `test` definido em `package.json`; os resultados acima são de validações manuais.
- Não há endpoint de login nem função para verificar uma senha. O projeto usa `scrypt` para armazenar hashes com salt individual, mas não implementa autenticação de usuários.
- As rotas administrativas usam um único `ADMIN_TOKEN` compartilhado. Não há usuários administrativos individuais, expiração ou rotação automática do token; proteja-o no ambiente e use HTTPS na implantação.
- O pagamento é simulado pelo prefixo do cartão e não é processado por um provedor real.
