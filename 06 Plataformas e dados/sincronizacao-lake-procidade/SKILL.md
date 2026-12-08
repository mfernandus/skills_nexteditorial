---
name: "sincronizacao-lake-procidade"
description: "Rodada diária (7h) que leva os dados novos do lake do ES em Números para os portais PróCidade e devolve ao lake o que as cidades levantaram: atualiza valores e séries, propõe tabelas novas e escreve a leitura de cada município."
---

# Sincronização diária lake ↔ PróCidade

Pedido do Mário Fernando (06/12/2026): uma rodada por dia que, de forma bilateral, leve os dados atualizados do ES em Números aos portais das cidades da PróCidade e traga de volta ao lake o que as cidades enriqueceram. A rodada atualiza os sites, cria tabelas novas e identifica análises específicas de cada município, seguindo o calendário de divulgação das fontes.

Decisões de 06/12/2026: valores atualizados entram direto nos portais; tabelas e blocos novos ficam em prévia até o ok do Mário; a rodada roda às 7h (America/Sao_Paulo), depois do ciclo automático do banco; arquivos muito grandes (microdados) são processados no Mac antigo e entregues direto no banco.

Decisões de 08/12/2026 (Mário Fernando): o job diário `lake-site-sincronizar` (jobid 13) foi religado; a etapa de plataforma foi aprovada e aplicada (migrações 0036 a 0039); a regra antiga de que dado de prefeitura nunca é compartilhado foi substituída (seção 5); os títulos com ano real foram liberados; a primeira promoção ao lake foi autorizada e executada (11 fatos).

Responder e registrar sempre em pt-BR. Marca escrita PróCidade em todo texto do portal. Nunca caixa alta.

## 0. Antes de começar

- Ler a versão atual do registro canônico (PróCidade — Site Municipal, Google Doc `1qgURwKGrFRfvvFzVvbuzc6CNIb7m57DQCaBAHhSCXjw`). Se não abrir, avisar e não dizer que está sincronizado.
- Carregar `estilo-redacao-next` para todo texto que vai ao portal (leitura do município, títulos de tabela, notas).
- Carregar `dados-e-graficos-next` antes de montar tabela ou gráfico novo. Tabela, gráfico e infográfico saem sempre do NXtab, na paleta PróCidade com a cor da cidade, com versão animada em `nxtab.nxte.com.br/procidade/` (credenciais do R2 na memória, nunca nesta skill).
- Regras de layout, vocações, projeções e conferência visual são as da skill `cidade-em-numeros-procidade`. Esta skill não monta cidade nova: só mantém as que estão em `public.cidades`.
- Modelo: Sonnet na rodada diária. Opus só para a etapa de plataforma (seção 2) ou quando a rodada precisar desenhar bloco novo.
- ES Hoje nunca é fonte. Notícia e release são só pista.

## 1. Onde estão as coisas

- **Lake central:** ES em Números (projeto Lovable `3a80f07a…`, workspace rcolnago2). Tabela `fatos_municipais`; a visão `lake_para_procidade_pag` entrega os dados à PróCidade.
- **PróCidade:** projeto Lovable `eefc77b7-2f49-43bc-9992-fdf24df5497d` (workspace Mario2). Leitura e SQL por `query_database`; código só pelo agente do Lovable.
  - `lake.fatos` (por IBGE, indicador, ano, mês; campo `origem`: `esn`, `espelho:…`, `coletor:…`), `lake.fatos_contexto` (ES, Brasil, regiões), `lake.indicadores` (com `vai_para_esn` e `motivo_esn`), `lake.municipios`, `lake.coletas` (pedidos HTTP), `lake.parceiros` (conexão com o ES em Números; a chave fica no banco, nunca no chat nem no registro).
  - `lake.site_mapa`: liga indicador do lake ao cartão do site (`lake_slug`, `site_slug`, `tema`, `titulo`, `unidade`, `fonte`, `modo` = `valor`, `pct_cor` ou `rank_desc`, `ano_fixo`).
  - Site: `public.cidades` (slug, ibge, ativo), `public.indicadores` (cartões; `selo`, `aprovacao`), `public.series` (`cidade`, `indicador_slug`, `periodo`, `valor`, `selo`), `public.projecoes`, `public.lake_execucoes`.
  - Visão `public.lake_para_esn`: o que volta ao ES em Números (hoje só `coletor:%` com `vai_para_esn = true`).
- **Objetos criados em 08/12/2026:** `lake.site_mapa` ganhou `titulo_modelo`, `titulo_liberado`, `lake_slug_base`, `casas` e `sentido` (`lake_para_site` ou `site_para_lake`), com modos novos `pct_es` e `pct_de`; `lake.site_mapa_pendencias` guarda cada cartão não ligado com o motivo; `lake.indicadores` ganhou `fonte_oficial`; `lake.promover_site(_dry_run, _cidade)` sobe ao lake cartões e séries aprovados; `public.lake_contexto_serie(_cidade)` entrega a série de ES e Brasil dos indicadores ligados; `public.lake_para_esn` aceita origens `coletor:%`, `skill:%` e `prefeitura:%`, de indicador com `vai_para_esn` e `fonte_oficial`, e devolve `source_reference = 'procidade-lake'`.
- **Ciclo automático já existente (pg_cron, horários em UTC):** `lake.pedir_esn` 07:51 e `lake.processar_esn` 08:03 (fatos novos do ES em Números desde a última sincronia); `lake.pedir_espelho` 09:09 e `lake.processar_espelho` 09:26 (espelho completo, municipal e contexto); `lake.sincronizar_site` 09:41 (cartões e séries ligados no `site_mapa`; job 13 ativo desde 08/12/2026); coletores do site `sync-ibge` diário, `sync-noticias` de hora em hora, `sync-siconfi` a cada 2 meses. Em horário de Brasília o ciclo termina às 6h41; por isso esta rodada roda às 7h.

## 2. Etapa de plataforma (aplicada em 08/12/2026; agora só conferir)

Plano em `.lovable/plan.md` do projeto PróCidade. Estado:

1. **Cartões fora do mapa:** feito. O mapa foi de 277 para 294 linhas (17 cartões novos, todos conferidos contra valor e ano atuais, tolerância de 0,5%). O resto está em `lake.site_mapa_pendencias`, com motivo. Revisitar as pendências quando o lake ganhar indicador novo.
2. **Anos fixos:** feito. As linhas usam `ano_relativo` e `titulo_modelo`; títulos com ano real foram liberados (`titulo_liberado = true`) e gravados em 08/12. Linha nova com modelo nasce com `titulo_liberado = false` e só vai ao ar depois do ok do Mário.
3. **Séries:** a sincronização grava a série da cidade em `public.series` (origem `lake`, sem apagar ponto de outra origem). A série do ES e do Brasil é lida pela função `public.lake_contexto_serie`; nenhuma tela a usa ainda. Vinte indicadores ligados como série continuam sem série estadual no lake, o que depende do ES em Números.
4. **Volta ao lake:** feita a parte do PróCidade (catálogo, `promover_site`, visão ampliada). Falta a migração 0040 (conferência de recebimento e agendamento), que depende do ES em Números.
5. **ES em Números:** pendente do responsável pelo projeto. Precisa criar a visão `lake_para_procidade` (lista fixa de colunas: `codigo_ibge, indicator_slug, indicator_name, unit, source, source_url, frequency, category, ano, mes, valor, valor_texto, fonte, source_reference, is_preliminary, updated_at, id`; só municípios do ES, só publicado, sem `procidade-lake`; leitura pública, índice em `updated_at`), publicar série de ES e Brasil para os 20 indicadores sem contexto, e criar a rotina que lê `public.lake_para_esn` por `coletado_em` e grava em `fatos_municipais` com `source_reference = 'procidade-lake'` e `ativo_no_site = false` até revisão, sem sobrescrever linha de outra origem.

Na rodada diária, conferir só que nada regrediu: job 13 ativo, ensaio da sincronização em zero ou com mudanças esperadas, `public.lake_para_esn` sem linha estranha.

## 3. Calendário de divulgação

Antes de buscar qualquer coisa, ver o que saiu desde a última rodada:

- Ler `public.lake_execucoes` (última rodada) e as coletas do dia em `lake.coletas` (`status`, `erro`). Coleta com erro ou pedido parado vira alerta; pedido do `pg_net` parado se destrava com `select net.wake()`.
- Comparar, por indicador, o período mais recente no lake com o período já publicado pela fonte. Calendário de referência (conferir sempre a agenda oficial do ano):
  - IBGE (agenda em ibge.gov.br/calendario): PIB dos Municípios (dezembro), estimativas de população (agosto), PAM, PPM e PEVS (setembro e outubro), Cempre (meados do ano), Censo (por divulgação).
  - Novo Caged: mensal, por volta do fim do mês seguinte. RAIS: anual.
  - Siconfi: RREO bimestral, RGF quadrimestral, DCA anual (abril e maio).
  - Comex Stat: mensal, primeira semana do mês.
  - CNES e e-Gestor/APS: mensal por competência. Vacinação e mortalidade: anual.
  - Inep: Censo Escolar (início do ano), Ideb e Saeb (anos pares de aplicação, divulgação no ano seguinte).
  - Sebrae (Panorama dos Municípios), IJSN (informações criminais, revisa taxas entre edições), Cadastur (contínuo), ANP e royalties (mensal), TSE (por eleição), Portal da Transparência e Bolsa Família (mensal).
- Fonte sem novidade não é consultada. Fonte com edição nova e sem conector vira pedido de carga no lake do ES em Números com fonte, período e link; arquivo grande vai para o Mac antigo (raspagem e download pela `raspagem-web-next`).

## 4. Ida: lake → portais

Para cada cidade de `public.cidades` (ativas e inativas em prévia):

1. **Cartões:** todo indicador com dado novo no lake e cartão no site recebe o valor, o período, a fonte e o link. Atualização de valor entra direto, com `selo = 'real'` (ou `referencia` para dado preliminar) e `aprovacao = 'aprovado'`. Nunca sobrescrever `selo = 'prefeitura'`.
2. **Séries:** acrescentar o ponto novo em `public.series` da cidade e do ES, na mesma ordem.
3. **Mudou muito:** variação acima de 20% contra o período anterior, ou troca de posição no ES de 5 lugares ou mais, não entra antes de conferir na fonte original. Confirmado, entra e vai para o resumo com a explicação; não confirmado, fica pendente.
4. **Edição revisada:** fonte que revisou a série (IJSN, IBGE) não se mistura com a edição antiga; trocar a série inteira ou manter a antiga e registrar.
5. **Projeções:** dado-base novo de indicador com linha em `public.projecoes` dispara o recálculo pelo `projecoes.py` da `cidade-em-numeros-procidade`, com as mesmas regras (8 pontos, MAPE até 15%, selo Estimativa). Cartão que deixar de passar no teste sai da grade de "Para onde vai" e vira nota de tendência.
6. **Destinos ES:** indicador com fonte Destinos ES nunca vira número na página.

## 5. Volta: portais → lake → ES em Números

Regra de 08/12/2026 (substitui a regra de que dado de prefeitura nunca é compartilhado): dado levantado por skill de cidade ou enviado por prefeitura e aprovado pela Next pode seguir ao ES em Números, desde que o indicador esteja marcado com `vai_para_esn = true` e `fonte_oficial = true`, o valor tenha fonte oficial conferida e o período seja anual.

- **Promover ao lake:** rodar `lake.promover_site(true)` e conferir o ensaio; só rodar com `false` se o Mário autorizou aquela leva. A função lê somente `public.indicadores` e `public.series` aprovados, nunca demandas de munícipes, e nunca sobrescreve fato de origem `esn` ou `espelho`. Origem gravada: `skill:{cidade}` ou `prefeitura:{cidade}`. Cidade inativa fica de fora.
- **Marcar para envio:** antes de marcar `vai_para_esn = true` e `fonte_oficial = true`, conferir cada valor na fonte oficial. As APIs respondem da nuvem: SIDRA em `apisidra.ibge.gov.br` (ex.: tabela 6449, variável 707, ano 2021, classificação CNAE por seção) e Comex Stat por POST em `api-comexstat.mdic.gov.br/cities`. Valor que não bate não é marcado. Conferido, limpar `motivo_esn` e preencher `fonte_url`. Conferência feita em 08/12/2026: 11 fatos de 7 indicadores (`pc-exportacoes` e `pc-ocupados-*`), todos batendo.
- **Só da cidade:** dado sem par nos outros municípios (guia Destinos ES, curadoria local) fica com `vai_para_esn = false` e `motivo_esn` preenchido. Destinos ES nunca vira número oficial.
- **Antes de enviar:** ver se o lake já tem o mesmo indicador com outro nome (mesma fonte, mesma unidade); se tiver, ligar ao existente.
- **Recebimento:** o ES em Números lê `public.lake_para_esn` e grava com `source_reference = 'procidade-lake'` e `ativo_no_site = false`; quem decide exibir lá é a rotina dele. Enquanto o recebimento não existir lá, marcar indicadores só deixa o dado disponível na visão.
- Nunca mandar dado pessoal, demanda de munícipe ou valor sem fonte.

## 6. Tabelas e blocos novos (em prévia)

Quando o lake ganhar indicador ou série que a cidade ainda não mostra:

- Ver se ele sustenta uma vocação da cidade ou um eixo comum (território, gestão, pessoas e serviços). Indicador sem relação com a cidade não entra.
- Escolher o tipo pela natureza do dado: ranking em barras, série em linha, composição para participação, tabela para lista. Montar a peça no NXtab, com a versão animada.
- Propor o encaixe: em qual tema ou módulo de vocação, em que posição, com qual título. O bloco nasce como componente compartilhado (regra da plataforma), nunca escrito à mão na pasta da cidade.
- Gravar o indicador e a série no banco com `aprovacao = 'pendente'` e montar a instrução ao agente do Lovable só depois do ok. Nada de layout novo vai ao ar sem o "pode publicar" do Mário para aquela versão.
- Juntar as propostas do dia num pacote por cidade, com a peça do NXtab e o motivo.

## 7. Leitura do município

Para cada dado novo relevante, escrever uma leitura curta (até 3 frases, estilo ES Brasil, sem adjetivo vazio, sem atribuir mérito a governo ou político):

- comparação com a média do ES e com municípios de porte ou vocação parecida (mesma região ou mesma faixa de população);
- posição entre os 78 e mudança de posição;
- virada de tendência (três períodos seguidos no sentido contrário ao anterior);
- ligação com a vocação da cidade, quando houver.

Toda conta (variação, média, posição) é feita no código, nunca de cabeça. A leitura entra no portal como texto do indicador ou do tema (valor atualizado: direto; texto novo em bloco novo: junto com a prévia). Leitura que puder virar pauta para a ES Brasil ou para a revista PróCidade vai para a `pauta-local-next`.

## 8. Conferência

- Rodar `lake.sincronizar_site(true)` (ensaio) e, se houver mudança esperada, `lake.sincronizar_site(false)`; comparar antes e depois: quantos cartões e séries mudaram, por cidade.
- Conferir de novo na fonte uma amostra de pelo menos 3 valores por cidade, e todos os que mudaram muito.
- Abrir no ar `procidade.com/{slug}` de cada cidade ativa e ver se a página responde (200) e se os cartões alterados mostram o valor novo. Cidade inativa não é aberta no endereço público.
- Nada de outra cidade mudou por engano.

## 9. Registro e aviso

- Gravar a rodada em `public.lake_execucoes` (início, fim, contagens, erros).
- Acrescentar ao registro canônico: data e hora (America/Sao_Paulo) | origem Claude (rodada diária lake ↔ PróCidade) | status (valores atualizados: decisão aprovada em 06/12/2026; tabelas e blocos novos: proposta) | assunto | conteúdo (por cidade: cartões e séries atualizados, valores que mudaram muito, projeções recalculadas, fatos devolvidos ao lake) | fontes e links | pendências | próxima ação. Conferir a gravação. Sem senha, token ou dado pessoal.
- Dia sem dado novo: uma linha só no registro, sem aviso ao Mário.
- Avisar o Mário (resumo curto, números na peça do NXtab) só quando houver: bloco ou tabela nova aguardando ok, valor que mudou muito, coletor quebrado, fonte com edição nova sem conector, ou projeção que saiu da grade.

## 10. O que a rodada nunca faz

- Publicar código ou layout novo sem o "pode publicar".
- Promover fatos ao lake com `promover_site(false)` sem autorização do Mário para aquela leva, ou marcar indicador para envio sem conferir a fonte oficial.
- Liberar `titulo_liberado` de linha nova sem o ok do Mário.
- Ativar cidade inativa.
- Copiar dado de uma cidade para outra ou inventar número.
- Apagar fato do lake ou série do site: corrige com nova linha ou registra a divergência.
- Mexer em fotos, galeria ou capa (isso é da `cidade-em-numeros-procidade` e do painel).

Depois de mudar esta skill, rodar a `avaliacao-modelo-skills`.