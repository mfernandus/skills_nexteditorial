---
name: "enriquecimento-next"
description: "Enriquecimento de cadastros da Next: empresas (CNPJ Aberto, Receita, Nextor), locais do Destinos ES, agenda de Diversão e arte, autoridades e políticos, prospecção de pessoas no mundo corporativo (Apollo, Firecrawl, LinkedIn) e contatos do Nextor (Lemit e raspagem de rede social, só de quem já é cadastro)."
---

# Enriquecimento de cadastros da Next

**Grafia da marca** (decisão do Mário Fernando de 1º/12/2026, Manual de Redação da Next): a marca se escreve **PróCidade**. Onde esta skill ainda escreve "Prócidade", vale a grafia nova.

Criada em 29/11/2026 a pedido de Mário Fernando e ampliada no mesmo dia (autoridades, prospecção
corporativa, redes oficiais na agenda, aviso de falhas e monitor das APIs). É a skill que junta, numa ordem só, todas as fontes
que a casa já tem para achar e completar dados de **empresas, estabelecimentos, eventos e pessoas com
quem a Next se relaciona**. Não repete as regras das skills que já existem: chama cada uma no ponto
certo.

Responder sempre em português do Brasil. Nada de caixa alta.

## 0. Skills e ferramentas que esta skill usa

| Recurso | Para quê | Regras em |
|---|---|---|
| Nextor (`search_internal`, `search_clients`, `search_contacts`, `lookup_cnpj`, `enrich_cnpj`) | saber se já é cliente, lead ou contato; dados da Receita pelo Nextor | MCP do Nextor |
| Nextor com Lemit (`enrich_crm`, `get_enrichment`, `enrich_person`, `lookup_cpf`) | completar contatos e leads do Nextor (seção 5) | seção 5 desta skill |
| CNPJ Aberto | ficha completa da empresa: razão social, nome fantasia, CNAE, situação, endereço, telefone e e-mail da empresa, sócios, filiais | `busca-empresas-cnpj-next` |
| Busca de lugares do Google (`places_search`, e a API do Google pelo painel do mapas) | estabelecimento: telefone, horário, aberto agora, endereço, site | `atualizacao-mapas-destinos-es` |
| Firecrawl (script `raspar.py`, 4 contas em ordem, e conector) | sites oficiais feitos em JavaScript, `map` de sites, busca com texto; busca de pessoas e empresas B2B (`people_company_search`) | `raspagem-web-next` e seção 4B |
| Apollo.io (conector) | achar pessoas por cargo, empresa, setor e região; LinkedIn, e-mail e telefone de trabalho | seção 4B |
| TSE, app de eleições do ES, APIs da Câmara e do Senado, sites de prefeituras, Ales e Governo | autoridades e políticos | seção 4A |
| WebSearch e WebFetch | primeira leitura de tudo (não gastam crédito) | — |
| Navegador (Claude in Chrome, logado como Mário) | ler LinkedIn, Instagram e Facebook **um perfil por vez, só leitura** | `chrome-browser` e seção 6 |
| Base de fontes de Diversão e arte | agenda, casas, bilheterias, artistas | `diversao-e-arte-esbrasil` |
| Monitor das APIs (tarefa agendada, 6h47 e 17h47) | testa Firecrawl, CNPJ Aberto, Nextor e Apollo e avisa Mário | seção 10 |

**Chaves:** só na memória geral, nunca na skill: `/areas/raspagem-chaves.md` (Firecrawl) e
`/areas/cnpj-aberto-api.md` (CNPJ Aberto). Lemit e Apollo entram pelos conectores, sem chave aqui.

**Site da Receita (consulta de CNPJ e comprovante):** tem captcha, que o Claude não resolve. Os dados
da Receita entram pelo CNPJ Aberto (base pública mensal da Receita) e pelo `lookup_cnpj` do Nextor. O
comprovante oficial, quando for preciso para contrato, Mário ou a equipe tiram no site.

## 1. Escolha do modo

| Pedido | Modo |
|---|---|
| empresa, razão social, nome fantasia, CNPJ, sócios, "quem é essa empresa" | 2 · Empresa |
| restaurante, bar, hotel, atrativo, loja, "está aberto?", telefone de um lugar, promoções | 3 · Estabelecimento |
| artista, show, festa, festival, "onde fulano toca no fim de semana", programação de uma casa | 4 · Agenda |
| prefeito, vereador, deputado, senador, governador, secretário, partido, mandato, "quem é o prefeito de" | 4A · Autoridades e poder público |
| achar pessoas por cargo, empresa, setor ou região; "quem é o diretor de marketing da empresa X"; lista de decisores para prospecção | 4B · Prospecção corporativa |
| contato ou lead do Nextor, "completar o cadastro de fulano", aniversário, telefone de um contato | 5 · Pessoa no Nextor |

Um pedido pode cruzar modos (ex.: casa de show → modo 3 para a casa, modo 4 para a programação, modo
2 para o CNPJ).

## 2. Modo empresa

1. **Nextor primeiro** (`search_internal`): já é cliente, lead ou contato? Qual executivo é dono?
2. **CNPJ Aberto** pela skill `busca-empresas-cnpj-next` (ficha por CNPJ, ou busca avançada por nome,
   cidade e CNAE para achar o CNPJ). Sem cota no dia: `lookup_cnpj` ou `enrich_cnpj` do Nextor.
3. **Web** para o que a Receita não tem: site, marca, produtos, notícias, redes oficiais da empresa.
4. Nome fantasia e razão social: casar os dois. Empresa conhecida pelo nome fantasia é buscada pelo
   nome no Google e na busca avançada do CNPJ Aberto; o CNPJ achado confirma a razão social.
5. **Sócios:** só nome e qualificação, e só quando o assunto pedir (decisor de uma proposta, pauta).
   CPF parcial e faixa etária de sócio nunca saem do arquivo de trabalho.

Saída: ficha com razão social, nome fantasia, CNPJ, situação e data, CNAE principal, porte, endereço,
telefone e e-mail **da empresa**, site, redes oficiais, situação no Nextor. Cada campo com a fonte e a
data ("Receita via CNPJ Aberto, base mm/aaaa"; "site oficial, dd/mm").

Gravar no Nextor (`create_client`, `update_client`) só quando Mário pedir, ou quando a rotina que
chamou esta skill já tiver essa ordem.

## 3. Modo estabelecimento (Destinos ES e afins)

Ordem das fontes:

1. **Google (busca de lugares):** nome, endereço, telefone, site, horário, aberto agora, faixa de preço.
   No Destinos ES, pela API do Google do painel, como manda `atualizacao-mapas-destinos-es`.
   Tudo que for do Destinos ES roda só no Mac antigo (deviceId `3d303eb2-37f7-4123-9f9c-41ed9726f567`),
   regra do Mário de 01/12/2026; sem ele conectado, a tarefa é adiada, nunca levada a outro Chrome.
2. **Site oficial do lugar:** cardápio, promoções, reservas, horários especiais. WebFetch; se abrir vazio
   por JavaScript, `scrape` pela `raspagem-web-next`. **Raspagem liberada no Destinos ES** (decisão de
   Mário Fernando, 02/12/2026): quando o site oficial não é conhecido, ou a página certa (cardápio,
   promoções, horário) não aparece por WebFetch nem por busca comum, use também `search` (achar o site
   ou a página) e `map --busca` (descobrir a página dentro do próprio site) da `raspagem-web-next`, não
   só o `scrape` de reserva. Force a busca até achar o conteúdo pretendido, nesta ordem — WebFetch →
   `search`/`map` → `scrape` — antes de marcar "não encontrado"; as páginas da seção 3 da
   `raspagem-web-next` (o que nunca se raspa) continuam fora, mesmo liberada.
3. **iFood e plataformas de reserva:** cardápio, faixa de preço, se está funcionando.
4. **CNPJ:** casar o lugar com o CNPJ (telefone, e-mail ou nome + endereço), pela regra de casamento de
   `atualizacao-mapas-destinos-es`. "Ativa" na Receita não prova que o lugar funciona: o Google confirma.
5. **Instagram e Facebook oficiais do lugar:** promoções do dia e da semana, horário de feriado, aviso
   de fechado, cardápio do dia. Leitura no navegador (seção 6), perfil por perfil, só para confirmar
   ou completar o que já está sendo atualizado.

**Promoção:** só a publicada pelo próprio estabelecimento (site, perfil oficial ou plataforma), com
validade. Sem validade clara, registrar com a data em que foi vista e "validade não informada".

**Aberto ou fechado:** "aberto agora" do Google vale para o momento. Fechado temporariamente ou
definitivamente no Google, no perfil oficial ou na Receita (baixada) vai para a curadoria do mapas, não
para exclusão direta.

Saída por lugar: nome, CNPJ e razão social, endereço, telefone e WhatsApp oficiais, site, perfis
oficiais, horário por dia, aberto agora, faixa de preço, promoções vigentes com validade, fonte e data
de cada campo. A gravação no mapas segue `atualizacao-mapas-destinos-es` (fotos, crédito, curadoria).
Nota e avaliações do Google: só no resumo de avaliações do painel, como a skill do mapas já faz; nunca
copiar texto de avaliação.

## 4. Modo agenda (Diversão e arte)

1. **Base de fontes** de `diversao-e-arte-esbrasil` (agenda oficial, centros culturais, bilheterias,
   casas, artistas), na ordem dela.
2. **"Onde fulano toca":** agenda oficial do artista (site, link na bio, release) → bilheterias
   (Sympla, Zig, Blueticket, Eventim, Ingresse, Meaple, Let's Events) pelo nome do artista → site e
   perfil oficial das casas da base → `search` do Firecrawl com `--dias 7` ("nome + show",
   "nome + agenda"). Perfil do artista no Instagram confirma data e casa; preço e venda se confirmam na
   bilheteria.
3. **Programação de uma casa ou festival:** site oficial → bilheteria → Instagram e Facebook oficiais
   (seção 6).
4. **Instagram e Facebook oficiais de artistas, casas e festivais** entram sempre na agenda: anúncio de
   show, atração da noite, line-up, mudança de horário, cancelamento e promoção de entrada. Muitas casas
   da base divulgam quase só por lá. Leitura no Chrome logado de Mário, perfil por perfil (seção 6);
   preço e venda se confirmam na bilheteria.
5. Pista (agregador, imprensa, perfis de agenda) nunca é fonte: confirmar na fonte oficial.

Saída por evento: artista, casa, cidade, data, horário, preço como a fonte publica, onde comprar, link
oficial, fonte e data. Publicação segue `diversao-e-arte-esbrasil` e `padrao-publicacao-next`.

## 4A. Modo autoridades e poder público

Para quem ocupa cargo público: dados do cargo são públicos e vêm só de fonte oficial. Serve ao
comercial (prefeituras, Governo, Ales), às skills `politica-esbrasil` e `politica-comunhao`, à PróCidade e
ao Nextor.

| O que buscar | Fonte oficial |
|---|---|
| Prefeito, vice e vereadores eleitos, partido, votos | TSE (dados abertos e DivulgaCand) e o app de eleições do ES (Lovable, workspace Mario2) |
| Prefeito e secretários em exercício, gabinete, assessoria de imprensa | site da prefeitura; as que bloqueiam leitura automática (lista da `raspagem-web-next`), pelo navegador |
| Deputados estaduais, Mesa, comissões | site da Ales, pelo navegador (bloqueia leitura automática) |
| Deputados federais e senadores | API de dados abertos da Câmara (dadosabertos.camara.leg.br) e do Senado; a página /biografia da Câmara não se raspa |
| Governador, vice, secretariado do ES | es.gov.br e sites das secretarias |
| TJES, TCE-ES, MPES, órgãos federais no ES | sites oficiais |
| Atuação e falas públicas | site oficial, redes oficiais do mandato (navegador, seção 6); imprensa só como pista |

Saída por autoridade: nome, cargo, partido, mandato (início e fim), órgão, contato oficial do gabinete
e da assessoria, redes oficiais do mandato, fonte e data. Cargo de confiança muda sem aviso: conferir
a data da fonte e marcar "a confirmar" o que tiver mais de 90 dias.

Telefone pessoal, aniversário e dados privados de autoridade seguem o modo 5: só se já for contato do
Nextor, só pela Lemit e só com o sim de Mário. Fé, igreja e vida pessoal de político seguem as regras
da `politica-comunhao` (só o que for público e declarado em fonte aceita).

## 4B. Modo prospecção corporativa (achar pessoas)

Para achar decisores e profissionais no mundo corporativo e levar ao Nextor. **Raspagem do LinkedIn
liberada** (decisão de Mário Fernando, 02/12/2026): pesa o risco antes de cada raspagem com login —
é o motivo mais comum de o LinkedIn suspender a conta usada para acessá-lo, e se for a conta de
Mário a suspensão atrapalha o que a casa já faz por ela. Prefira as bases B2B licenciadas (Apollo,
Firecrawl) como ponto de partida e o LinkedIn, logado ou pela raspagem, para achar o que elas não
têm e para conferir.

| Ferramenta | Uso |
|---|---|
| Apollo.io (conector) | busca por cargo, senioridade, empresa, setor, cidade e porte (`apollo_mixed_people_api_search`); enriquecimento de uma pessoa (`apollo_people_match`); e-mail e telefone de trabalho gastam crédito |
| Firecrawl (`people_company_search`, `people_company_enrich`, skills `Firecrawl:find-leads` e `Firecrawl:enrich-lead`) | base B2B liberada junto com o Apollo desde a primeira rodada (decisão de Mário Fernando, 02/12/2026), não só quando falta no Apollo; e-mail de trabalho pago |
| LinkedIn no Chrome de Mário | busca e leitura de perfil, uma pessoa por vez, só para confirmar cargo atual e trajetória (seção 6) |
| Nextor (`search_internal`, `search_contacts`, `search_leads`) | cruzar antes de gravar, para não duplicar e respeitar o dono da carteira |

**Fluxo:**
1. Alvo definido por Mário ou pela rotina: cargo, setor, região, lista de empresas (ex.: patrocinadores
   do Livro 100, clientes do Cadernos de Verão, indústrias do ES).
2. **Raspagem de pessoas liberada** (decisão de Mário Fernando, 02/12/2026): busca no Apollo e no
   Firecrawl (`people_company_search`) já na primeira rodada, as duas bases juntas, não só o Firecrawl
   como reserva do que faltar no Apollo. Empresa casada com o CNPJ (modo 2) quando for do ES.
3. Cruzamento com o Nextor: já é contato, já é lead, é novo. Empresa de carteira de outro executivo
   é sinalizada.
4. Mostrar a lista a Mário com o custo em créditos (Apollo e Firecrawl) antes de revelar e-mails e
   telefones de trabalho e antes de gravar.
5. Com o sim, gravar os novos como leads (`create_lead`) com nome, cargo, empresa, LinkedIn, e-mail e
   telefone de trabalho e a fonte ("Apollo, dd/mm/aaaa"). Contato existente: só atualizar cargo e
   empresa quando mudaram.
6. Dados pessoais (celular pessoal, aniversário) só pelo modo 5, depois que a pessoa já estiver no
   Nextor.

Saída: tabela com nome, cargo, empresa, cidade, LinkedIn, e-mail e telefone de trabalho (se revelados),
situação no Nextor, fonte. Linha de custo: "Prospecção: N créditos Apollo, N créditos Firecrawl".

## 5. Modo pessoa no Nextor

Vale **só para o Nextor** e **só para pessoas com quem a Next já se relaciona**: contato ou lead
cadastrado (cliente, anunciante, fonte, parceiro, convidado de evento). Decisão de Mário em 29/11/2026:
o objetivo é manter o CRM completo para o relacionamento (aniversário, telefone que funciona, e-mail
certo), não pesquisar quem não tem relação com a casa.

**Ordem:**

1. **Nextor:** `search_internal` e `search_contacts`. Sem cadastro, a pessoa não entra neste modo
   (cadastrar primeiro, com Mário ou com o executivo responsável, pela regra da casa).
2. **Agenda de contatos de Mário e Gmail** (preferência dele para busca de pessoa).
3. **Perfil profissional:** LinkedIn no navegador (cargo, empresa, trajetória, temas que a pessoa
   publica), site da empresa, imprensa. É o que alimenta cargo, empresa e interesses profissionais.
4. **Lemit pelo Nextor** para telefone, e-mail e data de nascimento:
   - `get_enrichment` antes, para não pagar duas vezes;
   - `enrich_crm` com `subject_type` e `id`. A consulta é paga e grava no cadastro, por isso pede
     `confirm: true`: **mostrar a Mário quem será enriquecido e quantas consultas, e só rodar com o sim
     dele** (pode ser um sim para um lote);
   - `enrich_person` e `lookup_cpf` só para conferir um caso duvidoso, sem gravar.
5. **Telefone que mais usa:** o que a Lemit marcar como WhatsApp e mais recente; se houver o número que
   a pessoa usa com a Next (e-mail, assinatura, conversa), ele vale mais que o da base.

**Campos que se usam no Nextor:** telefones (com a marca de WhatsApp), e-mails, data de aniversário,
cargo, empresa, LinkedIn, interesses profissionais. **Fica no cadastro e não se usa nem se repassa:**
renda, score, vínculos familiares, participação societária de pessoa física, endereço residencial.
Esses campos podem vir da Lemit; não vão para relatório, resumo, proposta, matéria ou conversa com a
equipe.

**Nunca:**
- usar este modo para quem não está no Nextor ou não tem relação com a casa — raspagem ou leitura de
  rede social para dado pessoal (telefone, aniversário) **só vale para quem já está cadastrado**,
  nunca para achar gente nova (decisão de Mário Fernando, 02/12/2026; liberação da seção 6);
- levar dado deste modo para fora do Nextor (matéria, doc, planilha, Drive, WhatsApp de grupo);
- consultar Lemit em lote sem o sim de Mário;
- gravar no Nextor dado pessoal achado por rede social sem marcar a fonte ("rede social, dd/mm") —
  nunca misturado, sem dizer de onde veio, com o que saiu da Lemit.

**LGPD:** se a pessoa pedir para sair da base ou corrigir dados, o cadastro é corrigido ou desativado
no mesmo dia, e esta skill não o enriquece de novo.

## 6. Leitura de redes sociais no navegador

- Carregar `chrome-browser`. Usar o Chrome em que Mário está logado (perguntar qual, se houver mais de
  um). No Destinos ES, sempre o Mac antigo (deviceId `3d303eb2-37f7-4123-9f9c-41ed9726f567`). Login, senha e confirmação de acesso são sempre de Mário.
- **Só leitura**, um perfil por vez: nunca seguir, curtir, comentar, mandar mensagem nem aceitar nada.
- **Raspagem automática de Instagram, Facebook, X ou LinkedIn liberada** (decisão de Mário Fernando,
  02/12/2026, `raspagem-web-next` seção 3). Continua valendo o risco: é o motivo mais comum de a rede
  suspender a conta usada para acessá-la; prefira perfil sem login quando a rede permitir e use o
  navegador logado de Mário (como já manda esta seção) quando a conta dele for necessária.
- **Estabelecimentos, casas, festivais e artistas:** perfil oficial, para promoção, horário, aviso,
  programação e data de show.
- **Pessoas (modo 5):** LinkedIn, Facebook e Instagram liberados também para dado pessoal (telefone,
  aniversário, cidade) **só de quem já está cadastrado no Nextor** (decisão de Mário Fernando,
  02/12/2026) — continua proibido para achar ou qualificar gente nova (isso é modo 4B, só dado
  profissional). A Lemit (seção 5, item 4) é sempre a primeira fonte, por ser base paga e mais
  confiável para telefone e data de nascimento; a leitura ou raspagem de rede social entra depois,
  para o que a Lemit não tiver ou não confirmar — nunca como primeira fonte nem para dobrar uma
  consulta já paga. Aviso: dado pessoal tirado de rede social sobre terceiro é tratamento de dado
  pessoal pela LGPD mesmo sendo público no perfil; a base está no relacionamento comercial já
  existente com o contato (o mesmo motivo que já ampara a consulta à Lemit), e a regra de correção
  e saída da base no fim desta seção continua valendo para esse dado também.
- Fechar as abas abertas ao terminar.
- **Pré-requisitos:** Mário logado no Instagram e no Facebook no Chrome usado; nas tarefas agendadas
  que leem redes, computador ligado e Chrome aberto no horário. Sem login ou sem o Chrome, a rodada
  segue com site, bilheteria e Google e registra "redes não lidas" na nota.

## 7. Saída e registro

- Toda resposta traz, por campo, a **fonte e a data**. O que não foi confirmado fica marcado
  ("a confirmar") e não é gravado como certo.
- Quando gravar: Nextor (modos 2, 4A, 4B e 5), painel do mapas (modo 3), NX Feed (modo 4, pela rotina).
- Linha de custo no fim: "Enriquecimento: N consultas CNPJ Aberto, N créditos Firecrawl, N consultas
  Lemit, N créditos Apollo".
- Linha de falhas no fim (seção 10): "Falhas: ..." ou "Falhas: nenhuma".

## 8. Atualização contínua

**Já no ar:** "Monitor das APIs de raspagem e enriquecimento" (6h47 sempre, 17h47 só com problema),
criado em 29/11/2026. Log em `/areas/monitor-apis-log.md` na memória.

Rotinas sugeridas (criar só com o ok de Mário, como tarefa agendada):

| Rotina | Frequência | O que faz |
|---|---|---|
| Locais do Destinos ES | semanal, por lote de municípios | confere telefone, horário, aberto/fechado e promoções; o que mudou vai para a curadoria |
| Agenda do fim de semana | quinta e sexta | artistas e casas da base de Diversão e arte |
| Contatos do Nextor | mensal | lista os contatos ativos sem telefone, e-mail ou aniversário e pede a Mário o sim para enriquecer pela Lemit |

## 9. Tetos

- CNPJ Aberto: 200 consultas por dia na conta toda (`busca-empresas-cnpj-next`).
- Firecrawl: tetos da `raspagem-web-next` (conversa de Mário: 30 por pedido).
- Lemit: só com o sim de Mário, contando as consultas antes.
- Apollo e Firecrawl (pessoas): mostrar o custo antes de revelar contatos ou gravar; lote só com o sim
  de Mário.
- Navegador: perfil por perfil, sem varredura em massa.

## 10. Falhas: aviso na hora

Decisão de Mário em 29/11/2026 ("eu não posso errar nisso"). Vale em qualquer conversa, rotina ou skill
que use esta skill.

1. **Toda chamada tem resposta conferida.** Firecrawl, CNPJ Aberto, Lemit (pelo Nextor), Apollo, busca de
   lugares do Google e navegador: HTTP diferente de 200, erro da ferramenta, resposta vazia ou página
   vazia contam como falha. Nunca seguir como se tivesse dado certo.
2. **Uma nova tentativa** depois de 60 segundos. Falhou de novo: é falha.
3. **Force a busca do conteúdo pretendido antes de desistir** (decisão de Mário Fernando, 02/12/2026):
   falha de uma fonte não é motivo para marcar "a confirmar" enquanto houver alternativa na cadeia do
   modo (Firecrawl ↔ WebFetch/WebSearch; CNPJ Aberto ↔ `lookup_cnpj` do Nextor ↔ busca pelo nome no
   Google e na web; Apollo ↔ Firecrawl). Só sai como "a confirmar" o que não foi achado depois de
   esgotada toda a cadeia da fonte, nunca o que falhou numa única tentativa.
4. **Aviso imediato a Mário** (PushNotification e SendUserMessage), mesmo no meio da rodada, numa linha:
   o que parou, a mensagem de erro (sem chave), o efeito e o que ele precisa fazer. **CNPJ Aberto e
   busca na web têm regra própria** (decisão de Mário Fernando, 02/12/2026): o CNPJ Aberto falhar
   sozinho não avisa (a cadeia segue por `lookup_cnpj` do Nextor e pela busca na web); o aviso só sai
   quando o CNPJ Aberto **e** a busca na web (WebSearch/WebFetch e a raspagem, onde liberada) falharem
   para o mesmo dado, porque aí não sobrou alternativa. As demais fontes avisam na primeira falha sem
   alternativa, como já faziam. Exemplos:
   - "Firecrawl parado: as 4 contas sem crédito. A agenda segue só com leitura comum. Compre créditos ou
     mande outra chave."
   - "CNPJ Aberto e busca na web falharam para <empresa>: nenhuma fonte confirmou o CNPJ. Fica como 'a
     confirmar'."
   - "Lemit pelo Nextor falhou no contato N (erro X). Nada foi gravado. Fale com o Brendew."
   - "Chave do CNPJ Aberto não está na memória geral (/areas/cnpj-aberto-api.md)."
5. **Seguir pela alternativa** sem inventar dado: Firecrawl → WebFetch e WebSearch; CNPJ Aberto →
   `lookup_cnpj` do Nextor → busca pelo nome no Google e na web; Apollo → Firecrawl; Lemit → nada (não
   há alternativa; o contato fica pendente). O que não pôde ser confirmado depois de esgotada a cadeia
   sai marcado "a confirmar" e não é gravado como certo.
6. **Nota da rodada:** uma linha "Falhas: ..." com cada falha, horário e alternativa usada; "Falhas:
   nenhuma" quando tudo respondeu.