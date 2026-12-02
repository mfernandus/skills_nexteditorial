---
name: "checagem-numeros-next"
description: "Skill/sistema de checagem diária dos números de todo o ecossistema Next (ES em Números, PróCidade, DataFé, Nextor) contra a fonte oficial e o calendário de divulgação — avisa só quando algo está parado ou vencido."
---

# Checagem diária de números — ecossistema Next

Pedida por Mário Fernando em 28/11/2026, depois de notar que o PIB do ES no ES em Números estava em 2025 com o dado trimestral de 2026 já divulgado. Esta skill é a camada que faltava acima das auditorias específicas: rodada automática, pelo menos 1 vez por dia, só para achar indicador **desatualizado** — não estrutura, não foto, não erro de cálculo (isso é das skills de cada site). Só propõe e registra achado; nunca grava correção sem o ok de Mário Fernando.

## O que cada site já tem (não duplicar)

- `verificacao-es-em-numeros`: audita estrutura, coletores, radar de fontes e fotos do ES em Números — rodada semanal/mensal, a fundo.
- `validacao-diaria-datafe`: audita o banco do DataFé contra o IBGE e a lista da Rede Adventista — diária, a fundo.
- Esta skill não refaz esse trabalho. Ela é a varredura rápida e diária de "a data do último valor bate com o calendário oficial?" nos quatro sistemas, e manda para a skill específica de cada um o que achar de suspeito, para a investigação a fundo.

## Passos (diário, automático)

1. **ES em Números**: projeto Lovable "ES EM NUMEROS V3" (project_id `3a80f07a-fc2d-4f99-b63f-a748a3268680`), só SELECT via `mcp__Lovable__query_database`. Para cada indicador com `is_active = true`, comparar `updated_at_data` com o calendário de divulgação da fonte (a mesma tabela de calendários oficiais do passo 2 da `verificacao-es-em-numeros`: IBGE, MTE, Comex Stat, Conab, Sesp, ANP, IJSN etc.). Indicador vencido há mais de 10 dias do previsto: registrar com indicador, data do último valor, data prevista e fonte.
2. **PróCidade / sites "em Números" dos municípios** (Conceição da Barra, Piúma e os que vierem depois): mesma lógica do passo 1, projeto a projeto, lendo o banco Lovable/Supabase de cada site.
3. **DataFé**: ler a data do último `data_fix_log` e do último `sync_logs` bem-sucedido do projeto do DataFé. Se a última rodada da `validacao-diaria-datafe` tiver mais de 48 horas sem rodar, registrar o atraso (sem reauditar o conteúdo — isso é da skill própria).
4. **Nextor**: `mcp__nextor__get_dashboard_stats` e `mcp__nextor__get_integrations_status`; indicador comercial (faturamento, metas, kanban) sem atualização no dia útil esperado, registrar.
5. **Saída**: nada de errado → nenhuma notificação (não incomodar Mário à toa). Achado real → uma linha por sistema/indicador: "<sistema> · <indicador> · parado desde <data> · esperado até <data prevista> · causa provável", com PushNotification só quando houver pelo menos um achado, dizendo também qual skill específica deve investigar a fundo cada item. A correção em si nunca é feita por esta skill.
6. Rodar como tarefa agendada diária (sugestão: 7h, antes do expediente), silenciosa quando não houver achado — para não virar mais um aviso que ninguém lê.