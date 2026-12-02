---
name: "verificacao-es-em-numeros"
description: "Audita o site ES em Números (esemnumeros.esbrasil.com.br): erros, coletores e rotinas quebradas, radar de fontes, dados vencidos, fotos do NX Fotos e a lista nominal de 164 fontes por vertical, com validação semanal das cargas. Use para a rodada semanal ou mensal."
---

# Verificação do ES em Números

Rodada de auditoria da plataforma ES em Números (ecossistema **ES Brasil**). A skill SÓ PROPÕE: nunca grava nada na base sem o ok explícito de Mário Fernando. A única exceção é acrescentar ou corrigir linhas no radar de fontes (`lake_sync.radar_fontes`), que é cadastro e não dado publicado. Responder sempre em português do Brasil; negrito em **ES Brasil** e **revista ES Brasil**.

## Divisão de trabalho (desde 25/11/2026)

- **Coletores do banco** (cron do Supabase, cerca de 30 jobs): trazem sozinhos as fontes com API (IBGE/SIDRA, Banco Central, Comex Stat, Caged, Siconfi, ANP etc.).
- **Radar de fontes** (tarefa agendada "ES em Números · radar de fontes oficiais", todo dia às 17h58): lê `lake_sync.radar_fontes`, abre o documento oficial das fontes em PDF ou página (IJSN, Fecomércio-ES, Findes, Santander, LCA, Sinduscon-ES, Conab, Sesp-ES etc.) e GRAVA sozinho período novo, revisão e projeção, registrando em `data_fix_log` (run_label `radar-fontes <data>`).
- **Esta skill**: audita os dois. Não busca número novo para gravar (isso é do radar); confere o que entrou, acha erros, buracos e fontes que o radar não cobre, e propõe correções. É a segunda leitura, feita por quem não gravou.

## Onde estão os dados

- O site é um app Lovable que monta tudo no navegador: WebFetch não mostra números. Ler direto do banco.
- Projeto Lovable "ES EM NUMEROS V3" (workspace rcolnago2), project_id `3a80f07a-fc2d-4f99-b63f-a748a3268680`. Usar `mcp__Lovable__query_database` só com SELECT.
- Tabelas: `themes` (featured_image, alternative_images), `indicators` (current_value, previous_value, variation, updated_at_data, unit, frequency, source, is_featured, is_active), `indicator_time_series` (date, value, is_preliminary, source_reference, partial_months, partial_kind), `municipios` (imagem_url), `hero_slides`, `sync_logs` (task_name, status, error_message, metadata, created_at), `site_settings`, `ipca_grande_vitoria`, `ipca15_grande_vitoria` (period_date), `fatos_municipais`, `fatos_rochas_es`, `concessoes_es`.
- Considerar público só tema e indicador com is_active = true. Observa Vix e Desenvolvimento Social são temas ocultos.
- NUNCA copiar para relatório ou chat o conteúdo de `site_settings.ai_settings` (contém chaves de API).

## Passos

1. **Coletores e rotinas**:
   - Funções de borda: `select task_name, (array_agg(status order by created_at desc))[1] ultimo, max(created_at), max(created_at) filter (where status='success') ultimo_ok, count(*) filter (where status='error') erros from sync_logs where created_at > now() - interval '30 days' group by 1`. Listar rotinas com último status error/partial e o efeito (que indicador deixou de entrar). Ler `metadata.results` dos parciais: o próprio coletor marca "série a revisar".
   - Jobs do banco: `select j.jobname, d.status, d.return_message, d.start_time from cron.job_run_details d join cron.job j using (jobid) where d.start_time > now() - interval '8 days' and d.status <> 'succeeded' order by d.start_time desc`.
   - Publicação dos dados municipais: `select ultima_sincronia, ultimo_resultado from lake_sync.config`. Se `ultima_sincronia` tiver mais de 26 horas, a publicação diária (`lake_sync.publicar()`, 8h17) parou: achar a causa e propor a correção.
   - Radar: `select fonte, publicacao, proxima_divulgacao, ultima_checagem, ultimo_achado from lake_sync.radar_fontes where ativo order by ultima_checagem nulls first`. Apontar fonte nunca checada, checagem com mais de 8 dias, `ultimo_achado` com falha (bloqueio, login, fora do ar) e `proxima_divulgacao` vencida há mais de 15 dias sem número novo.
2. **Dados vencidos**: comparar a última data de cada indicador ativo (em destaque primeiro) com o calendário de divulgação (IBGE: IPCA ~dia 10, IPCA-15 ~dia 25, PIM-PF regional início do mês, PNAD trimestral por UF meados de fev/mai/ago/nov, Contas Regionais em novembro, estimativa de população em 28/08; MTE Novo Caged fim do mês seguinte; Comex Stat início do mês; Conab café fev/mai/set/dez; Sesp balanço no 1º dia útil do mês; ANP boletim mensal; IJSN PIB trimestral mar/jun/set/dez e PIB estadual em novembro). Para cada indicador vencido, dizer quem deveria ter trazido o dado: um coletor do banco (então o coletor falhou) ou o radar (então ver a linha dele). Indicador vencido de fonte sem API que não aparece em nenhuma linha do radar: acrescentar a fonte em `lake_sync.radar_fontes` (fonte, publicacao, url, tipo consolidado/estimativa/projecao, periodicidade, proxima_divulgacao, indicadores) e dizer isso no relatório.
3. **Conferência do que o radar gravou**: `select ran_at, indicator_slug, field, old_value, new_value, source_url, note from data_fix_log where run_label like 'radar-fontes%' and ran_at > now() - interval '8 days' order by ran_at`. Para cada linha, abrir o `source_url` e conferir valor, unidade, período, tipo (acumulado no ano, anual, 4 trimestres) e se ficou como preliminar ou parcial quando devia. Conferir também se os indicadores calculados (per capita, participação no Brasil, taxa de crescimento) foram refeitos quando o insumo mudou. Dizer o que está certo e listar o que está errado com a correção proposta. Número novo que o radar não pegou vai como item do relatório, com fonte, período e link, para a correção do radar (não gravar).
4. **Testes de consistência** (SQL + leitura):
   - parte maior que o total (ex.: mortes de motociclistas x mortes no trânsito; conilon + arábica = total);
   - variação percentual calculada sobre taxa ou saldo negativo (deveria ser p.p.);
   - mesmo conceito com valores diferentes (concessões, PPPs, empresas exportadoras, população, participação da indústria);
   - séries de 6 pontos 2020–2025 e séries todas inteiras (carga estimada): `count(*)=6 and min(date)='2020-01-01'`;
   - fonte do card que não bate com `source_reference` do último ponto (ex.: estimativa IJSN rotulada como IBGE);
   - updated_at_data nulo, previous_value nulo, frequency fora do padrão (mensal/trimestral/anual), unidade divergente na mesma família, nomes com espaço no fim, slugs técnicos (ibge-XXXX-YYY) expostos;
   - soma de participações acima de 100% ou muito abaixo;
   - projeção gravada dentro de série de dado realizado (projeção vai em indicador próprio, `projecao-<o-que>-es-<fonte>`), e estimativa por cima de número consolidado do mesmo período;
   - série que mistura bases (ex.: PIB de um ano já revisado pelo IBGE e o ano seguinte ainda na base antiga do IJSN), com o efeito visível (participação ou per capita que cai sem motivo) e a nota a pôr no card até a fonte reajustar;
   - em `fatos_municipais`, a mesma chave (município, indicador, ano, mês) vinda de carga avulsa e do coletor (`source_reference` diferente de 'procidade-lake'): o coletor prevalece desde 25/11/2026; listar o que sobrar.
5. **Fotos (NX Fotos)**: ver `themes.featured_image`, `alternative_images`, `hero_slides` e `municipios.imagem_url` (contar vazios e banco de imagem genérico, como unsplash). Buscar com `mcp__NXFOTOS__buscar` (orientacao h, tipo foto, ano_de recente, até 6 por busca) usando o mapa abaixo. Na rodada semanal, priorizar o que entrou desde a última rodada. Conferir as melhores com `mcp__NXFOTOS__mostrar_imagens`. Preferir autores da casa (Sidney Pagotto, Willian Girelli, Gleiton Mendes, Claudio Alves); divulgação só com crédito. Evitar fotos com contexto negativo para capa (ex.: greve da PM de 2017). Listar lacunas do acervo como pauta fotográfica. Foto proposta para o site passa antes pela skill `tratamento-fotos-next` (`--marca esbrasil --origem nxfotos --largura 1600 --sufixo`). Foto que já tem a marca da casa (inclusive a invisível) ou foi tratada pelo fotógrafo entra como está (decisão do Mário Fernando de 25/11/2026).

6. **Cobertura de verticais e valor do indicador** (pedido do Mário Fernando, 16 e 19/11/2026): além de auditar o que já está publicado, conferir se cada vertical pedida — portos e movimentação portuária, mapa de navios, educação/proficiência em matemática (por município e por escola, com média dos municípios), ESG, energia, agro, rochas, saúde, segurança — tem pelo menos uma linha ativa em `lake_sync.radar_fontes` ou um coletor do banco cobrindo o indicador **em si** (o valor, não só a fonte mapeada). Vertical ou indicador sem cobertura: cadastrar a linha em `lake_sync.radar_fontes` (fonte, url, indicadores, periodicidade, próxima divulgação) — é cadastro, cabe na exceção do topo desta skill — e, quando a fonte tiver download ou API, montar a série histórica (tabela como `indicator_time_series`) em vez de só apontar onde buscar; quando só houver raspagem, registrar no relatório para a `raspagem-web-next` trazer a série completa, por município quando a fonte permitir, não só o número estadual.

7. **Lista nominal de fontes** (pedido do Mário Fernando, 02/12/2026): a cada rodada, percorrer a lista abaixo inteira, fonte por fonte. (a) **Conectada**: conferir em `sync_logs` e `cron.job_run_details` que o coletor rodou e trouxe o período que o calendário da fonte prevê. (b) **Radar**: conferir a linha em `lake_sync.radar_fontes`. (c) **Carga avulsa** ou **não usada** com API, download ou .zip: propor o coletor, começando pela prioridade alta (coletor novo é feito pelo agente do Lovable no projeto, só com o ok de Mário); enquanto não houver coletor, cadastrar a fonte no radar (exceção de cadastro desta skill) e trazer a série com `raspar.py baixar` ou `baixar_zip` da `raspagem-web-next`. (d) **Sindicato, associação, entidade de classe ou empresa**: vale só o número que a própria entidade publica, com link; release de empresa (ex.: Vports) é pista, e o número oficial vem da fonte pública correspondente (Antaq). (e) **Indicador com CNPJ** (empresas exportadoras, maiores empregadores, concessões, cooperativas): enriquecer pela base de CNPJ da Receita (download mensal), pela API do CNPJ Aberto (`busca-empresas-cnpj-next`) e pelo Nextor (`lookup_cnpj`), sem gravar dado de pessoa física. Fonte nova achada na rodada entra na lista e na planilha. No relatório, uma tabela com as fontes que mudaram de situação desde a rodada anterior.

8. **Validação semanal das cargas** (pedido do Mário Fernando, 02/12/2026): toda segunda, a função `validar-cargas` do banco (6h30) grava em `lake_sync.validacao_cargas` a situação de cada indicador (em_dia / atrasado / sem_conector / falhou / pesado), e a tarefa agendada "ES em Números · validação semanal das fontes" (7h17) confere a planilha contra o banco, atualiza a coluna "Situação hoje" das fontes que mudaram e as colunas "Última validação" e "Resultado da validação", e avisa Mário. Fonte mensal ou trimestral é conferida também todo dia na semana da divulgação. Os conectores ficam registrados em `lake_sync.conectores_fontes` (motores: sidra_v3, dados_abertos_csv, bcb, json_api, saude, educacao, eleicoes). Dados eleitorais: o ES em Números lê o banco do ES Eleições e o DataFé/Comunhão lê o do Comunhão Eleições, só para leitura; os dois apps coletam direto do TSE. A PNAD Contínua só tem recorte para o ES, a RM da Grande Vitória e Vitória: demografia dos outros municípios vem do Censo 2022, das estimativas, do Registro Civil e do CadÚnico.

### Lista nominal de verificação (fontes por vertical, inventário de 02/12/2026)

Situação em 02/12/2026: **conectada** (coletor do banco traz sozinho), **parcial**, **radar** (leitura diária em `lake_sync.radar_fontes`), **carga avulsa** (entrou uma vez e não se atualiza) ou **não usada**. Prioridade entre colchetes. A cópia viva, com recorte e o que cada fonte traz, é a planilha "ES em Números — fontes de dados por vertical" (https://claude.ai/artifact/8B7HoDWGFe6HxagMMK5wPN): ao mudar a situação de uma fonte, atualizar a planilha e esta lista.

**Macroeconomia e PIB**
- IBGE — Contas Regionais (SIDRA 5938) (governo federal) — API SIDRA — Anual (novembro) — conectada
- IBGE — IPCA e IPCA-15 Grande Vitória (governo federal) — API SIDRA — Mensal (IPCA ~dia 10; IPCA-15 ~dia 25) — conectada
- IBGE — PMC e PMS (varejo e serviços) (governo federal) — API SIDRA — Mensal (meados do mês, 2 meses de defasagem) — carga avulsa [alta]
- IJSN — Indicador Trimestral do PIB (governo estadual) — Download xlsx — Trimestral (mar, jun, set, dez) — conectada
- IJSN — PIB dos Municípios (governo estadual) — Painel e xlsx — Anual (dezembro) — radar
- IJSN — Panorama Econômico e Investimentos Anunciados (governo estadual) — PDF e página — Trimestral / anual — radar
- Banco Central — SGS (séries regionais) (governo federal) — API REST (SGS) — Mensal — carga avulsa [alta]
- Banco Central — Estban (governo federal) — Download mensal — Mensal — parcial [média]
- Ipeadata (governo federal) — API OData — Conforme a série — não usada [média]
- Fecomércio-ES / CNC — ICF, PEIC, ICEC (entidade de classe) — PDF e página — Mensal — radar
- Santander e LCA/BNB — projeções (instituição privada) — PDF — Semestral — radar
- Dieese — Cesta Básica (entidade sindical) — Página e xlsx — Mensal (início do mês) — carga avulsa [média]
- Serasa Experian — inadimplência (instituição privada) — Página (verificar abertura) — Mensal — não usada [baixa]

**Emprego e renda**
- MTE — Novo Caged (governo federal) — Microdados (FTP, .7z) e painel — Mensal (fim do mês seguinte) — conectada
- MTE — RAIS (governo federal) — Microdados PDET (zip) — Anual (set/out) — carga avulsa [alta]
- IBGE — PNAD Contínua trimestral (governo federal) — API SIDRA — Trimestral (fev, mai, ago, nov) — conectada
- IJSN / MTE — Informe Seguro-desemprego (governo estadual) — PDF — Mensal — radar

**Comércio exterior e portos**
- MDIC — Comex Stat (governo federal) — API oficial — Mensal (1ª semana do mês) — conectada
- MDIC — Empresas exportadoras e importadoras (governo federal) — Download — Anual — não usada [alta]
- Antaq — Estatístico Aquaviário (agência reguladora) — Painel e download (zip/txt) — Mensal (~45 dias de defasagem) — carga avulsa [alta]
- Vports — movimentação e line-up de navios (autoridade portuária privada) — Página e release (verificar line-up) — Mensal / diário (line-up) — não usada [média]
- Findes — Atlas Portuário do ES (entidade de classe) — Painel — Anual — carga avulsa [média]

**Finanças municipais e gestão**
- Tesouro — Siconfi (RREO, RGF, DCA, MSC) (governo federal) — API Siconfi — Bimestral / quadrimestral / anual — conectada
- Tesouro — Capag (governo federal) — Download — Anual (cálculo mensal no TCE-ES) — carga avulsa [média]
- Tesouro — Transferências constitucionais (FPM, Fundeb) (governo federal) — Download e API — Decendial / mensal — não usada [alta]
- FNDE — Siope (governo federal) — Download e painel — Anual / bimestral — não usada [alta]
- Ministério da Saúde — Siops (governo federal) — Download e painel — Bimestral — parcial [alta]
- TCE-ES — CidadES / Painel de Controle (tribunal de contas) — Painel (verificar API) — Mensal (prestação de contas) — não usada [alta]
- TCE-ES — IEGM (tribunal de contas) — PDF e painel — Anual — carga avulsa [média]
- Sefaz-ES — arrecadação e IPM do ICMS (governo estadual) — Transparência e dados abertos — Mensal / anual — carga avulsa [alta]
- Portal de Dados Abertos do ES (dados.es.gov.br) (governo estadual) — Catálogo (API de catálogo — verificar) — Conforme o plano de dados abertos de cada órgão — não usada [alta]
- Portal da Transparência do ES (governo estadual) — Download (DadosAbertos) — Mensal — não usada [média]
- CGU — Portal da Transparência (governo federal) — API (chave gratuita) — Mensal — não usada [alta]
- Firjan — IFGF (gestão fiscal) (entidade de classe) — Download xlsx — Anual — não usada [média]
- CLP — Ranking de Competitividade (instituto privado) — Download — Anual — carga avulsa [média]

**Demografia**
- IBGE — Estimativas de população (SIDRA 6579) (governo federal) — API SIDRA — Anual (agosto) — conectada [alta (coletor com erro em 05/11)]
- IBGE — Censo 2022 (governo federal) — API SIDRA — Resultados graduais — conectada
- IBGE — Registro Civil (governo federal) — API SIDRA — Anual (fim de ano) — conectada
- IBGE — Projeções da População (governo federal) — Download — Revisão eventual — carga avulsa [baixa]
- MDS — CadÚnico e Bolsa Família (governo federal) — Download e API (VIS Data) — Mensal — não usada [alta]
- Atlas Brasil — IDHM (Pnud, Ipea e FJP) — Download — Decenal — conectada

**Educação**
- Inep — Censo Escolar (governo federal) — Microdados (zip) e sinopse xlsx — Anual (resultados no 1º trimestre) — parcial [alta]
- Inep — Saeb (proficiência) (governo federal) — Microdados (zip) — Bienal (resultados no 2º semestre do ano seguinte) — não usada [alta]
- Inep — Ideb (governo federal) — Planilhas xlsx — Bienal — parcial [alta]
- Inep — Enem (governo federal) — Microdados (zip) — Anual — carga avulsa [média]
- Inep — Censo da Educação Superior (governo federal) — Microdados (zip) — Anual — não usada [média]
- Inep/MEC — Indicador Criança Alfabetizada (governo federal) — Download — Anual — carga avulsa [média]
- QEdu (Fundação Lemann / Meritt) (instituição privada) — Painel (raspagem; verificar API) — Segue o Inep — não usada [média]
- FNDE — dados abertos (Pnae, Fundeb, transporte) (governo federal) — API de catálogo — Mensal / anual — não usada [média]
- MEC — dados abertos (governo federal) — Catálogo dados.gov.br — Varia — carga avulsa [baixa]
- Sedu-ES — dados abertos da rede estadual (governo estadual) — Download (dados.es.gov.br) — Varia — carga avulsa [alta]
- Sedu-ES — Paebes e Avaliação de Fluência (governo estadual) — PDF e painel — Anual — carga avulsa [alta]
- Capes — pós-graduação (governo federal) — Catálogo de dados abertos — Anual — carga avulsa [baixa]
- Sinepe-ES (escolas particulares) (entidade sindical patronal) — Release e PDF (pista; número vem do Inep) — Irregular — não usada [baixa]
- Todos Pela Educação / Observatório do PNE (organização da sociedade civil) — Painel — Anual — parcial [baixa]

**Saúde**
- DataSUS — SIM e Sinasc (governo federal) — Download (OpenDataSUS / FTP) — Anual (preliminar ao longo do ano) — carga avulsa [alta]
- DataSUS — SIH/SUS (governo federal) — Download FTP — Mensal — carga avulsa [alta]
- DataSUS — CNES (governo federal) — Download FTP e API — Mensal — carga avulsa [alta]
- InfoDengue (Fiocruz/FGV) — Sinan (instituição de pesquisa) — API aberta — Semanal — carga avulsa [alta]
- Ministério da Saúde — cobertura vacinal (SI-PNI) (governo federal) — Painel e OpenDataSUS — Mensal — carga avulsa [média]
- Ministério da Saúde — e-Gestor APS (governo federal) — Download — Mensal / quadrimestral — carga avulsa [média]
- ANS — beneficiários de planos (agência reguladora) — Dados abertos — Mensal — conectada
- Sesa-ES — dados abertos e painéis (governo estadual) — dados.es.gov.br e painéis — Varia — não usada [alta]
- IEPS Data (instituto privado) — Download — Anual — carga avulsa [média]
- TCE-ES — Painel da Saúde (tribunal de contas) — Painel — Trimestral — não usada [média]

**Segurança pública**
- Sesp-ES — Observatório de Segurança (governo estadual) — Painel e PDF — Mensal (1º dia útil) — radar [alta (só leitura, sem série)]
- MJSP — Sinesp VDE (governo federal) — Download csv — Mensal — carga avulsa [alta]
- Fórum Brasileiro de Segurança Pública — Anuário (organização da sociedade civil) — Download xlsx — Anual (julho) — não usada [alta]
- Ipea / FBSP — Atlas da Violência (governo federal e OSC) — Download — Anual — não usada [média]
- Senappen — Sisdepen (governo federal) — Download — Semestral — carga avulsa [baixa]

**Mobilidade e infraestrutura**
- PRF — acidentes (datatran) (governo federal) — Download csv — Mensal — carga avulsa [média]
- Detran-ES — estatísticas (governo estadual) — Página e dados abertos — Mensal — parcial [média]
- Senatran — frota (governo federal) — Download — Mensal — parcial [média]
- Ceturb-ES — Transcol (governo estadual) — Dados abertos e PDF — Mensal — carga avulsa [média]
- ANTT — pedágio, ferrovias (Siade) (agência reguladora) — Dados abertos — Mensal — carga avulsa [alta]
- Anac — transporte aéreo (agência reguladora) — Download csv — Mensal — carga avulsa [média]
- DER-ES — Sistema Rodoviário Estadual (governo estadual) — Página — Anual — carga avulsa [baixa]
- CNT — Pesquisa de Rodovias (entidade de classe) — PDF e download — Anual — carga avulsa [baixa]
- Fenabrave — emplacamentos (entidade de classe) — PDF — Mensal — não usada [média]
- SNIS/Sinisa — saneamento (governo federal) — Download — Anual — carga avulsa [média]
- Anatel — banda larga e telefonia (agência reguladora) — Dados abertos — Mensal — carga avulsa [média]

**Energia, petróleo e gás**
- ANP — produção, royalties, preços e vendas (agência reguladora) — Dados abertos csv — Mensal — carga avulsa [alta]
- Aneel — geração, GD, DEC/FEC, tarifas (agência reguladora) — API de dados abertos — Mensal — carga avulsa [alta]
- ONS — carga e geração (operador do sistema) — API de dados abertos — Diária — não usada [média]
- CCEE — consumo no mercado livre (câmara de comercialização) — Dados abertos (API) — Mensal — não usada [média]
- EPE — Anuário e Balanço Energético (governo federal) — xlsx — Anual (meio do ano) — carga avulsa [média]
- ARSP-ES — informações energéticas e gás canalizado (agência reguladora estadual) — Página e PDF — Anual — carga avulsa [média]
- Absolar — energia solar (entidade de classe) — Infográfico — Mensal — não usada [baixa]
- Findes — Anuário de Petróleo e Gás (entidade de classe) — PDF — Anual — radar

**Mineração e rochas**
- ANM — CFEM (agência reguladora) — Dados abertos csv — Mensal — carga avulsa [alta]
- ANM — Sigmine (títulos minerários) (agência reguladora) — Download (shp) — Diária — não usada [baixa]
- Centrorochas — exportações de rochas (entidade de classe) — Página e BI — Mensal — radar
- Sindirochas (entidade sindical patronal) — PDF (verificar) — Irregular — não usada [baixa]
- Ibram — mineração (entidade de classe) — PDF — Anual — não usada [baixa]

**Indústria**
- IBGE — PIM-PF regional (governo federal) — API SIDRA — Mensal (~40 dias de defasagem) — conectada
- CNI / Findes — ICEI-ES e Sondagem Industrial (entidade de classe) — PDF e xlsx — Mensal — carga avulsa [média]
- Findes — Observatório e anuários setoriais (entidade de classe) — PDF — Anual — radar
- Instituto Aço Brasil (entidade de classe) — Página — Mensal — não usada [baixa]
- Ibá — árvores plantadas e celulose (entidade de classe) — PDF — Anual — não usada [baixa]

**Agropecuária**
- IBGE — PAM, PPM, LSPA, abate, leite (governo federal) — API SIDRA — Mensal (LSPA) / trimestral / anual — parcial [alta]
- Conab — safras e preços (governo federal) — Download xlsx — Quadrimestral (café) / mensal (preços) — radar
- Incaper — Valor Bruto da Produção (governo estadual) — PDF — Anual — carga avulsa [média]
- Banco Central — Sicor (crédito rural) (governo federal) — Dados abertos (API) — Mensal — carga avulsa [alta]
- Cecafé — exportações de café (entidade de classe) — PDF — Mensal — não usada [média]
- CCCV — Centro do Comércio de Café de Vitória (entidade de classe) — Página (verificar) — Irregular — não usada [baixa]
- Idaf — defesa agropecuária (governo estadual) — Página (verificar) — Semestral — não usada [baixa]
- OCB-ES — Anuário do Cooperativismo (entidade de classe) — PDF — Anual — radar

**Construção e imobiliário**
- Sinduscon-ES — CUB e Censo Imobiliário (entidade sindical patronal) — Página e PDF — Mensal (CUB) / semestral (censo) — conectada
- IBGE — Sinapi e PAIC (governo federal) — API SIDRA — Mensal / anual — conectada
- Abecip — financiamento imobiliário (entidade de classe) — PDF e xlsx — Mensal — não usada [média]
- FipeZap — Vitória (instituição privada) — PDF e xlsx — Mensal (início do mês) — carga avulsa [média]
- Ademi-ES (entidade de classe) — Verificar — Verificar — não usada [baixa]

**Turismo**
- Observatório do Turismo do ES (governo estadual) — Página e PDF — Mensal / anual — radar
- IBGE — PMS atividades turísticas (governo federal) — API SIDRA — Mensal / trimestral — conectada
- MTur / Polícia Federal — chegadas internacionais (governo federal) — Download — Mensal — não usada [baixa]
- ABIH-ES — ocupação hoteleira (entidade de classe) — Release — Irregular — carga avulsa [baixa]

**Meio ambiente**
- Iema — qualidade do ar (governo estadual) — Boletim mensal — Mensal — carga avulsa [média]
- Agerh — qualidade da água (IQA) (governo estadual) — Página — Trimestral — carga avulsa [baixa]
- Inpe — Queimadas (governo federal) — API (BDQueimadas) — Diária — carga avulsa [média]
- SOS Mata Atlântica — Atlas (organização da sociedade civil) — Download — Anual — carga avulsa [média]
- SEEG — emissões (organização da sociedade civil) — Download — Anual — carga avulsa [baixa]
- MapBiomas (organização da sociedade civil) — Download e API — Anual — não usada [média]

**Empresas e CNPJ**
- Receita Federal — CNPJ (dados abertos) (governo federal) — Download mensal (zip) — comando baixar_zip — Mensal — não usada [alta]
- CNPJ Aberto — API (serviço privado) — API (chave na memória) — Sob demanda — parcial [alta]
- Nextor — lookup_cnpj / enrich_cnpj (sistema da Next) — MCP — Sob demanda — parcial [alta]
- Mapa de Empresas (gov.br) (governo federal) — Painel e download — Quadrimestral — carga avulsa [média]
- Jucees (governo estadual) — Página e boletim — Mensal — carga avulsa [média]
- CGU — sanções (Ceis/Cnep) e contratos por CNPJ (governo federal) — API (chave gratuita) — Diária — não usada [média]
- Apollo (serviço privado) — MCP — Sob demanda — parcial [baixa]

**Outras matrizes e indicadores**
- TSE / TRE-ES — eleições e eleitorado (justiça eleitoral) — Dados abertos (zip) — Por eleição / mensal (eleitorado) — carga avulsa [média]
- IJSN — Índice de Progresso Social (governo estadual) — PDF e painel — Anual — carga avulsa [baixa]
- Sebrae-ES / Fapes / INPI — inovação e pequenos negócios (instituições diversas) — PDF — Anual — carga avulsa [baixa]
- Observa Vix (Prefeitura de Vitória) (governo municipal) — Coletor próprio — Mensal — conectada

**Acrescentadas em 02/12/2026 (segunda rodada: Connect Fecomércio, Observatório Findes, Sebrae, Sesa, demografia municipal, eleições e novas verticais)**
- [Comércio e serviços] Connect Fecomércio-ES (Fecomércio + Faesa) — Observatório do Comércio (entidade de classe) — Página e painel (verificar exportação) — Mensal — não usada [alta]
- [Indústria] Observatório da Indústria Findes — IAE-Findes (entidade de classe) — PDF e painel — Trimestral / anual — parcial [alta]
- [Macroeconomia e PIB] IJSN — painel de indicadores econômicos (governo estadual) — Painel interativo — Mensal — não usada [média]
- [Empresas e CNPJ] DataSebrae ES — painel de empresas e fichas municipais (serviço social autônomo) — Painel (Power BI) e PDF — Mensal / por edição — não usada [alta]
- [Empresas e CNPJ] DataSebrae ES — Pulso dos Pequenos Negócios e pesquisas (serviço social autônomo) — PDF — Por edição — não usada [média]
- [Empresas e CNPJ] DataSebrae Brasil — Atlas e Observatório Setorial e Territorial (serviço social autônomo) — Painel — Varia — não usada [média]
- [Saúde] Sesa-ES — Cieges (Centro de Inteligência Estratégica) (governo estadual) — Painel (verificar exportação) — Contínuo — não usada [alta]
- [Saúde] Sesa-ES — painéis do e-SUS VS (agravos de notificação) (governo estadual) — Painel — Semanal — não usada [alta]
- [Saúde] Painel da Dengue (Sesa, IJSN, Bombeiros) (governo estadual) — Painel — Semanal — não usada [média]
- [Segurança pública] Observatório MulherES (IJSN) — violência e saúde da mulher (governo estadual) — Painel — Anual — não usada [média]
- [Demografia] IBGE — Censo 2022, tabelas municipais (idade, domicílios, saneamento, escolaridade, rendimento, religião, quilombolas, indígenas, migração) (governo federal) — API SIDRA — Resultados graduais — parcial [alta]
- [Demografia] IBGE — PNAD Contínua (ES, RM Grande Vitória e Vitória; sem recorte para os demais municípios) (governo federal) — API SIDRA — Trimestral (último: 3º tri 2026) — parcial [alta]
- [Demografia] IBGE — Cadastro Central de Empresas (Cempre) (governo federal) — API SIDRA — Anual — não usada [alta]
- [Demografia] IBGE — Munic e Estadic (governo federal) — API SIDRA e download — Anual / irregular — não usada [média]
- [Demografia] Fundação João Pinheiro — déficit habitacional (instituição pública estadual de MG) — Download — Irregular — não usada [média]
- [Assistência social] MDS — Censo Suas e RMA (Cras e Creas) (governo federal) — Download — Anual / mensal — não usada [média]
- [Assistência social] INSS / Previdência — benefícios por município (governo federal) — Dados abertos — Mensal — não usada [média]
- [Cultura e esporte] Ancine — OCA (salas e público de cinema) (agência reguladora) — Dados abertos — Anual — não usada [baixa]
- [Turismo] MTur — Cadastur (governo federal) — Dados abertos — Mensal — não usada [média]
- [Turismo] MTur — Mapa do Turismo Brasileiro (governo federal) — Download — Bienal — não usada [baixa]
- [Meio ambiente] Inmet — estações meteorológicas (governo federal) — API — Diária — não usada [média]
- [Meio ambiente] MIDR — S2iD (desastres e defesa civil) (governo federal) — Download — Contínuo — não usada [média]
- [Meio ambiente] ANA — Hidroweb (agência reguladora) — API — Diária — não usada [baixa]
- [Agropecuária] MPA — Registro Geral da Pesca (governo federal) — Dados abertos — Anual — não usada [baixa]
- [Agropecuária] MDA — Cadastro da Agricultura Familiar (CAF) (governo federal) — Painel — Mensal — não usada [baixa]
- [Outras matrizes e indicadores] CNJ — Justiça em Números e DataJud (TJES) (Poder Judiciário) — Download e API — Anual — não usada [média]
- [Outras matrizes e indicadores] Susep — seguros por UF (SES) (agência reguladora) — Download — Mensal — não usada [baixa]
- [Outras matrizes e indicadores] B3 — investidores pessoa física por UF (instituição privada) — Página (verificar) — Mensal — não usada [baixa]
- [Democracia e eleições] ES Eleições (app da casa) — resultados, seções e perfil do eleitorado, coletados direto do TSE (sistema da Next) — Leitura do banco do app (só leitura) — Por eleição / mensal (eleitorado) — parcial [alta]
- [Democracia e eleições] Comunhão Eleições 2026 (app da casa) — resultados nacionais e bancada evangélica, coletados direto do TSE (sistema da Next) — Leitura do banco do app (só leitura) — Por eleição — parcial [média]
- [Democracia e eleições] TSE — filiados partidários e prestação de contas (justiça eleitoral) — Dados abertos (zip) — Mensal (filiados) / por eleição — não usada [média]

### Mapa de busca por tema

| Tema | Termos |
| --- | --- |
| Capa / Macroeconomia | Terceira Ponte vista aérea; Vitória vista aérea |
| Turismo | Convento da Penha; praia Guarapari; Pedra Azul |
| Agropecuária | café conilon; lavoura; pimenta-do-reino |
| Rochas Naturais | rochas ornamentais; mármore; granito; Cachoeiro |
| Comércio Exterior | Porto de Vitória; Portocel; contêiner |
| Indústria | ArcelorMittal; usina; fábrica; Suzano |
| Energia | FPSO; plataforma de petróleo; energia solar |
| Emprego e Renda / Comércio e Serviços | calçadão; comércio rua; trabalhadores |
| Educação | sala de aula; escola |
| Saúde | hospital; atendimento |
| Infraestrutura | aeroporto de Vitória; rodovia; Terceira Ponte |
| Meio Ambiente | Reserva Natural Vale; Mata Atlântica |
| Economia Criativa | paneleiras; artesanato |
| Cooperativismo | cooperativa |
| Segurança Pública | polícia militar; viatura |
| Democracia | Assembleia Legislativa ES |
| Municípios | nome da cidade |

## Saída

- **Semanal**: resposta curta só com o que mudou desde a última rodada (coletores, dados novos, erros novos, até 3 fotos por tema), cada item com link da fonte e a ação proposta.
- **Mensal (ou primeira rodada do mês)**: documento no tipo Docs, título "ES em Números — Verificação #N", com as seções: Resumo (o que resolver primeiro), Erros visíveis no site (tabela indicador · no site · problema · correção), Problemas estruturais, Números novos para atualizar (tabela com fonte), Próximas divulgações, Fotos (tabela tema · sugestão com link do NX Fotos · autor e ano + lacunas), Fontes.
- Antes de entregar, reconferir cada número contra a base e a fonte; contagens vêm de SQL, não de estimativa.
- Se Mário aprovar correções, aplicar pela base do projeto Lovable apenas o que ele aprovou, com SELECT antes e depois, e registrar o que mudou.

## Referência — 1ª rodada (24/10/2026)

330 indicadores públicos em 21 temas; 154 séries no padrão estimado; 14 erros visíveis; coletores IPCA/IPCA-15 (IBGE timeout desde 23/10), Conab e CUB com falhas; chaves de API em texto puro em site_settings (recomendado mover para secrets e rotacionar). Usar como linha de base para dizer o que foi corrigido.

## Referência — 25/11/2026

PIB do ES 2024 oficial (R$ 233,6 bi, +2,5%) e 2025 pelo IJSN (R$ 248,4 bi, base anterior à revisão); 2026 só como acumulado no ano (+4,8% jan–jun). O IJSN não publica projeção anual do PIB: projeções de 2026 no site são de Fecomércio-ES, Santander e LCA. `lake_sync.publicar()` corrigida (parada de 24 a 25/11 por 40 colisões de carga avulsa do Siconfi). Radar de fontes criado com 17 fontes.