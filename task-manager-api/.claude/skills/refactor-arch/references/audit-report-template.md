# Template do Relatório de Auditoria (Fase 2)

O relatório da Fase 2 deve seguir exatamente esta estrutura. Substitua tudo que está entre `<...>` por dados reais do projeto.

## Regras

- Ordene os achados por severidade: CRITICAL, HIGH, MEDIUM, LOW.
- Cada achado precisa de **arquivo e linhas reais**, conferidos no código.
- O relatório deve ter **no mínimo 5 achados**, com pelo menos 1 CRITICAL ou HIGH.
- Use os IDs do catálogo (AP-01, AP-02...) e indique o padrão de correção (PB-xx) do playbook.
- Escreva em português, com linguagem simples: diga o que é, onde está e por que importa.
- Ao final, **pare e peça confirmação**. Não modifique nenhum arquivo antes da resposta do usuário.

## Estrutura

```
================================
RELATÓRIO DE AUDITORIA ARQUITETURAL
================================
Projeto:   <nome da pasta>
Stack:     <linguagem> + <framework> + <banco>
Data:      <data da análise>
Arquivos analisados: <N> arquivos de código, ~<N> linhas

## Resumo
| Severidade | Quantidade |
|---|---|
| CRITICAL | <n> |
| HIGH     | <n> |
| MEDIUM   | <n> |
| LOW      | <n> |
| Total    | <n> |

## Achados

### [CRITICAL] <AP-xx>: <título curto>
Arquivo: <caminho/arquivo.ext>:<linha-inicial>-<linha-final>
O que é: <descrição do problema neste código, em 1 ou 2 frases>
Por que importa: <impacto real: segurança, dados, manutenção>
Como corrigir: <resumo da correção> (<PB-xx>)

### [HIGH] <AP-xx>: <título curto>
...(mesmo formato)

### [MEDIUM] ...
### [LOW] ...

## Plano da refatoração (Fase 3)
Estrutura proposta: <árvore de pastas e arquivos resumida>
Principais mudanças: <3 a 6 itens, uma linha cada>
Itens que NÃO serão alterados: <o que será mantido e por quê>

================================
Fase 2 concluída. Foram encontrados <n> achados (<n> CRITICAL, <n> HIGH, <n> MEDIUM, <n> LOW).
Deseja prosseguir com a Fase 3 (refatoração)? [s/n]
================================
```

## Exemplo de achado preenchido

```
### [CRITICAL] AP-01: SQL Injection no login
Arquivo: models.py:109-111
O que é: a consulta de login é montada juntando o e-mail e a senha digitados ao texto SQL.
Por que importa: um e-mail como ' OR '1'='1' -- permite entrar sem saber a senha.
Como corrigir: usar consultas parametrizadas (PB-01).
```