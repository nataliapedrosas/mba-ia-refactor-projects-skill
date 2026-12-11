# Guidelines de Arquitetura MVC (Fase 3)

Este arquivo define a estrutura-alvo da refatoração e as regras de cada camada. Vale para qualquer linguagem; os exemplos usam Python/Flask e Node.js/Express.

## 1. MVC em uma API

Em uma API que devolve JSON, as três letras do MVC ficam assim:

| Camada | Papel nesta API | O que PODE fazer | O que NÃO pode fazer |
|---|---|---|---|
| **Models** | Entidades e acesso aos dados | Definir campos, consultas parametrizadas, gravar e ler no banco | Conhecer HTTP (`request`, `res`), aplicar regra de negócio complexa |
| **Views / Routes** | Porta de entrada: URL + método HTTP + formato da resposta | Ligar cada URL a um controller, aplicar middlewares, serializar a resposta | Conter regra de negócio ou SQL |
| **Controllers** | Tradutor entre HTTP e a regra de negócio | Ler a requisição, validar a entrada, chamar o service, escolher o status HTTP | Executar SQL, calcular regra de negócio |
| **Services** (camada de apoio recomendada) | Regras de negócio e orquestração | Calcular totais e descontos, coordenar vários models, controlar transações, disparar notificações | Conhecer HTTP |
| **Config / Middlewares** | Configuração e preocupações transversais | Ler variáveis de ambiente, autenticar, tratar erros, registrar logs | Conter regra de negócio |

## 2. Regra de dependência (sempre nesta direção)

```
Routes  ->  Controllers  ->  Services  ->  Models  ->  Banco
```

- Uma camada só importa a que está **à sua direita**. Models nunca importam controllers; services nunca importam `request`/`res`.
- Configuração é lida em um único lugar (`config`) e injetada ou importada de lá; ninguém lê variável de ambiente espalhada pelo código.
- Não pode haver imports circulares. Se aparecerem, a responsabilidade está na camada errada.

## 3. Estrutura de pastas alvo

Python / Flask:

```
<projeto>/
├── app.py            # ponto de entrada: cria o app, registra rotas e middlewares
├── config.py         # variáveis de ambiente e constantes de configuração
├── database.py       # conexão e criação das tabelas
├── models/           # entidades e acesso a dados
├── services/         # regras de negócio
├── controllers/      # entrada e saída HTTP
├── routes/           # URL -> controller
├── middlewares/      # autenticação, tratamento de erros
└── utils/            # funções puras: constantes, validações, datas
```

Node.js / Express:

```
<projeto>/
├── package.json
└── src/
    ├── app.js        # ponto de entrada: monta o Express, registra rotas e sobe o servidor
    ├── config/       # variáveis de ambiente
    ├── database/     # conexão e criação das tabelas
    ├── models/       # acesso a dados
    ├── services/     # regras de negócio
    ├── controllers/  # entrada e saída HTTP
    ├── routes/       # URL -> controller
    └── middlewares/  # autenticação, tratamento de erros
```

## 4. Adaptar ao nível de organização (resultado da Fase 1)

- **Nível 1 (desestruturado):** criar as pastas acima e distribuir o código existente entre elas.
- **Nível 2 (parcialmente organizado):** **reaproveitar** as pastas que já existem (`models/`, `routes/`, `services/`, `utils/`). Não renomear nem recriar sem necessidade. O trabalho é mover responsabilidades para o lugar certo: tirar SQL e regras das rotas, criar `controllers/` e passar a usar o que está em `services/` e `utils/`.
- **Nível 3 (em camadas):** só ajustes pontuais para os achados confirmados.

Em todos os casos, **mantenha o ponto de entrada e o comando de execução** que o projeto já tem (por exemplo `python app.py`, `npm start`).

## 5. Escopo e preservação de comportamento

A refatoração melhora a estrutura e a segurança, mas **a API continua funcionando para quem a usa**:

1. Mantenha as mesmas URLs, métodos HTTP, nomes de campos e formato das respostas (inclusive o formato de erro que a API já usa).
2. São permitidas, e devem ser registradas no resumo final, só estas mudanças de comportamento:
   - remover da resposta campos sensíveis (senha, hash, chave secreta);
   - proteger endpoints administrativos ou destrutivos com um token de administrador (veja PB-06);
   - gravar senhas com hash seguro (o seed/dados de exemplo devem ser atualizados para que o login de exemplo continue funcionando);
   - ignorar `role`/`is_admin` enviados no cadastro público.
3. Mudanças que alterariam o contrato da API (exigir login em todas as rotas, trocar o formato das respostas, adicionar dependências pesadas) **não são feitas automaticamente**. Registre-as como "Recomendações futuras" no resumo final.
4. Não adicione dependências novas se existir alternativa na biblioteca padrão ou já instalada (veja os padrões PB-03 e PB-06).

## 6. Ordem sugerida da refatoração

1. Configuração e segredos (`config`), logging.
2. Banco de dados e models (consultas parametrizadas, transações).
3. Services (regras de negócio extraídas).
4. Controllers.
5. Routes e middlewares (autenticação, tratamento de erros).
6. Limpeza (código morto, imports, APIs obsoletas).

Depois de cada bloco grande, confirme que o projeto ainda sobe.

## 7. Validação obrigatória ao final

1. **Boot:** iniciar a aplicação com o comando do projeto e confirmar que sobe sem erro (sem `Traceback`, sem exceção no console). Se a aplicação ficar em primeiro plano, inicie em segundo plano, teste e encerre o processo ao final.
2. **Endpoints:** usar a lista de endpoints da Fase 1 e chamar **cada um** (por exemplo com `curl`), confirmando que respondem como antes (status 2xx para o caminho feliz, 4xx para entradas inválidas, sem erro 500 inesperado).
3. **Endpoints protegidos:** conferir que respondem 401 sem o token e funcionam com o token. Para testar, defina a variável antes de iniciar:
   - Windows (PowerShell): `$env:ADMIN_TOKEN="teste"; python app.py`
   - Linux/Mac: `ADMIN_TOKEN=teste python app.py`
4. **Segurança:** buscar de novo no código os sinais dos achados CRITICAL e HIGH confirmados (SQL por concatenação, segredos escritos no código, hash exposto) e verificar que sumiram.
5. Se algo falhar, corrija e repita a validação. Não entregue um projeto que não sobe.

## 8. Resumo final da Fase 3 (imprimir)

```
================================
FASE 3: REFATORAÇÃO CONCLUÍDA
================================
Nova estrutura: <árvore resumida>
Achados corrigidos: <lista de AP-xx>
Mudanças de comportamento: <lista curta, conforme o item 5.2>
Validação: boot <OK/FALHOU> | endpoints <n>/<n> respondendo
Recomendações futuras: <itens que ficaram fora do escopo>
================================
```