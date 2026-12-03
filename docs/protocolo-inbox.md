# Protocolo do inbox: tipos de nota, nomes e contadores

Fonte única. Nenhum projeto copia este texto: a regra do `core` (`CLAUDE.md`) aponta para este arquivo pelo caminho absoluto do hub, e o `inbox/README.md` de cada projeto só guarda o que é do projeto. Modelo de nota: `docs/modelo-nota-inbox.md`. Checagem: `python3 .agents/scripts/check_inbox.py .`

## Tipos (o prefixo diz quem retoma e quando)

| Prefixo | Use quando | Tamanho | Retoma |
|---|---|---|---|
| `NNN-assunto` | pendência, lição, contribuição ao dono desta pasta | qualquer | o dono do inbox, quando pedir |
| `GERAL-NNN-assunto` | o kit (`0 Padrões`) avisa o projeto | curto | o projeto, ao processar o inbox |
| `CONTINUAR-NNN-Titulo` | a sessão acabou com trabalho **inacabado** e o dono vai retomar noutra sessão, por contexto de tokens | o que falta | a mesma linha de trabalho |
| `MELHORIA-NNN-Titulo` | melhoria **rápida** de algo que já existe (processo, skill, regra, script), vinda da retrospectiva pós-entrega | **cabe numa sessão** | qualquer sessão, uma nota por sessão |
| `FUNCTION-NNN-Titulo` | **implementação nova** a fazer: ainda não existe, vira loop próprio | grande | sessão com Espec e plano próprios |
| `EXECINIT-NNN-Titulo` | pronto e testado, falta só a **primeira execução** em dado real | roteiro | sessão com o dono presente |

Não existe outro prefixo (nada de `P`, `SIP-`, ano, `CONTINUAR-ATUALIZAR`).

## Qual escolher (responda na ordem, pare no primeiro sim)

1. O código está pronto e testado e falta só rodar em dado real? `EXECINIT`.
2. O trabalho começou e parou no meio? `CONTINUAR`. Teste: sem a conversa original a nota perde o sentido.
3. É algo que ainda não existe e precisa de Espec e plano próprios (várias fases)? `FUNCTION`.
4. É ajuste rápido de algo que existe e cabe numa sessão? `MELHORIA`. Na dúvida entre as duas: se precisa de Espec própria, é `FUNCTION`.
5. Veio do kit para o projeto? `GERAL`.
6. Senão: `NNN-assunto`.

`MELHORIA` e `FUNCTION` são independentes do trabalho de origem: cada uma é um pedido completo. Uma retrospectiva ("onde melhorar?") gera uma nota por ponto, para cada uma rodar em sessão separada.

## Nome e contador

- Formato: `PREFIXO-NNN-Titulo-curto.md`; `NNN` com 3 dígitos. O prefixo é ASCII em maiúsculas.
- Cada prefixo tem **contador próprio**, contando `arquivo/`. Nunca renumere. Duas sessões que escolherem o mesmo número: o assunto diferencia (mas dentro do mesmo prefixo evite).
- **Origem no nome:** só quando a nota entra no inbox de **outro** projeto: `NNN-<origem>-assunto.md`, com `<origem>` o nome do projeto de origem em minúsculas, sem acento, com hífens (`058-il-portais-benchmark-simetrico.md`). O campo `Origem:` do cabeçalho continua sendo a fonte de verdade. Notas do próprio projeto não levam origem no nome.
- `Status:` é curto (o texto até o primeiro `·`, no máximo 120 caracteres; `Tipo` e `Prioridade` podem seguir na mesma linha): `na inbox`, `feito em AAAA-MM-DD`, `descartado em AAAA-MM-DD (motivo)`. Histórico vai no corpo, nunca na linha.

## Ciclo de vida

Nota nunca é apagada. Ao concluir: `Status: feito em AAAA-MM-DD` com o link do que resolveu, e `mv` para `inbox/arquivo/`. Não analisada até o dono pedir. A nota não vira diário: ela diz o que falta e como retomar; o que foi feito fica no plano e no commit. Quem cria uma nota **não** começa o trabalho nem faz commit sem pedido.

## Isenção das notas antigas

O check só cobra notas com `Aberto em:` a partir de **2026-12-03**. As anteriores não são renomeadas nem reescritas. Nota sem data conta como nova se o arquivo foi modificado desde essa data.

## Check automático

`check_inbox.py` (exit 1 = aviso; nunca bloqueia commit): prefixo válido, contador sem repetição por prefixo, cabeçalho (`Status`, `Aberto em`, `Pedido por`, `Origem`), `Status` curto e as seções exigidas por tipo (tabela em `docs/modelo-nota-inbox.md`).
