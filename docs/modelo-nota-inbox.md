# Modelo de nota do inbox

Escreva para uma IA completamente autônoma que **nunca viu a sua conversa**: ela precisa executar sem perguntar. Tipos e nomes: `docs/protocolo-inbox.md`. Copie o bloco abaixo, apague o que não se aplica ao tipo (tabela no fim) e preencha.

```markdown
# MELHORIA-004 — <título curto e legível>
Status: na inbox · Tipo: melhoria · Prioridade: alta | média | baixa
Aberto em: AAAA-MM-DD · Pedido por: <quem> · Origem: <projeto e caminho absoluto> · Sessão ou loop de origem: <caminho> · Commit de referência: <hash> · Destino: <projeto e arquivos que mudam>

## Resumo
Três linhas: o pedido inteiro, sem jargão da conversa.
## Contexto
De onde veio, o que já foi tentado e decidido, o que o dono disse (citação literal entre aspas).
## O quê
## Por quê
## Para quê
Critério de sucesso em uma frase.
## Especificação
Requisitos numerados, formatos, nomes exatos, entradas e saídas.
## Referências
Cada uma com "serve para": caminhos absolutos, commits, URLs, arquivos anexos. Âncora é frase literal, nunca número de linha.
## Casos e exemplos
Pelo menos: um caso feliz, um de borda e um contra-exemplo (antes → depois).
## Conflitos e decisões em aberto
O que contradiz regra ou skill existente, com a recomendação de quem escreve. Se vazio: "nenhum".
## Restrições
O que NÃO fazer: não começar sem pedido, não commitar, passos que rodam código de terceiros ou mudam a configuração do agente (combinar `!` ou permissão exata antes).
## Como
Passos; marque o que é decisão do dono e o que é executável.
## Onde
## Quem
Decide / aplica / afetados.
## Efeitos e impactos
O que muda e o que acontece se nada for feito.
## Dependências
Outra nota, acesso, chave, máquina. Se nenhuma: "nenhuma".
## Critérios de aceite
Comandos com a saída esperada, para o QA do loop.
## Prompt de retomada
Bloco copiável com o caminho absoluto desta nota.
## Gatilho
Quando sair da inbox.
## Enquanto isso
```

## Seções exigidas por tipo (o `check_inbox.py` confere)

| Tipo | Seções |
|---|---|
| `NNN-` | Resumo, Contexto, O quê, Por quê, Para quê, Como, Onde, Critérios de aceite |
| `GERAL-` | Resumo, O quê, Como, Efeitos e impactos |
| `CONTINUAR-` | Resumo, Contexto, O quê, Como, Onde, Dependências, Critérios de aceite, Prompt de retomada |
| `MELHORIA-` (rápida) | Resumo, Contexto, O quê, Por quê, Para quê, Como, Onde, Critérios de aceite, Prompt de retomada |
| `FUNCTION-` (completa) | Resumo, Contexto, O quê, Por quê, Para quê, Especificação, Referências, Casos e exemplos, Conflitos e decisões em aberto, Restrições, Como, Onde, Dependências, Critérios de aceite, Prompt de retomada |
| `EXECINIT-` | Resumo, Contexto, Como, Critérios de aceite, Prompt de retomada |

`FUNCTION-` ainda traz: **o que é** (uma frase), **estado hoje** (o que existe, o que não foi medido), **pronto quando** e **perguntas em aberto**, dentro de Resumo, Contexto, Critérios de aceite e Conflitos. `EXECINIT-` traz em Como o comando exato, **uma parada por vez** com o ok do dono, e o que já foi provado e o que não foi.

## Teste de autonomia (antes de gravar)

Um subagente lê só a nota e lista as dúvidas que teria para começar. Zero dúvida bloqueante, ou a nota volta. Quem escreveu não confere a própria nota.
