# Preset: projeto de automação e dados

Linhas sugeridas para workflows (n8n), raspagem, pipelines e previsões. Código próprio (scripts, Code nodes versionados) segue a stack e o `STANDARDS.md`. Técnica do domínio mora no SIP (`sip-n8n`, `sip-firecrawl`, `sip-trends-previsao-demanda`), não no projeto.

| Tipo de entrega | Caminho | Nome e metadados | Observação |
|---|---|---|---|
| Padrão de nome e pasta do n8n (nome padrão, pasta no n8n, pasta do repo, instância) | docs/n8n-padrao.md | tabela de valores | **regra rígida**: nenhum workflow entra no n8n sem uma linha preenchida; a regra mora na skill `n8n-router` do `sip-n8n` |
| Exportações de workflows | n8n-flow/ (cada projeto adapta a estrutura interna, ex.: `n8n-flow/<marca>/`) | `<nome-do-workflow>.json` (o campo `name` dentro do JSON segue o padrão do n8n: `[PREFIXO-DO-PROJETO] Título`, e termina com ` - <final do path do webhook>` se tiver webhook. Ex.: `[SOCIAL-API] Agendamento de Postagens` (cron) e `[SOCIAL-API] Disparo de Postagem - a7x9` (webhook)). O arquivo exportado leva o mesmo prefixo | **sem credenciais** no JSON. Nunca `workflows/` nem `n8n-workflows/` (confunde com `.github/workflows` e com outros projetos) |
| Documentação de cada workflow | docs/n8n-flow/ | `<nome-do-workflow>.md` | gatilho, entradas, saídas, dono |
| Entrada bruta de cada execução | dados/brutos/AAAA-MM-DD - Nome/ | | guardada para poder refazer; fora do git se tiver dado pessoal |
| Resultado processado | dados/processados/AAAA-MM-DD - Nome/ | | |
| Raspagens (páginas, extrações) | dados/raspagens/AAAA-MM-DD - <site>/ | | |
| Previsões e relatórios de dados | docs/relatorios/AAAA-MM-DD - Nome/ | | |
| Testes dos workflows (entrada de exemplo + resultado esperado) | testes/<nome-do-workflow>/ | `entrada.*`, `esperado.*` | rodados de novo a cada mudança no workflow; sem dado pessoal real |
| Termos e consultas de monitoramento | dados/monitoramento/ | `termos.txt`, `consultas.md` | |
