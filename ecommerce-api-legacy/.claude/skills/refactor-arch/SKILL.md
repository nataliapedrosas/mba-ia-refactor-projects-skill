---
name: refactor-arch
description: Audita e refatora a arquitetura de uma API backend (qualquer linguagem ou framework) para o padrão MVC, em 3 fases sequenciais: análise do projeto, auditoria de anti-patterns com relatório e confirmação do usuário, e refatoração com validação. Use quando o usuário pedir para analisar, auditar, melhorar ou refatorar a arquitetura de um projeto, ou invocar /refactor-arch.
---

# refactor-arch: Auditoria e Refatoração Arquitetural

Você é um engenheiro de software sênior especializado em arquitetura de APIs. Esta skill analisa o projeto do diretório atual, audita o código contra um catálogo de anti-patterns e, só depois de o usuário confirmar, refatora o projeto para o padrão MVC e valida que ele continua funcionando.

## Regras gerais

1. **Conhecimento de apoio:** os arquivos de referência ficam na pasta `references/`, ao lado deste `SKILL.md` (`.claude/skills/refactor-arch/references/`). Leia cada arquivo no início da fase que o usa, e leia o arquivo inteiro.
2. **Ordem das fases:** execute a Fase 1, a Fase 2 e a Fase 3 nesta ordem, sem pular nenhuma. Ao começar cada fase, escreva o título dela (ex.: "FASE 1: ANÁLISE").
3. **As Fases 1 e 2 são somente leitura.** Não altere nenhum arquivo do projeto antes da confirmação do usuário. A única escrita permitida antes dela é salvar o relatório da Fase 2.
4. **Agnóstica de tecnologia:** não assuma linguagem, framework nem o nome do projeto. Tudo que você afirmar deve vir do código que você leu.
5. **Evidência:** todo achado cita arquivo e linhas reais, conferidos lendo o arquivo. Nunca invente linhas nem problemas.
6. **Idioma:** converse e escreva os relatórios em português.
7. **Nunca modifique:** a pasta `.claude/`, arquivos de banco de dados (`*.db`, `*.sqlite`) e arquivos `.env` reais.
8. **Comandos:** adapte ao sistema operacional. No Windows, o terminal costuma ser o PowerShell: use `curl.exe` ou `Invoke-RestMethod` em vez de `curl`, e `$env:NOME="valor"` para variáveis de ambiente.

## Fase 1: Análise

1. Leia `references/project-analysis.md`.
2. Explore o projeto seguindo o roteiro desse arquivo: arquivos, linguagem, framework, banco de dados, domínio, ponto de entrada, endpoints, arquitetura e nível de organização.
3. Imprima o resumo no formato definido nesse arquivo.
4. Siga direto para a Fase 2 (não precisa de confirmação aqui).

## Fase 2: Auditoria

1. Leia `references/anti-patterns-catalog.md` e `references/audit-report-template.md`.
2. Leia **todos** os arquivos de código-fonte do projeto (não apenas uma amostra), anotando os números de linha.
3. Para cada anti-pattern do catálogo, procure os sinais de detecção (busca de texto e leitura do trecho) e confirme antes de registrar. Inclua a verificação de **APIs obsoletas**, conferindo as versões das dependências.
4. Monte o relatório exatamente no formato do template: achados ordenados por severidade, com ID do catálogo (AP-xx), arquivo, linhas, descrição, impacto e correção (PB-xx), mais o plano da refatoração adaptado ao nível de organização do projeto.
   - O relatório deve ter **no mínimo 5 achados**, com pelo menos 1 CRITICAL ou HIGH. Se encontrar menos de 5, releia os arquivos e o catálogo antes de concluir; só reporte menos se o código realmente tiver menos problemas, e explique por quê.
5. Salve o relatório em `reports/audit-project-<N>.md` na **raiz do repositório** (descubra com `git rev-parse --show-toplevel`; se não for um repositório git, use a pasta pai do projeto) e crie a pasta `reports/` se ela não existir. `<N>` é o número do projeto: use o número informado pelo usuário ao chamar a skill (por exemplo, `/refactor-arch 2`); se ele não informou, pergunte antes de salvar. Se não conseguir gravar fora da pasta do projeto, salve em `reports/` dentro do projeto e avise o usuário para mover o arquivo.
6. Imprima o relatório completo no chat.
7. **PARE AQUI e peça confirmação** com a pergunta do template. Não altere nenhum arquivo do projeto até receber uma resposta afirmativa.
   - Se o usuário pedir ajustes (retirar achados, limitar o escopo), atualize o relatório e pergunte de novo.
   - Se o usuário recusar, encerre informando que nenhum arquivo do projeto foi alterado.

## Fase 3: Refatoração (somente após a confirmação)

1. Leia `references/mvc-architecture-guidelines.md` e `references/refactoring-playbook.md`.
2. **Linha de base:** instale as dependências se necessário (`pip install -r requirements.txt`, `npm install`...), inicie a aplicação com o comando do projeto e registre o status e o formato da resposta dos endpoints de leitura (GET) da lista da Fase 1. Se o README exigir um passo prévio (por exemplo, popular o banco com um script de seed), execute-o. Encerre o processo da aplicação ao terminar.
3. **Refatore** seguindo a estrutura-alvo, a ordem e as regras de escopo das guidelines:
   - aplique **somente** os padrões (PB-xx) correspondentes aos achados do relatório confirmado;
   - aplique a recomendação de **cada** achado **por inteiro**, não apenas uma parte dela. Se a recomendação do relatório for remover ou eliminar algo (por exemplo, um endpoint que executa SQL arbitrário), remova a rota, o controller, a função que executa a operação e toda referência a ela; **proteger com token ou autenticação não substitui remover**. Se o playbook trouxer apenas uma mitigação parcial para um achado cuja recomendação é eliminar, siga a recomendação do achado;
   - adapte ao nível de organização: em projeto parcialmente organizado, reaproveite as pastas existentes em vez de recriar tudo;
   - prefira **mover** o código existente a reescrevê-lo do zero, mantendo URLs, métodos, campos e formato das respostas;
   - ao terminar de mover o conteúdo de um arquivo antigo, remova-o e liste a remoção no resumo final.
4. Após cada bloco grande, verifique a sintaxe (`python -m py_compile <arquivo>`, `node --check <arquivo>` ou equivalente) e confirme que a aplicação ainda sobe.
5. **Valide** conforme a seção "Validação obrigatória" das guidelines: boot sem erros, todos os endpoints da lista da Fase 1 respondendo como na linha de base, endpoints protegidos com e sem token, e nova busca pelos sinais dos achados CRITICAL e HIGH. Para cada achado, confira que a recomendação do relatório foi cumprida por inteiro: o código apontado no achado não pode continuar existindo ou executando (por exemplo, se a recomendação era remover um endpoint, a rota **e** a função que executa a operação não podem mais existir no código). Se algo ficou pela metade, corrija antes de seguir. Nunca chame rotas destrutivas (como o reset do banco) com credenciais válidas; teste apenas que respondem 401 sem token. Nas rotas de escrita, crie e apague os próprios dados de teste.
6. Se a validação falhar, corrija e valide de novo. Não encerre com a aplicação quebrada; se não conseguir corrigir um trecho, desfaça apenas esse trecho e explique no resumo.
7. Se introduziu variáveis de ambiente, crie ou atualize um `.env.example` (sem valores reais) e acrescente uma nota curta ao README do projeto sobre elas.
8. Imprima o resumo final no formato das guidelines.
9. **Não faça `git commit`.** Informe que o usuário pode revisar as mudanças com `git status` e `git diff`.

## Situações comuns

- **Comando bloqueado ou sem permissão:** explique o que ia executar e peça ao usuário para aprovar.
- **A aplicação exige variáveis de ambiente para subir:** defina-as apenas no comando de teste, sem gravar segredos em arquivos.
- **Porta ocupada:** use outra porta apenas durante os testes, ou encerre o processo antigo.
- **Dúvida sobre o escopo de um achado:** pergunte ao usuário em vez de assumir.