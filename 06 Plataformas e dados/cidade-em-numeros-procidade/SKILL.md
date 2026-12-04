---
name: "cidade-em-numeros-procidade"
description: "Cria ou atualiza o portal \"{Cidade} em Números\" de qualquer um dos 78 municípios do ES em {cidade}.procidade.com, na plataforma PróCidade: lê as vocações, desenha layout e conteúdo a partir delas, mobile primeiro, com projeções validadas e a seção \"Para onde vai {Cidade}\", usando ES em Números, NX Fotos, Destinos ES, prefeitura, Governo do ES, IBGE, web e NXtab."
---

# Cidade em Números (PróCidade)

**Grafia da marca** (decisão do Mário Fernando de 1º/12/2026, Manual de Redação da Next): a marca se escreve **PróCidade**. Onde esta skill ainda escreve "Prócidade", use "PróCidade" em todo texto que aparece no portal (cabeçalho, rodapé, títulos, cards, legendas, créditos). Endereços, pastas e nomes técnicos ({cidade}.procidade.com, `utm_source=procidade`, nome do projeto no Lovable e de assets) não mudam.

Use quando Mário pedir o site de uma cidade ("{cidade}.procidade.com", "{Cidade} em Números", "faz igual Piúma / Conceição da Barra para {cidade}") ou pedir para atualizar o portal de uma cidade que já existe. A única entrada necessária é o nome do município (com ou sem acento) ou o código IBGE. Responder sempre em pt-BR.

O portal é um cadastro dentro da plataforma Prócidade: um código, um banco, um painel, by NextLab, conectado ao ES em Números. **Nunca remix.** O que diferencia uma cidade da outra não é só trocar números: o **layout** e o conteúdo são desenhados a partir das **vocações** do município. Duas cidades com vocações principais diferentes não podem sair com a mesma cara. Exemplo: a Serra pede indústria, turismo praiano, turismo rural e o peso do PIB; uma cidade do Caparaó pede café, montanha e agroturismo.

## 0. Antes de começar

- Carregar a skill `estilo-redacao-next` (partes 1, 2 e 4, com a 2.5) e segui-la em todos os textos do portal: títulos de seção, textos de vocação e de indicador, cards, legendas e "Para onde vai {Cidade}" (decisão do Mário Fernando de 30/11/2026: Prócidade adota o estilo da ES Brasil). Layout, dados e projeções continuam como esta skill manda.

- Ler a versão atual do registro canônico da Ponte (PróCidade — Site Municipal, Google Doc `1qgURwKGrFRfvvFzVvbuzc6CNIb7m57DQCaBAHhSCXjw`). Se não abrir, avisar na hora e não dizer que está sincronizado.
- Ler no projeto Lovable **Prócidade** (`eefc77b7-2f49-43bc-9992-fdf24df5497d`, workspace Mario2): o conhecimento do projeto, o `AGENTS.md` e o `docs/manual-reconstrucao-procidade.md` (seções 7, 9, 13, 16 e 20). As regras deles valem sobre esta skill se divergirem; nesse caso, avisar Mário.
- Modelo: rodar em Opus (análise de vocações, projeções, vetorização do mapa e conferência pedem). A carga mecânica de SQL e a troca de fotos depois de aprovado podem ir para Sonnet.
- Edição de código só pelo agente do Lovable (`send_message`, que gasta créditos do workspace). Mudança grande vai primeiro com `plan_mode=true`. Conferir cada rodada com `get_diff`.
- Toda instrução ao agente diz o que ele não pode tocar: nada em outra cidade além do pedido, nada no banco de outra cidade. No `get_diff`, conferir arquivo por arquivo; mudança que ninguém pediu (em 01/12/2026 o agente trocou sozinho uma foto de Conceição da Barra, inclusive no banco) vai para o Mário antes de publicar, para ele confirmar ou desfazer. Antes de publicar, ver se a versão leva rodadas de outras conversas e dizer isso ao Mário.
- Conferir os créditos do workspace Mario2 antes de começar (`get_project`; status `out_of_credits` bloqueia código). Sem créditos, adiantar tudo o que não depende do agente (perfil, vocações, banco por SQL, projeções, fotos tratadas em zip, peças do NXtab e a instrução redigida) e avisar Mário que falta recarregar. Uma cidade nova custou cerca de 40 créditos em 3 rodadas (Domingos Martins, 01/12/2026).
- Ler a seção 13 (cidades de referência): Piúma, Conceição da Barra e Domingos Martins mostram como cada regra ficou aplicada.

## 1. Endereço {slug}.procidade.com

O endereço público da cidade é `{slug}.procidade.com`, com o mesmo slug da plataforma: minúsculo, sem acento e com hífen (ex.: `serra.procidade.com`, `conceicao-da-barra.procidade.com`).

Conferir primeiro se o subdomínio já funciona: `curl -sI https://piuma.procidade.com`. Se funcionar, pular para a seção 2.

Se ainda não funcionar, isto é **uma etapa de plataforma feita uma vez só**, que vale para todas as cidades. Ela muda o endereço aprovado em 19/11 (`procidade.com/{cidade}`), então exige o ok do Mário antes de qualquer mudança de DNS ou publicação:

1. **DNS na Cloudflare da Next:** registro curinga `*.procidade.com`, com proxy ligado.
2. **Worker na Cloudflare** em `*.procidade.com/*`: lê o subdomínio e serve a página da plataforma, sem redirecionar. `serra.procidade.com/tema/economia` entrega `procidade.com/serra/tema/economia`. Subdomínio que não é cidade ativa leva a `procidade.com`. As rotas `/auth`, `/admin` e `/api` continuam só em `procidade.com`.
3. **Plataforma:** passa a entender o host. No subdomínio, os links internos saem sem o prefixo do slug, e o canonical, o og:url e o sitemap apontam para o subdomínio. `procidade.com/{slug}` passa a responder 301 para `{slug}.procidade.com`, preservando o restante do caminho. Os 301 antigos (sites avulsos de Conceição da Barra e Piúma) passam a levar ao subdomínio.
4. Conferir na documentação da Cloudflare (`search_cloudflare_documentation`) como publicar o Worker. O conector da Cloudflare daqui só lê Workers, então a publicação sai por wrangler com token restrito ou pelo painel, feita pelo Mário ou pelo Brendew.
5. Registrar na Ponte uma nota de conflito entre a decisão de 19/11 (caminho) e o pedido do subdomínio, com as duas versões.

Enquanto o subdomínio não estiver no ar, a cidade é montada e conferida em `procidade.com/{slug}`. Nada muda no trabalho da cidade.

## 2. Identificação

**Entrada:** o nome do município ou o código IBGE. Resolver pela lista oficial (`https://servicodados.ibge.gov.br/api/v1/localidades/estados/32/municipios`), tolerando acento e caixa. O slug sai do nome oficial: minúsculo, sem acento, espaços viram hífen (ex.: `sao-roque-do-canaa`). Nome que não bate com nenhum dos 78 → perguntar, nunca adivinhar.

**Modo:** se a cidade já estiver em `src/cidades/` e em `public.cidades`, a skill trabalha em modo de atualização (refaz a leitura de vocações e as projeções, completa dados, fotos e layout, sem apagar o que já foi aprovado). Senão, modo de criação.

Num arquivo de trabalho `perfil-{slug}.md`:

- código IBGE (7 dígitos), código TSE e zona eleitoral;
- distritos e sede, gentílico, área e densidade (IBGE, divulgação mais recente), distância de Vitória;
- prefeito e câmara atuais, conferidos no site da prefeitura e da câmara;
- região turística e id/slug no Destinos ES (`GET https://mapas.nx.tv.br/api/mapa/municipios`; leitura pública, CORS aberto, até 120 requisições por minuto);
- se o município já está no lake do ES em Números (`lake.municipios`) e em `public.cidades` da Prócidade.

## 3. Leitura das vocações

Esta é a etapa que decide o desenho do site. Montar uma matriz com números e fontes, sempre com o ranking entre os 78 municípios e a comparação com a média do ES.

**Primeiro passo, sempre:** gravar o script do apêndice A como `vocacoes.py` e rodar `python3 -I vocacoes.py "{Cidade}" --saida vocacoes-{slug}.json` (leva cerca de 2 minutos, por causa da varredura do Destinos ES). Ele traz, com fonte e período: PIB e valor adicionado por setor com posição no ES e peso comparado à média estadual (SIDRA 5938, pegando em cada variável o ano mais recente já publicado, porque o IBGE solta o PIB antes do valor por setor), população (6579), principais lavouras com posição no ES (5457), exportações (Comex Stat) e pontos turísticos e praias do Destinos ES. No fim, sugere perfis. Testado em 30/11/2026 com Serra (indústria e economia, comércio e serviços, porto e logística, litoral, rural) e Domingos Martins (agro e rural-montanha).

A sugestão do script é o ponto de partida, não a decisão. Completar com as frentes que ele não cobre (RAIS/Caged, Cadastur, ANP, Antaq, IJSN, Incaper) e decidir a vocação principal pela leitura editorial.

| Frente | O que medir | Onde |
| --- | --- | --- |
| Economia geral | PIB, posição no ES, participação no PIB estadual, PIB per capita | IBGE/SIDRA 5938; servicodados (pesquisa 38) |
| Indústria | VAB da indústria e participação; empregos formais na indústria; polos e distritos industriais; maiores empregadores com fonte pública | SIDRA 5938; RAIS/Novo Caged (PDET); Sedes, Findes, IJSN |
| Comércio exterior | exportação e importação do município e principais produtos | Comex Stat (por município) |
| Serviços e negócios | VAB de serviços; empresas ativas, abertas e fechadas | SIDRA 5938; Sebrae (já no lake) |
| Agro | VAB da agropecuária; principais lavouras e posição no ES; rebanho, leite, pesca | PAM, PPM e PEVS (SIDRA); Incaper |
| Turismo praiano | litoral, praias e ilhas no Destinos ES, hospedagem cadastrada, peso de alojamento e alimentação no pessoal ocupado (com posição no ES e média estadual) | Destinos ES; Cadastur (dados abertos em dados.turismo.gov.br: meios de hospedagem, restaurantes, agências, guias); RAIS (CNAE 55 e 56) ou, quando os microdados da RAIS não abrirem daqui, Cempre (SIDRA 6449) |
| Turismo rural e de montanha | roteiros de agroturismo, pontos rurais no Destinos ES, altitude, domicílios de uso ocasional, peso de alojamento e alimentação | Destinos ES; Cadastur; Cempre (SIDRA 6449) ou RAIS; Censo 2022; Secult/Setur-ES; relevo do mapa |
| Logística e energia | porto, aeroporto, rodovias, royalties, petróleo e gás | Antaq; ANP; Aequus; DER-ES |
| Pessoas | população e posição no ES, crescimento entre censos, IDHM, Ideb | SIDRA 6579 e Censo 2022; Inep |

Regras:

- **Lake primeiro.** Consultar `lake.fatos` do ES em Números (projeto `3a80f07a`) pelo código IBGE. O que faltar sai da fonte oficial e volta para o lake com fonte, período e `ativo_no_site = false` (o lake central é o do ES em Números, e a Prócidade consome dele).
- **Uma vocação vira destaque** só quando há número com fonte que a sustente, por exemplo: posição entre as 5 primeiras do ES naquela frente, participação setorial bem acima da média estadual, ou um fato único confirmado. Frases como "maior PIB do ES" ou "maior produtor de café" só entram com a posição 1 conferida na edição mais recente.
- Escolher **de 3 a 5 vocações** e uma **vocação principal**. Gravar no `perfil-{slug}.md` uma tabela: vocação, evidência, número, fonte, período e posição no ES.
- Notícia, release ou site de turismo servem como pista, nunca como fonte de número. ES Hoje nunca é fonte.
- A ordem das vocações é decisão editorial e Mário pode trocá-la. Exemplo: em Domingos Martins o turismo tinha números fortes, mas ele mandou o agro na frente e o turismo logo depois (30/11/2026). Quando ele pedir dados de uma frente (ex.: RAIS e Cadastur), gravar os indicadores no banco e abrir o módulo daquela vocação com o número mais forte deles.
- Se Mário estiver na conversa, mandar a tabela de vocações antes de montar o site: conferir isso é rápido e evita refazer a capa. Se não estiver, seguir com a leitura feita e mostrar a tabela no relatório.

## 4. Layout pelas vocações

As vocações mudam o desenho da página, não só os números. Isso se faz com **perfis de vocação** compartilhados na plataforma: cada perfil é construído uma vez e cada cidade escolhe os seus na configuração. Nunca fazer fork municipal de capa, mapa, tema ou rodapé.

### 4.1 Catálogo de perfis (plataforma)

Fica em `src/config/vocacoes.ts`. Cada perfil define: nome, ícones Lucide, cor de acento (tirada da paleta Prócidade), modelo de capa, módulo próprio, camada inicial do mapa, filtro da galeria e prioridade no ticker. Os ids batem com os que o script da seção 3 sugere.

| Perfil (id) | Capa | Módulo próprio | Mapa abre em | Ícones | Acento |
| --- | --- | --- | --- | --- | --- |
| Indústria e economia (`industria-economia`) | painel: faixa larga de números grandes sobre foto clara do parque industrial ou do porto | motor econômico: composição do PIB, empregos por setor, exportações e maiores polos | polos industriais, porto e rodovias | factory, briefcase, trending-up | laranja |
| Litoral e turismo de praia (`litoral`) | panorâmica larga (21:9 no desktop), carrossel do litoral | litoral em números: hospedagem (Cadastur), alojamento e alimentação (RAIS), fichas do Destinos ES em faixa horizontal, sem contagem do Destinos ES | praias e ilhas | waves, sun, sailboat | teal |
| Rural e montanha (`rural-montanha`) | paisagem com o relevo em destaque | roteiros: fichas das rotas e dos pontos rurais do Destinos ES (sem contagem), altitude, agroturismo, hospedagem pelo Cadastur | relevo ligado por padrão, com roteiros | mountain, trees, route | amarelo |
| Agro (`agro`) | foto de lavoura ou produção | produção: lavouras, rebanho, leite, pesca e posição no ES | áreas produtivas só com fonte oficial | sprout, wheat, milk | amarelo |
| Porto, logística e energia (`porto-logistica-energia`) | painel com foto do porto, terminal ou planta | infraestrutura: movimentação, exportações, royalties, rodovias, energia | porto, terminais e eixos viários | ship, truck, zap | carvão com laranja |
| Comércio, serviços e polo regional (`comercio-servicos`) | mosaico urbano | negócios: empresas ativas, abertas e fechadas, emprego, atração regional | centros comerciais só com limite comprovado | store, building-2, users | teal |

Catálogo aberto: perfil novo (ex.: cultura e patrimônio, ecoturismo, pesca) entra no catálogo com o mesmo contrato e passa a valer para todas as cidades.

### 4.2 Como a página se monta

- **Capa:** o modelo vem da vocação principal. A frase de abertura sai dela, factual e sem adjetivo vazio, e é o `h1` da página. Os 4 cartões principais trazem um número de cada vocação (ex.: posição do PIB, empregos na indústria, peso do setor no valor adicionado, produção agrícola; nunca contagem do Destinos ES). Todo cartão sai de número oficial; na falta de um quarto destaque, usar o peso do setor da vocação no valor adicionado, com a média do ES (SIDRA 5938), como em Piúma (indústria) e Conceição da Barra (agropecuária) (decisão de 01/12/2026). A cor da cidade, que vem do brasão, continua sendo a identidade; o acento do perfil entra nos ícones, chips e destaques do módulo.
- **Ordem da home (esqueleto fixo, decisão do Mário Fernando de 01/12/2026):** cabeçalho → capa (hero) → ticker → explore por tema + eixos comuns (território e cidade, gestão e obras, pessoas e serviços) → mapa → módulos de vocação → galeria de fotos → o que mudou (antes e depois) → "Para onde vai {Cidade}" (seção 6.4) → transparência → "{Cidade} em Números" → rodapé. A ordem é gravada nos ajustes de seções do banco, nunca fixada no código.
- **A vocação continua decidindo o conteúdo de cada bloco do esqueleto:** o modelo da capa, a frase e os 4 cartões; os temas de vocação vêm primeiro em "explore por tema"; a camada em que o mapa abre; quais módulos ocupam o espaço de vocação depois do mapa, com a principal primeiro e depois até 4 secundárias (numa cidade litorânea, esse espaço é o "Litoral em números"; numa cidade do Caparaó, os roteiros rurais e de montanha; na Serra, o motor econômico); os filtros da galeria; os cartões de "Para onde vai"; e a prioridade no ticker. A posição dos blocos é a mesma em todas as cidades. O que muda de uma cidade para outra é o conteúdo e a cara de cada bloco.
- **Ticker:** os itens das vocações vêm primeiro. Item sem dado ("aguardando coletor") não entra no letreiro (regra de plataforma de 01/12/2026).
- **Fotos:** as 5 da capa seguem o modelo de capa e cobrem as vocações (uma por vocação mais uma de identidade). Os filtros da galeria são as vocações.
- **Galeria em mosaico, padrão de todos os portais (decisões do Mário Fernando de 01/12/2026):** a galeria é sempre o mosaico de 9 do modelo de Domingos Martins (uma grande e oito menores), com o número exato de fotos, sem vaga e sem sobra, definida pela `ordemGaleria` da cidade (obrigatória para toda cidade ativa; o modo antigo sem curadoria não existe mais). Uma foto por lugar (nunca duas da mesma Pedra Azul, por exemplo) e nenhuma foto repetida entre capa, faixa e galeria. Claude escolhe as 9 e a ordem; as fotos que saem continuam registradas. Um teste da plataforma falha se alguma cidade ativa não tiver exatamente 9.
- **Uma faixa de foto só (decisão de 01/12/2026):** no máximo uma faixa de foto em largura cheia por portal. Se a config trouxer `faixaTerritorio` e a faixa da cidade, a plataforma mostra só a faixa da cidade (em Conceição da Barra ficou "A cidade vista do alto"; em Piúma, "A cidade e a orla ao entardecer"). Duas faixas de foto seguidas parecem repetição.
- **Foto aberta da galeria (decisão do Mário Fernando de 01/12/2026):** no computador, a foto que abre ao clicar na galeria tem no máximo 1/3 da largura da tela, inteira e sem esticar, centralizada no fundo escuro, com título e crédito logo abaixo dela; no tablet e no celular, largura cheia. Usa a versão de 1600 px.
- **Mapa no computador:** a caixa do mapa não estica para acompanhar a coluna da direita; a coluna inteira (foto do ponto, abas, lista, botão e "Bairros e regiões") tem a altura do mapa e rolagem própria. Medir com um ponto com foto selecionado, em 1280, 1440, 1600 e 1920 px: diferença de no máximo 24 px.
- **Catálogo de temas:** a base comum mais um tema por vocação, cada um com seção em `/tema/{slug}`. A página do tema de vocação usa o módulo e o acento do perfil.
- **Mapa:** abre na camada da vocação principal, com legenda e chave das camadas na ordem das vocações. Só posição verificada; posição esquemática é informada como tal.
- **Destinos ES:** as fichas (foto, nome e "Ver ficha") entram numa faixa de deslizar com paginador que funciona (encaixe, setas que avançam um cartão e ficam desligadas nos extremos, indicador "x de y", sem cartão cortado seco), agrupadas por perfil turístico (litoral, rural, cultura). Sem título ou subtítulo de alusão à presença no Destinos ES e sem selo "ao vivo" na faixa. Nunca mostrar contagem de praias ou de pontos turísticos do Destinos ES, nem na capa, nem nos módulos, nem no ticker (decisão de 01/12/2026). A plataforma filtra isso de forma genérica: indicador com fonte Destinos ES fica no banco, mas nunca vira número na página, nem nas páginas /tema; hospedagem entra só pelo Cadastur. Ficha sem foto não ganha caixa vazia nem ícone no lugar da foto: usa foto da casa definida na config da cidade (`fotoFallback`) ou vai para o fim da faixa em formato compacto (nome, categoria e "Ver ficha"). Na lista do mapa, os itens ligados a uma ficha levam a logo oficial do Destinos ES, com o mesmo componente em todas as cidades.
- **Cartão de indicador (card-padrão da plataforma, decisão do Mário Fernando de 03/12/2026):** todo cartão que mostra um indicador isolado (título, valor grande, período/unidade e fonte — com ou sem gráfico, posição ou comparação junto) usa a classe CSS compartilhada `.cartao-procidade` (`src/styles.css`, comentada como "Shared Prócidade card"): fundo branco, borda de 1px, `border-radius` de 8px (`var(--radius-lg)`), padding compacto (12–16px) e a faixa em degradê (teal → amarelo → laranja → vermelho) no topo via `::before`. É a classe que o componente `NumeroBanco` (`src/components/portal/SecaoBanco.tsx`) usa nas seções de banco (Finanças, Economia, Educação etc.) e que também está em `ModulosVocacao.tsx`, `ParaOndeVai.tsx` e `EscolasIdeb.tsx`. Use-a sempre que for criar ou corrigir um cartão de indicador — em `$cidade.numeros.tsx`, em `Financas.tsx` (`Grande`) e em `Blocos.tsx` (`NoticiasEmNumeros`) ela já está aplicada. Não confundir com `rounded-2xl border bg-surface p-4/p-5/p-6 sombra-card` (`.cartao-procidade` não leva isso junto): esse outro padrão, mais antigo, é para **contêineres/painéis com gráfico embutido** (o quadro do gráfico dentro de `SecaoTema`, os painéis de Finanças com seletor de série, o card de navegação `cartao-faixa` do carrossel de temas) — não para um cartão de indicador isolado. Em caso de dúvida se um cartão novo é "de indicador" ou "painel com gráfico", `cartao-procidade` é o padrão: só fica de fora um painel que é predominantemente um gráfico/tabela com controles, não um número.
- **Módulos de vocação:** grade equilibrada, sem buraco: no desktop, indicadores à esquerda e gráfico à direita alinhados pelo topo, ou cartões em linha com o gráfico em largura cheia logo abaixo. Selo e fonte aparecem uma vez só em cada cartão. No celular, depois de 6 cartões, "ver todos".
- **Cartão de indicador (card-padrão da plataforma, decisão do Mário Fernando de 03/12/2026):** todo cartão que mostra um indicador isolado (título, valor grande, período/unidade e fonte — com ou sem gráfico, posição ou comparação junto) usa a classe CSS compartilhada `.cartao-procidade` (`src/styles.css`, comentada como "Shared Prócidade card"): fundo branco, borda de 1px, `border-radius` de 8px (`var(--radius-lg)`), padding compacto (12–16px) e a faixa em degradê (teal → amarelo → laranja → vermelho) no topo via `::before`. É a classe que o componente `NumeroBanco` (`src/components/portal/SecaoBanco.tsx`) usa nas seções de banco (Finanças, Economia, Educação etc.) e que também está em `ModulosVocacao.tsx`, `ParaOndeVai.tsx` e `EscolasIdeb.tsx`. Use-a sempre que for criar ou corrigir um cartão de indicador — em `$cidade.numeros.tsx`, em `Financas.tsx` (`Grande`) e em `Blocos.tsx` (`NoticiasEmNumeros`) ela já está aplicada. Não confundir com `rounded-2xl border bg-surface p-4/p-5/p-6 sombra-card` (`.cartao-procidade` não leva isso junto): esse outro padrão, mais antigo, é para **contêineres/painéis com gráfico embutido** (o quadro do gráfico dentro de `SecaoTema`, os painéis de Finanças com seletor de série, o card de navegação `cartao-faixa` do carrossel de temas) — não para um cartão de indicador isolado. Em caso de dúvida se um cartão novo é "de indicador" ou "painel com gráfico", `cartao-procidade` é o padrão: só fica de fora um painel que é predominantemente um gráfico/tabela com controles, não um número.
- **"A cidade em N recortes":** carrossel encaixado, setas que avançam um cartão e ficam desligadas nos extremos, indicador "x de y" e singular ou plural correto ("1 indicador").
- **Destaques no ES (`destaquesEstado`):** os rankings da seção 3, com crescimento sempre calculado por `crescimentoDestaque`.
- **Assistente e SEO:** o prompt e a descrição da cidade citam as vocações, com fontes e ressalvas.
- Módulo sem dado suficiente não aparece. Vale também para as seções comuns (obras, emendas, bancada, câmara, eleições, fé, antes e depois, transparência sem coletor): seção sem dado some da página e do índice de temas, nunca fica só com o título ou como card "aguardando coletor" na home. Vocação sem dado não ganha perfil só para enfeitar.

### 4.3 Configuração da cidade

No `index.ts` da cidade: `vocacoes` (lista ordenada de perfis), `vocacaoPrincipal` e, por perfil, a frase da capa, os 4 cartões e as fotos marcadas por vocação. Nada de layout escrito à mão na pasta da cidade.

### 4.4 Mobile primeiro (padrão de 30/11/2026)

A auditoria de Piúma e Conceição da Barra em 30/11/2026 (iPhone, 390 × 844) mostrou: página com cerca de 20 telas de rolagem; duas faixas fixas no topo somando 130 px (15% da tela); página sem `h1`; 137 textos com 10 ou 11 px; alvos de toque com 15 a 36 px (links de fonte, chave do relevo, rótulos do mapa); gráficos com rótulo em todos os pontos, que se sobrepõem; indicadores, galeria e antes e depois empilhados um por tela (galeria com 2.446 px, antes e depois com 2.883 px); a seção técnica dos coletores aberta com 1.203 px. O padrão abaixo vale para a plataforma e para toda cidade, nova ou existente:

- **Topo:** um único cabeçalho fixo com até 56 px. As abas dos eixos entram nele ao rolar (ou viram barra inferior); nunca duas faixas fixas empilhadas.
- **Capa:** até 56,25svh no celular (decisão do Mário Fernando de 03/12/2026: hero 25% mais baixo em toda a plataforma; valor anterior era 75svh), com `h1` real. Número de destaque com até 44 px. Texto sobre foto só na faixa com degradê suave, sem escurecer a foto. Cartões em 2 × 2 com número de pelo menos 22 px e rótulo de pelo menos 13 px.
- **Tipografia mínima:** corpo 16 px, apoio 14 px, fonte e selo 12 px. Nada abaixo de 12 px.
- **Toque:** todo alvo com pelo menos 44 × 44 px, inclusive links de fonte (área de toque ampliada sem aumentar a letra), chave do relevo e rótulos do mapa.
- **Indicadores:** grade compacta de 2 colunas no celular, com selo e fonte numa linha só; depois de 6 cartões, "ver todos".
- **Gráficos:** no celular, rótulo só no último valor e nos extremos; no máximo 5 marcas no eixo; série com mais de 12 pontos mostra os últimos 10 anos, com botão "série completa". Mesmo padrão NXtab de movimento. Nunca preenchimento rosa ou roxo: a área do gráfico usa o acento do perfil com opacidade baixa, e nenhum rótulo se sobrepõe ao eixo ou sai cortado.
- **Faixas de deslizar:** recortes, galeria (6 fotos e "ver todas"), antes e depois, Destinos ES e os cartões de "Para onde vai" viram faixas horizontais com encaixe e indicador de posição.
- **Recolher:** coletores, metodologia, "como projetamos" e listas longas de fontes ficam em acordeão no celular. Mapa com até 70svh, legenda recolhível e sem link repetido. No computador, a lista de lugares ao lado do mapa tem rolagem própria e o bloco não deixa vazio embaixo do mapa.
- **Um só elemento fixo no topo também no computador:** a auditoria de 01/12/2026 achou duas faixas fixas em 1440 px em Domingos Martins; conferir sempre nas duas larguras.
- **Meta:** a página inteira em até 12 telas de 844 px, sem seção acima de 2 telas aberta, sem rolagem lateral.
- **Desktop:** nada muda no layout de 1440 px por causa do mobile, a não ser o que for comum (h1, tamanho mínimo de texto).

### 4.4.1 Altura da capa no desktop (decisão de 03/12/2026)

Reduzida 25% em toda a plataforma, em `src/styles.css` (mudança de uma vez só, aplicada a `Hero.tsx` via `data-capa`, válida para todas as cidades no ar): piso padrão (`painel`, `mosaico`) de 580px para 435px; `panoramica` (litoral) de `aspect-ratio: 21/9` para `28/9`; `paisagem` (rural-montanha) de 65svh para 48,75svh; `lavoura` (agro) de 62svh para 46,5svh. O piso é só um mínimo: quando a frase de abertura e os 4 cartões já passam dele (comum em telas largas), a altura real da capa continua maior — a redução aparece plenamente onde o piso estava de fato valendo.

### 4.5 Primeira vez e cidades no ar

- Se ainda não estiverem na plataforma o catálogo de perfis, o padrão mobile, o selo "Estimativa", a tabela `projecoes` e a seção "Para onde vai {Cidade}", montar primeiro com o agente do Lovable, em `plan_mode=true`, como mudança de plataforma (uma vez só). Antes de construir, mostrar ao Mário uma prévia visual da capa de cada perfil, do mobile e da seção "Para onde vai".
- Tudo isso já está na plataforma desde 01/12/2026 (commits 8cd6089, 68cc32b, 7d849a1, fd5c748 e cd51703), com Piúma e Conceição da Barra já classificadas pelas vocações e publicadas. Conferir no código antes de pedir de novo ao agente.
- Qualquer mudança compartilhada mexe nas cidades no ar: só publica com a prévia vista e o "pode publicar" do Mário, e com a auditoria mobile das cidades no ar refeita (seção 12).

## 5. Dados e fontes

Ordem de prioridade: lake do ES em Números, depois a fonte oficial, depois a prefeitura, depois a web como pista.

- **IBGE/SIDRA:** população (6579), PIB (5938), nascidos vivos (2609), óbitos (2683/2654), registro civil, Censo 2022 (9605 e as demais tabelas do modelo), religião (Censo 2010, tabela 137, só como recorte), PAM, PPM e PEVS.
- **servicodados do IBGE:** PIB per capita (pesquisa 38, indicador 47001) e mortalidade infantil (pesquisa 39, indicador 30279).
- **Siconfi:** RREO Anexo 01 com `id_ente` igual ao IBGE. Município pequeno pode só ter `RREO Simplificado`.
- **Aequus:** anuário Finanças dos Municípios Capixabas, edição mais recente (receita, despesas, royalties, IPM e ranking entre os 78).
- **IJSN:** informações criminais. Atenção: séries de edições diferentes podem ter taxas revistas; não misturar.
- **Saúde:** CNES (API de dados abertos), e-Gestor/APS, TabNet (leitos), vacinação, deliberações CIR/CIB da Sesa para as emendas (`saude.es.gov.br/media/CIB/deliberacoes/cir_cib-NNN.pdf`).
- **Educação:** Inep (Ideb, Saeb e Censo Escolar), com escolas em `lake.escolas_ideb`.
- **Governo do ES:** portal es.gov.br e secretarias (obras, investimentos, Sedes, Setur, Incaper, Geobases). Obra só com valor divulgado oficialmente; edital ou preço máximo não é investimento contratado e, se entrar, o texto diz "ordem de grandeza".
- **Prefeitura:** site oficial, portal da transparência, leis (brasão, símbolos, plano diretor), notícias. Quando o site bloquear a leitura comum, usar a skill `raspagem-web-next`. Dado enviado pela prefeitura entra como pendente até a Next aprovar.
- **Eleições:** app ES Eleicoes 26 da Next (`unit_totals` com o código TSE, resultados, vereadores), com tratamento neutro.
- **Bolsa Família:** Economia em Números (dados do Portal da Transparência).
- **Empresas:** skill `busca-empresas-cnpj-next` (CNPJ Aberto) para polos e maiores empresas, só com dado público.
- **Notícias:** coletor compartilhado (prefeitura e Google Notícias).

Sem dado oficial, o card fica pendente ("aguardando coletor"). Nunca inventar número, nunca copiar dado de outra cidade.

### 5.1 Plano B para qualquer cidade

| Se faltar | Fazer |
| --- | --- |
| PDF do Geobases | contorno pela malha do IBGE (`https://servicodados.ibge.gov.br/api/v3/malhas/municipios/{ibge}?formato=application/vnd.geo+json&qualidade=maxima`), avisando que os limites distritais ficaram pendentes |
| Cadastro no Destinos ES | sem painel turístico no mapa; o bloco do Destinos ES some; pontos pelo OpenStreetMap com nome de guia confiável; avisar Mário para cadastrar a cidade |
| Fotos no NX Fotos | acervo da ES Brasil (NX Feed) e fotos das fichas do Destinos ES com crédito; se ainda faltar, a capa usa as fotos que houver (mínimo 3) e a galeria passa para um mosaico menor que feche sem vaga; registrar a pauta de foto |
| Brasão | portal sem brasão no rodapé, com o nome da cidade; cor da cidade pela bandeira e, sem ela, o teal da paleta; registrar a pendência |
| Site da prefeitura bloqueado | skill `raspagem-web-next`; se ainda falhar, coletor de notícias só com Google Notícias, marcado como pendente |
| Siconfi sem RREO | tentar o `RREO Simplificado`; sem nenhum, finanças pelo anuário da Aequus e card do Siconfi pendente |
| Série curta ou erro alto na projeção | sem número projetado; a seção "Para onde vai" fica com os cartões que passaram (mínimo: população e PIB) |
| Cidade grande (muitos bairros, distritos e praias) | mapa com camadas e rótulos por zoom, nunca todos os rótulos ao mesmo tempo; galeria e listas com "ver todos" |
| Cidade pequena com pouco dado | menos módulos e página mais curta; nunca encher com dado de outra cidade |

## 6. Projeções e a seção "Para onde vai {Cidade}"

### 6.1 Técnicas (só métodos publicados e validados)

Gravar o script do apêndice C como `projecoes.py`. Ele usa:

- **População:** método AiBi (tendência de crescimento, Madeira e Simões, 1972), o mesmo que o IBGE usa nas estimativas municipais. O ajuste é feito entre o Censo 2022 e a estimativa oficial mais recente, e o total do ES segue o ritmo da projeção oficial do IBGE (revisão 2024, até 2070). Validação: ajusta nos censos 2000 e 2010 e prevê o Censo 2022. Rodar `python3 -I projecoes.py populacao {ibge}`.
- **Séries anuais** (PIB, valor adicionado por setor, receita, exportações, produção agrícola, empregos, matrículas): disputa entre ETS com tendência amortecida, Holt, tendência log-linear e passeio aleatório com deriva (referência). Vence o menor erro médio (MAPE) numa validação de origem móvel, que esconde os últimos anos e tenta prevê-los. Intervalos de previsão de 80% e 95%. Rodar `python3 -I projecoes.py serie {ibge} --sidra {tabela}/{variável} --ate 2030`, ou com um arquivo JSON `{ano: valor}` para séries de outras fontes (Siconfi, RAIS, Comex Stat, Inep).
- **Dinheiro:** sempre `--real`. O script corrige pelo IPCA médio anual antes de modelar, e o resultado sai em reais do último ano completo.
- **Taxas em %:** sempre `--taxa` (transformação logit), para nunca passar de 0 nem de 100.
- Testado em 30/11/2026: população de Serra, Piúma, Conceição da Barra e Domingos Martins (erro de validação entre 7% e 9%) e PIB real de Serra (log-linear, MAPE de 5,9%) e de Piúma (ETS amortecido, MAPE de 6,2%). Em Domingos Martins passaram PIB real (Holt, 6,0%), valor adicionado do agro (Holt, 6,4%), receita municipal real (4,2%) e matrículas no fundamental (0,8%); a produção agrícola ficou fora (MAPE de 19,8%, só tendência). Em Piúma e Conceição da Barra ficaram fora o valor da indústria de Piúma e o do agro e a produção agrícola de Conceição da Barra, por erro alto.

### 6.2 Quando publicar

- Menos de 8 pontos na série: não projeta.
- MAPE de validação acima de 15%, ou erro da validação da população acima de 10%: não publica número; no máximo diz a direção ("tendência de alta"), com a explicação.
- Projeção oficial existente (IBGE, IJSN, ANP, Inep com metas) vem antes da projeção própria; a própria entra só onde não houver oficial.
- Nunca somar investimento anunciado à projeção. Investimento anunciado com fonte oficial aparece ao lado, como "o que pode mudar a trajetória".
- Recalcular sempre que o dado-base for atualizado (as rotinas de checagem de números da Next disparam o recálculo).

### 6.3 Como aparece no site

- **Selo "Estimativa"** para todo número projetado (decisão de 01/12/2026), com ícone próprio, distinto de real, ao vivo, referência e pendente. A legenda de selos da metodologia diz: "Estimativa: projeção calculada pela Next a partir da série oficial; não é dado publicado". Todo número projetado leva o selo, a faixa de 80%, o método e o erro de validação. É mudança de plataforma, feita uma vez.
- **Gráfico no padrão NXtab:** série real em linha cheia, projeção tracejada, faixa sombreada de 80% e o ano-base marcado.
- **Banco:** tabela `projecoes` (cidade, indicador, ano, valor, faixa_80, faixa_95, método, MAPE, série usada, calculado em), criada pelo agente do Lovable. A página nunca calcula projeção no navegador.
- **Nos módulos de vocação:** o indicador principal de cada vocação mostra sua projeção (ex.: indústria → valor adicionado da indústria; agro → valor da produção agrícola; porto → exportações).

### 6.4 Seção "Para onde vai {Cidade}"

Seção fixa de toda cidade, na posição do esqueleto da seção 4.2: depois de "o que mudou" e antes da transparência. Ela só aparece com a cidade ativa no banco (regra da plataforma); para a prévia, ver a seção 12.

- Título: "Para onde vai {Cidade}". Subtítulo factual: "se as tendências dos últimos anos continuarem".
- De 4 a 6 cartões, escolhidos pelas vocações: população em 2030 e 2035 (sempre), PIB real em 2030 (sempre) e os indicadores principais das vocações (ex.: exportações, valor da indústria, produção agrícola, receita municipal real, matrículas ou Ideb). **A escolha não segue um modelo fixo de uma cidade (decisão do Mário Fernando de 03/12/2026):** cada cidade tem sua própria leitura, cidade por cidade — analisar as verticais/vocações da cidade, ver quais números têm série e tendência de verdade (subindo ou caindo) e montar os até 6 cartões que melhor mostram para onde aquela cidade vai, sem forçar o conjunto de indicadores de outra cidade (ex.: Domingos Martins) numa cidade com vocações diferentes. Cada cartão: valor projetado, faixa de 80%, variação sobre o último dado real (calculada no código) e o gráfico. Cartões com a mesma altura e o mesmo tamanho de gráfico, um selo só por cartão e grade sem buraco (2 cartões em 2 colunas, 3 em 3, 4 em 2 × 2). Indicador sem projeção numérica (só tendência, como a produção agrícola de Domingos Martins) não entra na grade: vai para uma nota curta abaixo dos cartões (decisão aprovada de 01/12/2026). No computador, grade compacta de até 3 × 2, com gráficos de 120 px, e a seção inteira cabendo numa tela (em Domingos Martins, 837 px). Contagens (matrículas, habitantes) sempre sem casas decimais.
- Bloco "o que pode mudar a trajetória": investimentos, obras e projetos anunciados com fonte oficial, sem somar nada às projeções.
- Bloco "como projetamos": método, fonte, série usada e erro de validação de cada cartão, em linguagem simples. Recolhido no celular.
- Tom neutro: sem promessa, sem atribuir mérito a governo ou político, sem adjetivo. Projeção não é meta nem previsão garantida, e o texto diz isso.
- No celular: cartões em faixa de deslizar, um gráfico por cartão, seguindo o padrão mobile da seção 4.4.

## 7. Gráficos e tabelas (padrão NXtab)

- No site, os gráficos são os componentes da plataforma (`GraficoAnimado`, com a política de movimento do NXtab). Os dados vêm do banco, ao vivo, e nunca são digitados no código.
- Para vocação sem componente pronto (composição do PIB, exportações por produto, lavouras, hospedagem), decidir o tipo pela natureza do dado: barras para ranking, linha para série, composição para participação, tabela para lista. O bloco nasce como componente compartilhado no padrão NXtab.
- Toda peça também sai do NXtab avulsa, na paleta Prócidade com a cor da cidade: Inter, título em peso 900, subtítulo em peso 300, crédito da fonte colado ao gráfico, sem cerco branco e sem sombra. Publicar a versão animada para web em `nxtab.nxte.com.br/procidade/{sigla}-{peça}.html` (ex.: `dm-agro-ranking.html`, `dm-para-onde-vai.html`), com as credenciais do R2 que estão na memória (nunca na skill). Essa versão serve ao relatório, às redes e à revista Prócidade.
- Conferência reforçada: cada número do gráfico é conferido de novo na fonte antes de entrar.

## 8. Mídia

- **NX Fotos** (conector `NXFOTOS`: `cidades`, `buscar`, `link_do_original`). Claude escolhe sozinho, por beleza, informação da foto e atualidade, e cobrindo as vocações: 5 fotos para a capa e o número exato do mosaico da galeria (seção 4.2), com crédito "Foto: Autor / NX Fotos". O nome do fotógrafo é obrigatório: crédito genérico como "acervo NX Fotos" só entra depois de procurar o autor no NX Fotos (`ver_item` com `completo=True`) sem achar, e nesse caso vai como pendência. Conferir o local da foto pela etiqueta ou pelo título (já houve foto de Santa Teresa marcada como São Roque).
- Antes de subir, cada foto passa pela skill `tratamento-fotos-next` (original por `link_do_original`; `python3 tratar_foto_next.py entrada.jpg saida.jpg --marca destinos --origem nxfotos --largura 1600 --sufixo`): levemente aquecida, clara e viva, nunca escura, e nunca com degradê ou tom rosa ou roxo. Foto que já tem a marca da casa (inclusive a invisível) ou foi tratada pelo fotógrafo entra como está (decisão de 25/11/2026). `link_do_original` aceita cerca de 4 chamadas por minuto e o link vale 15 minutos. Baixar uma foto por vez e conferir com o PIL. Exportar em webp: 2400 (só capa), 1600 e 640.
- **Sem vídeo nas aberturas** (decisão de 24/11/2026): a capa é um carrossel de fotos e a faixa da cidade é uma foto.
- Ficam de fora: foto com marca de comércio (placa, fachada de loja), foto com céu ou luz roxa ou rosa (pôr do sol rosado inclusive; em 01/12/2026 o "Pôr do sol sobre o rio" saiu de Conceição da Barra) e foto que o tratamento lavou (paisagem nublada que perde contraste). Foto de órgão oficial (MTur, Setur) que já vem tratada entra como veio. Ao tirar uma foto, procurar todos os lugares onde ela aparece (capa, faixas, galeria, cadastro de fotos no banco).
- Sem foto boa no NX Fotos: acervo da ES Brasil (NX Feed) com crédito do autor. Registrar a pauta de foto como pendência, com o que falta (ex.: lavouras de banana, morango e tomate e o turismo de Pedra Azul em 2026, em Domingos Martins).
- **Brasão:** versão colorida com fundo transparente (removendo o branco fora do escudo), versão de uma cor na cor da cidade e versão em silhueta branca. A colorida vai no rodapé; a de uma cor onde a plataforma pede versão monocromática. Citar a lei só se ela for localizada; senão, escrever "símbolos oficiais". A cor da cidade sai do brasão ou da bandeira (Domingos Martins: azul #164672).
- Enviar os arquivos num zip por `get_file_upload_url` com PUT; o agente do Lovable registra cada um com `lovable-assets create` em `src/cidades/{slug}/midia/`.

## 9. Mapa do portal

- **Limites:** PDF de divisão administrativa do Geobases (`one.s3.es.gov.br/pr-geobases-public/DIVISAO_ADMINISTRATIVA_ES/{Municipio}.pdf`), vetorizado em contorno, distritos e águas. Área urbanizada do IJSN. Sem o PDF, plano B da seção 5.1.
- **Coordenadas:** UTM 24S (EPSG:31984), com uma transformação afim para o viewBox. Águas e área urbana sempre com `fill-rule="evenodd"`. Limite de bairro sem comprovação é proibido.
- **Relevo:** blocos terrarium (AWS Terrain Tiles, SRTM), com sombreamento, exagero vertical, legenda de altitude mínima e máxima e recorte no contorno, em 2000 e 1000 px, com a chave "relevo" no mapa.
- **Pontos:** posição pelo Destinos ES ou pelo OpenStreetMap/Nominatim (user agent genérico, nunca e-mail, no máximo 1 chamada por segundo), nomes por guia confiável, com rótulos sem sobreposição em 390 e em 1440 px. Cada ponto tem exatamente um link focável.

## 10. Destinos ES

1. Pontos: `GET https://mapas.nx.tv.br/api/mapa/filtrar?pontoturistico=true&municipio_id={id}&per_page=100`. Para o resto do "O que fazer", a mesma chamada sem `pontoturistico`.
2. Casar cada ponto do mapa com uma ficha por nome e por posição (convertida com a transformação do território). Na dúvida, não ligar; o ponto leva à página da cidade no Destinos ES. Ponto do Destinos ES que falta no mapa entra com a posição do Destinos ES.
3. Slug: `https://mapas.nx.tv.br/publico/destino/{id}` redireciona para `https://destinoses.com/destino/{id}/{slug}`.
4. Configuração em `src/cidades/{slug}/destinos.ts`, com UTM `utm_source=procidade&utm_medium=cidade-em-numeros&utm_campaign={slug}`.
5. O painel do ponto e o cartão do hover são da plataforma, lidos ao vivo de `GET /api/mapa/{id}`: foto do NX Fotos ou da ficha com crédito "Foto: Autor / Destinos ES" (nunca do Google Places), o que fazer, onde comer e onde ficar (headline, texto curto e até 3 lugares vinculados mais próximos, com a distância), botão "Ver {lugar} no Destinos ES" e logo oficial. Não mostrar serviços, telefones nem avaliações. Se a API falhar, fica só o link.
6. Fichas magras (sem texto ou com poucos lugares) vão para Mário como lista; quem enriquece é a skill `atualizacao-mapas-destinos-es`.
7. **Foto do Google nunca aparece:** o filtro da plataforma barra todo crédito que contenha "Google" em qualquer posição (ex.: "Fulano / Google Maps"), não só no começo. Ficha cuja única foto é do Google: trocar pela foto da casa, tratada e creditada, no próprio Destinos ES pela `atualizacao-mapas-destinos-es` ("use fotos da casa", 30/11/2026).
8. Conferir a logo do Destinos ES ponto a ponto na lista do mapa: em Piúma, Ilha do Meio (3825) e Ilha dos Cabritos (3826) estavam sem ficha ligada e por isso sem logo (corrigido em 01/12/2026).

## 11. Cadastro na plataforma

- Criar `src/cidades/{slug}/` com o contrato `CidadeConfig`, tomando Conceição da Barra como referência de estrutura (`index.ts`, `editorial.tsx`, `temas.ts`, `midia.ts`, `destinos.ts`, `mapa.ts`, `territorio.ts`, brasões e `midia/`). O conteúdo é só da cidade nova.
- Registrar a cidade em `src/cidades/index.tsx`, o único registro de cidades.
- Criar a linha em `public.cidades` **inativa**, ligar o espelho do lake pelo IBGE e carregar por SQL só dado real, com `cidade`, fonte, período, selo e escala. O app lê `series` sem ordenação: inserir a série da cidade e a do ES na mesma ordem. As 20 linhas de `fotos` apontam para as URLs dos assets 1600 e 640, lidas dos `.asset.json`. As projeções vão para a tabela `projecoes`.
- As seções comuns leem do banco quando a cidade não traz valor fixo. Carregar do lake, para a cidade e para o ES, as séries de base: Ideb, matrículas, mortalidade infantil, internações, homicídios, receita e despesa, transferências, frota, empregos, valor adicionado por setor, produção agrícola e rebanho principal, mais cor ou raça do Censo 2022. Seção que continuar sem dado some (seção 4.2).
- Capag só entra com a letra confirmada na fonte do Tesouro; código do lake sem a letra não vai para o site.
- Coletores são compartilhados (`/api/public/sync-ibge`, `sync-siconfi`, `sync-noticias`) e aceitam cidade inativa chamada pelo nome. Basta a configuração da cidade (tipo de RREO, fontes de notícia). Nunca fixar o slug num agendamento. Rodar os três com `?cidade={slug}` e comparar as séries antes e depois.
- Configurar os papéis da equipe da prefeitura (só a própria cidade), sem senha no chat.
- Mudança de esquema só pelo agente do Lovable, nunca editando `drizzle/` à mão.

## 12. Conferência e entrega

- **Replicação:** todo ajuste de plataforma ou de regra desta skill é conferido em todas as cidades da plataforma (em 01/12/2026: Piúma, Conceição da Barra e Domingos Martins), com uma tabela item × cidade marcando "já estava", "corrigi" ou "pendente". Ajuste pedido para uma cidade só vale para as outras quando for regra de plataforma; na dúvida, perguntar.
- Isolamento: nenhum nome, número, praia, distrito ou asset de outra cidade na pasta nova. Exceção: ranking estadual.
- Cada frase de destaque e cada vocação conferida de novo na fonte, na edição mais recente.
- Projeções: cada número projetado tem selo, faixa, método e erro de validação; nenhum passou nas regras de exclusão da seção 6.2; a seção "Para onde vai {Cidade}" está no lugar certo e sem tom de promessa.
- Build e testes passando, com testes novos para os componentes compartilhados que nasceram.
- Auditoria mobile automática: gravar o script do apêndice B e rodar `python3 -I auditar_mobile.py https://procidade.com/{slug} {slug}`. Ele grava o relatório e as capturas de cada tela. Aceitar só com: largura igual a 390 (sem rolagem lateral), zero texto abaixo de 12 px, zero alvo de toque abaixo de 44 px fora do ticker, `h1` presente, no máximo 12 telas e um só elemento fixo no topo. Olhar as capturas, não só os números.
- Medida que vale é a do script, não a que o agente do Lovable relata (em 01/12/2026 o agente falou em cerca de 16 telas para Piúma e Conceição da Barra; o script mediu 12,9 e 12,4). Depois de toda mudança compartilhada, rodar o script também nas cidades no ar e comparar antes e depois.
- Prévia da cidade nova: com o ok do Mário, ativar a linha em `public.cidades` para ver a página completa no editor do Lovable (o endereço público segue sem a versão nova até publicar). Sem o "pode publicar" no fim da rodada, voltar a cidade para inativa.
- Prévia em 390 e em 1440 px, em `procidade.com/{slug}` e, se já existir, em `{slug}.procidade.com`: capa, cartões, temas de vocação, "Para onde vai", galeria e filtros, mapa com relevo e painel do Destinos ES, gráficos animados, rodapé com o brasão. Conferir também que Piúma e Conceição da Barra não mudaram por engano.
- Layout: a capa, a ordem dos módulos, a camada inicial do mapa, os ícones e o acento batem com a vocação principal e as secundárias. Comparar lado a lado com uma cidade de vocação diferente: se as duas parecerem iguais, o perfil não foi aplicado.
- Ativar a cidade no banco só depois do aceite. **Nunca publicar sem um "pode publicar" do Mário para aquela versão.** Commit não é publicação.
- Acrescentar ao registro da Ponte: data e hora (America/Sao_Paulo), origem, status (proposta até o ok), assunto, conteúdo, fontes e links, pendências e próxima ação. Conferir a gravação depois.
- Relatório curto: a tabela de vocações e as projeções (peças do NXtab), o que entrou no site, os pendentes (dado oficial que faltou, lei do brasão, fotos, fichas magras no Destinos ES, projeções não publicadas) e o pedido de ok para publicar.

## 13. Cidades de referência (01/12/2026)

| Cidade | Slug e IBGE | Vocações (principal primeiro) | 4º cartão da capa | Situação |
| --- | --- | --- | --- | --- |
| Conceição da Barra | `conceicao-da-barra`, 3201605 | litoral, agro (módulo Produção) | peso da agropecuária no valor adicionado, com média do ES | publicada; galeria em mosaico de 9 fotos e uma faixa só (01/12/2026) |
| Piúma | `piuma`, 3204203 | litoral, porto-logística-energia (módulo Energia e infraestrutura, com royalties) | peso da indústria no valor adicionado, com média do ES | publicada; galeria em mosaico de 9 fotos e uma faixa só (01/12/2026) |
| Domingos Martins | `domingos-martins`, 3201902 | agro (capa da banana, 1º do ES em valor), rural-montanha (abre com o peso de alojamento e alimentação, 12,7% contra 3,5% do ES, depois Cadastur; sem contagem do Destinos ES) | alojamento e alimentação (IBGE, Cempre 2021, até haver RAIS) | publicada em 01/12/2026; galeria em mosaico de 9 fotos; brasão e cor #164672 |

O que cada uma ensinou:

- **Conceição da Barra** é a referência de estrutura de pasta (seção 11) e o caso de cidade litorânea com agro forte: o litoral abre o espaço de vocação e a Produção vem depois. Mostrou também que foto de tom rosado tem de sair de todos os lugares de uma vez.
- **Piúma** é o caso de litoral com infraestrutura e energia: o módulo de energia precisa de grade fechada e royalties em gráfico próprio; pontos do mapa sem ficha ligada perdem a logo do Destinos ES.
- **Domingos Martins** foi a primeira cidade feita do zero pela skill: mapa pelo contorno do IBGE, relevo, pontos do Destinos ES e rótulos afastados onde se amontoam (Pedra Azul, China Park e Sesc); galeria em mosaico exato; cartões do Destinos ES sem ícone no lugar de foto; "Para onde vai" numa tela do computador. Auditoria da rodada 4: 9,99 telas em 390 × 844, nada abaixo de 12 px ou de 44 px.
- **Lição da replicação (01/12/2026):** ajustes feitos para uma cidade nova (lista do mapa com rolagem própria e sem vazio embaixo do mapa, fichas sem foto em formato compacto no fim, carregamento das fotos com eager/lazy, srcset e onError, faixa única) não chegaram sozinhos a Piúma e Conceição da Barra, e Mário teve de cobrar. Todo ajuste que nasce numa cidade e é de plataforma entra na lista de replicação item × cidade na mesma rodada, com conferência visual nas cidades no ar antes de dizer que está feito.
- Pendências que se repetem e devem ser previstas em toda cidade: brasão e cor oficial, finanças detalhadas (Aequus e RREO), obras e emendas sem coletor, coletores da transparência, RAIS mais recente no lugar do Cempre, fotos com nome do fotógrafo.

## Regras da casa

- Nunca caixa alta. Fonte Inter, com títulos em peso 800. Ícones Lucide. Sem emoji.
- Paleta Prócidade (carvão #2E2E2E, laranja #F58223, amarelo #FFC220, teal #16A6A0, vermelho #B20B27 só para alerta), com a cor do brasão como cor da cidade.
- Todo número tem fonte, período e selo: real, ao vivo, referência, pendente ou estimativa. Variações e somas são calculadas no código. Números e datas no padrão brasileiro.
- Botões, abas, setas, CTAs e selos com raio pequeno (6 a 8 px), definido por token e nunca em formato de pílula (decisão de 01/12/2026).
- Cabeçalho com a logo Prócidade colorida oficial; a versão branca fica só no rodapé. Rodapé com as logos Prócidade, ES em Números e nxte Lab, sem texto embaixo delas.
- Legenda sobre foto: degradê leve só na base (até cerca de 25%), com sombra no texto, sem faixa escura chapada.
- Marcas Prócidade, ES em Números, NextLab e Destinos ES: só as versões oficiais do rodapé.
- Negrito em **ES Brasil**, **revista ES Brasil**, **Café com Moqueca** e **Espírito Santo em Ação** quando aparecerem.
- Depois de mudar esta skill, rodar a `avaliacao-modelo-skills`.

## Apêndice A: vocacoes.py

```python
#!/usr/bin/env python3
"""Leitura de vocacoes de um municipio do ES para a skill cidade-em-numeros-procidade.

Uso: python3 vocacoes.py "Serra"  (ou codigo IBGE)  [--saida perfil.json]
Fontes: IBGE (localidades, SIDRA 5938, 6579, 5457), Comex Stat (exportacoes por municipio),
Destinos ES (pontos turisticos). Todo numero sai com fonte e periodo; o script nao inventa.
"""
import json, sys, time, unicodedata, urllib.request, urllib.parse, argparse, collections

UA = {"User-Agent": "procidade-vocacoes/1.0"}

def get(url, data=None, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={**UA, **({"Content-Type": "application/json"} if data else {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(2 + 3 * i)

def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()

def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None

def rank(valores, cod):
    ordem = sorted([(v, c) for c, v in valores.items() if v is not None], reverse=True)
    for i, (_, c) in enumerate(ordem, 1):
        if c == cod:
            return i, len(ordem)
    return None, len(ordem)

def sidra_es(tabela, var, extra="", ultimos=3):
    """Valores dos 78 municipios no ano mais recente que tem dado (o IBGE publica '...' antes de liberar)."""
    url = f"https://apisidra.ibge.gov.br/values/t/{tabela}/n6/in%20n3%2032/v/{var}/p/last%20{ultimos}{extra}?formato=json"
    rows = get(url)[1:]
    porano = collections.defaultdict(dict)
    for r in rows:
        cod = next((r[k] for k in ("D1C", "D2C", "D3C", "D4C") if r.get(k, "").startswith("32") and len(r[k]) == 7), None)
        ano = next((r[k] for k in ("D3N", "D2N", "D4N") if r.get(k, "").isdigit() and len(r[k]) == 4), None)
        if cod and ano and num(r["V"]) is not None:
            porano[ano][cod] = num(r["V"])
    if not porano:
        return {}, None
    ano = max(porano)
    return porano[ano], ano

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cidade")
    ap.add_argument("--saida")
    a = ap.parse_args()

    munis = get("https://servicodados.ibge.gov.br/api/v1/localidades/estados/32/municipios")
    alvo = next((m for m in munis if str(m["id"]) == a.cidade or norm(m["nome"]) == norm(a.cidade)), None)
    if not alvo:
        sys.exit(f"municipio nao encontrado no ES: {a.cidade}")
    cod, nome = str(alvo["id"]), alvo["nome"]
    nomes = {str(m["id"]): m["nome"] for m in munis}
    res = {"municipio": nome, "ibge": cod, "slug": norm(nome).replace(" ", "-"), "frentes": {}, "alertas": []}

    # PIB e VAB por setor (SIDRA 5938)
    vars5938 = {"pib": 37, "vab_agro": 513, "vab_industria": 517, "vab_servicos": 6575, "vab_adm_publica": 525, "vab_total": 498}
    dados, anos = {}, {}
    for k, v in vars5938.items():
        dados[k], anos[k] = sidra_es(5938, v)
        time.sleep(0.5)
    tot_es = {k: sum(x for x in d.values() if x) for k, d in dados.items()}
    eco = {"fonte": "IBGE, PIB dos Municípios (SIDRA 5938)", "unidade": "R$ mil"}
    for k in vars5938:
        r, n = rank(dados[k], cod)
        eco[k] = {"valor": dados[k].get(cod), "periodo": anos[k], "posicao_es": r, "de": n,
                  "participacao_no_es_%": round(100 * dados[k][cod] / tot_es[k], 2) if dados[k].get(cod) and tot_es[k] else None}
    for setor in ("vab_agro", "vab_industria", "vab_servicos", "vab_adm_publica"):
        p_mun = dados[setor][cod] / dados["vab_total"][cod] * 100
        p_es = tot_es[setor] / tot_es["vab_total"] * 100
        eco[setor]["peso_no_vab_municipal_%"] = round(p_mun, 1)
        eco[setor]["peso_no_vab_es_%"] = round(p_es, 1)
    res["frentes"]["economia"] = eco

    # Populacao (SIDRA 6579)
    pop, ano_pop = sidra_es(6579, 9324)
    r, n = rank(pop, cod)
    res["frentes"]["pessoas"] = {"fonte": "IBGE, estimativa de população (SIDRA 6579)", "periodo": ano_pop,
                                 "populacao": pop.get(cod), "posicao_es": r, "de": n}

    # Lavouras (SIDRA 5457, valor da producao, por produto)
    try:
        url = f"https://apisidra.ibge.gov.br/values/t/5457/n6/{cod}/v/215/p/last%201/c782/allxt?formato=json"
        rows = get(url)[1:]
        lav = [(num(r["V"]), r["D4N"]) for r in rows if num(r["V"])]
        totais = [p[:-6] for _, p in lav if p.endswith(" Total")]
        lav = sorted([(v, p) for v, p in lav if not any(p.startswith(t) and not p.endswith(" Total") for t in totais)], reverse=True)[:5]
        top = []
        for valor, prod in lav[:3]:
            ccod = next(r["D4C"] for r in rows if r["D4N"] == prod)
            todos, _ = sidra_es(5457, 215, f"/c782/{ccod}", ultimos=1)
            rr, nn = rank(todos, cod)
            top.append({"produto": prod, "valor_r$_mil": valor, "posicao_es": rr, "de": nn})
            time.sleep(0.5)
        res["frentes"]["agro"] = {"fonte": "IBGE, Produção Agrícola Municipal (SIDRA 5457)", "periodo": rows[0].get("D3N") if rows else None, "principais_lavouras": top}
    except Exception as e:
        res["alertas"].append(f"PAM indisponível: {e}")

    # Exportacoes (Comex Stat), ultimo ano fechado
    try:
        ano_cx = time.localtime().tm_year - 1
        body = json.dumps({"flow": "export", "monthDetail": False, "period": {"from": f"{ano_cx}-01", "to": f"{ano_cx}-12"},
                           "filters": [{"filter": "city", "values": [int(c) for c in nomes]}], "details": ["city"], "metrics": ["metricFOB"]}).encode()
        lst = get("https://api-comexstat.mdic.gov.br/cities", data=body)["data"]["list"]
        fob = {x["noMunMinsgUf"].rsplit(" - ", 1)[0]: num(x["metricFOB"]) for x in lst}
        fob_cod = {c: fob.get(n) for c, n in nomes.items()}
        r, n = rank(fob_cod, cod)
        tot = sum(v for v in fob_cod.values() if v)
        res["frentes"]["comercio_exterior"] = {"fonte": "MDIC, Comex Stat (exportações por município do exportador)", "periodo": str(ano_cx),
                                               "exportacao_us$_fob": fob_cod.get(cod), "posicao_es": r, "de": n,
                                               "participacao_no_es_%": round(100 * fob_cod[cod] / tot, 2) if fob_cod.get(cod) else None}
    except Exception as e:
        res["alertas"].append(f"Comex Stat indisponível: {e}")

    # Turismo (Destinos ES): pontos turisticos por categoria, ranking entre os municipios
    try:
        dm = get("https://mapas.nx.tv.br/api/mapa/municipios")["data"]
        porid = {}
        alvo_dm = None
        for m in dm:
            js = get(f"https://mapas.nx.tv.br/api/mapa/filtrar?pontoturistico=true&municipio_id={m['id']}&per_page=100")["data"]
            cats = collections.Counter(c["name"] for i in js["data"] for c in i["categories"])
            porid[m["id"]] = (js.get("total", len(js["data"])), cats)
            if norm(m["nome"]) == norm(nome):
                alvo_dm = m
            time.sleep(0.55)
        if alvo_dm:
            tot_pts = {k: v[0] for k, v in porid.items()}
            praias = {k: v[1].get("Praia", 0) for k, v in porid.items()}
            r1, n1 = rank(tot_pts, alvo_dm["id"]); r2, n2 = rank(praias, alvo_dm["id"])
            t, cats = porid[alvo_dm["id"]]
            res["frentes"]["turismo"] = {"fonte": "Destinos ES (mapas.nx.tv.br), pontos turísticos cadastrados", "periodo": time.strftime("%d/%m/%Y"),
                                         "destinos_id": alvo_dm["id"], "destinos_slug": alvo_dm["slug"], "regiao_turistica": alvo_dm["regiao"],
                                         "pontos_turisticos": t, "posicao_es": r1, "de": n1,
                                         "praias": cats.get("Praia", 0), "posicao_praias_es": r2 if cats.get("Praia") else None,
                                         "categorias": dict(cats.most_common())}
        else:
            res["alertas"].append("município sem cadastro no Destinos ES")
    except Exception as e:
        res["alertas"].append(f"Destinos ES indisponível: {e}")

    # Sugestao de perfis (a decisao final e da leitura editorial, com conferencia)
    s = []
    e = res["frentes"]["economia"]
    def forte(k):
        x = e[k]
        return (x["posicao_es"] and x["posicao_es"] <= 5) or x["peso_no_vab_municipal_%"] >= 1.5 * x["peso_no_vab_es_%"]
    if forte("vab_industria"): s.append(("industria-economia", e["vab_industria"]))
    if (e["pib"]["posicao_es"] or 99) <= 5 and "industria-economia" not in [p for p, _ in s]: s.append(("industria-economia", e["pib"]))
    if forte("vab_agro"): s.append(("agro", e["vab_agro"]))
    if forte("vab_servicos"): s.append(("comercio-servicos", e["vab_servicos"]))
    cx = res["frentes"].get("comercio_exterior")
    if cx and (cx["posicao_es"] or 99) <= 5: s.append(("porto-logistica-energia", cx))
    tu = res["frentes"].get("turismo")
    if tu:
        if tu["praias"] >= 3: s.append(("litoral", {"praias": tu["praias"], "posicao_praias_es": tu["posicao_praias_es"]}))
        rurais = sum(v for k, v in tu["categorias"].items() if k not in ("Praia", "Praça", "Monumento", "Museu", "Igreja"))
        if "Montanhas" in tu["regiao_turistica"] or "Caparaó" in tu["regiao_turistica"] or (tu["posicao_es"] or 99) <= 10 and rurais >= 5:
            s.append(("rural-montanha", {"regiao": tu["regiao_turistica"], "pontos": tu["pontos_turisticos"]}))
    vistos, perfis = set(), []
    for p, ev in s:
        if p not in vistos:
            vistos.add(p); perfis.append({"perfil": p, "evidencia": ev})
    res["perfis_sugeridos"] = perfis[:5]
    res["observacao"] = ("Sugestão automática. Conferir cada perfil na fonte, completar com RAIS/Caged, Cadastur, ANP, Antaq e IJSN "
                         "e decidir a vocação principal pela leitura editorial. Ex.: a cidade pode ter turismo rural sem pontos no Destinos ES.")
    out = json.dumps(res, ensure_ascii=False, indent=2)
    if a.saida:
        open(a.saida, "w").write(out)
    print(out)

if __name__ == "__main__":
    main()
```

## Apêndice B: auditar_mobile.py

Precisa do Playwright com Chromium (`pip install playwright --break-system-packages && playwright install chromium`, se não houver). Uso: `python3 -I auditar_mobile.py {url} {nome}`; grava `{nome}.json` e as capturas `{nome}-NN.png`.

```python
import json, sys, asyncio
from playwright.async_api import async_playwright

JS = r"""
() => {
const vw=document.documentElement.clientWidth;
const all=[...document.querySelectorAll('body *')];
const t=e=>((e.innerText||e.textContent||(e.getAttribute&&e.getAttribute('aria-label'))||e.tagName)+'').trim().replace(/\s+/g,' ').slice(0,40);
const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0};
const ticker=e=>e.closest('[class*=ticker]');
const over=all.filter(e=>vis(e)&&!ticker(e)&&e.getBoundingClientRect().right>vw+1&&getComputedStyle(e).position!=='fixed'&&!e.closest('[class*=overflow-x], [class*=snap-x], [class*=carousel]')).slice(0,15).map(e=>e.tagName+'.'+(e.className+'').slice(0,60)+' w='+Math.round(e.getBoundingClientRect().width));
const taps=[...document.querySelectorAll('a,button,[role=button],input,select,summary')].filter(e=>vis(e)&&!ticker(e)).filter(e=>{const r=e.getBoundingClientRect();return r.height<44||r.width<44}).map(e=>{const r=e.getBoundingClientRect();return t(e)+' | '+Math.round(r.width)+'x'+Math.round(r.height)});
const small={};all.filter(e=>vis(e)&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim().length>2)).forEach(e=>{const f=parseFloat(getComputedStyle(e).fontSize);if(f<13){small[f]=(small[f]||0)+1}});
const secs=[...document.querySelectorAll('main section, section')].filter(vis).map(s=>((s.id||'')+' '+t(s.querySelector('h2,h1')||s)).slice(0,45)+': '+Math.round(s.getBoundingClientRect().height)+'px');
const hero=document.querySelector('section');const hr=hero?hero.getBoundingClientRect():null;
const h1=document.querySelector('h1');
const grids=[...document.querySelectorAll('[class*=grid]')].filter(vis).map(g=>{const cs=getComputedStyle(g);return cs.gridTemplateColumns.split(' ').length}).reduce((a,c)=>{a[c]=(a[c]||0)+1;return a},{});
const fixed=all.filter(e=>vis(e)&&['fixed','sticky'].includes(getComputedStyle(e).position)).map(e=>t(e).slice(0,25)+' '+getComputedStyle(e).position+' h='+Math.round(e.getBoundingClientRect().height));
return {vw, docW:document.documentElement.scrollWidth, pageH:document.documentElement.scrollHeight, telas:+(document.documentElement.scrollHeight/innerHeight).toFixed(1),
 heroH:hr&&Math.round(hr.height), h1:h1&&{txt:t(h1),fs:getComputedStyle(h1).fontSize,lh:getComputedStyle(h1).lineHeight},
 overflow:over, tapsPequenos:taps.length, taps:taps.slice(0,40), textoPequeno:small, colunasGrids:grids, fixos:fixed, secoes:secs};
}
"""

async def run(url, nome):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        dev = p.devices["iPhone 13"]
        ctx = await b.new_context(**{**dev, "viewport": {"width": 390, "height": 844}})
        pg = await ctx.new_page()
        await pg.goto(url, wait_until="networkidle", timeout=90000)
        await pg.wait_for_timeout(2500)
        # rolar para carregar tudo
        h = await pg.evaluate("document.documentElement.scrollHeight")
        y = 0
        while y < h:
            y += 700; await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(250)
            h = await pg.evaluate("document.documentElement.scrollHeight")
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(800)
        res = await pg.evaluate(JS)
        json.dump(res, open(f"{nome}.json", "w"), ensure_ascii=False, indent=1)
        # capturas por tela
        total = await pg.evaluate("document.documentElement.scrollHeight")
        i = 0
        for y in range(0, min(total, 844*14), 844):
            await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(500)
            await pg.screenshot(path=f"{nome}-{i:02d}.png"); i += 1
        await b.close()

asyncio.run(run(sys.argv[1], sys.argv[2]))
```

## Apêndice C: projecoes.py

Precisa de `statsmodels`, `numpy`, `pandas` e `openpyxl` (`pip install statsmodels openpyxl --break-system-packages`, se não houver).

```python
#!/usr/bin/env python3
"""Projecoes para a secao "Para onde vai {Cidade}" e para os modulos de vocacao (skill cidade-em-numeros-procidade).

Uso:
  python3 projecoes.py populacao 3205002                 -> AiBi (IBGE) ate 2040, com validacao 2000/2010 -> 2022
  python3 projecoes.py serie 3205002 --sidra 5938/37 --real --ate 2030    -> serie SIDRA municipal
  python3 projecoes.py serie arquivo.json --ate 2030 [--real] [--taxa]   -> serie propria {"ano": valor}

Tecnicas (todas publicadas e de uso corrente):
  - Populacao: metodo AiBi (tendencia de crescimento: Madeira e Simoes, 1972), usado pelo IBGE nas estimativas
    municipais, distribuindo a projecao oficial da UF (IBGE, Projecoes da Populacao, revisao 2024).
  - Series anuais: ETS com tendencia amortecida (Hyndman et al., statsmodels), Holt linear, tendencia log-linear (MQO)
    e passeio aleatorio com deriva (referencia). Escolha pelo menor MAPE em validacao de origem movel
    (Hyndman e Athanasopoulos, Forecasting: Principles and Practice). Intervalos de previsao de 80% e 95%.
  - Valores em reais: deflacionados pelo IPCA medio anual (SIDRA 1737) antes de modelar; a projecao sai em reais do
    ultimo ano completo. Taxas em %: transformacao logit, para nunca passar de 0 ou 100.
Regras: menos de 8 pontos -> nao projeta; MAPE de validacao acima de 15% -> so "tendencia", sem numero publicado.
"""
import argparse, io, json, math, sys, time, urllib.request, warnings
import numpy as np

warnings.filterwarnings("ignore")
UA = {"User-Agent": "procidade-projecoes/1.0"}
PROJ_UF = "https://ftp.ibge.gov.br/Projecao_da_Populacao/Projecao_da_Populacao_2024/projecoes_2024_tab4_indicadores.xlsx"

def get(url, binario=False):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                b = r.read()
                return b if binario else json.loads(b.decode("utf-8"))
        except Exception:
            if i == 2:
                raise
            time.sleep(3 * (i + 1))

def sidra(caminho):
    rows = get(f"https://apisidra.ibge.gov.br/values/t/{caminho}?formato=json")[1:]
    out = {}
    for r in rows:
        ano = next((r[k] for k in ("D3N", "D2N", "D4N") if str(r.get(k, ""))[:4].isdigit() and len(str(r[k])) == 4), None)
        try:
            out[int(ano)] = float(r["V"])
        except (TypeError, ValueError):
            pass
    return dict(sorted(out.items()))

# ---------- populacao: AiBi ----------
def proj_uf(sigla="ES"):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(get(PROJ_UF, binario=True)), read_only=True)
    ws = wb[wb.sheetnames[0]]
    serie = {}
    for r in ws.iter_rows(values_only=True):
        if r and len(r) > 4 and r[2] == sigla and isinstance(r[0], int):
            serie[r[0]] = float(r[4])
    return serie

def aibi(cod, anos=(2030, 2035, 2040)):
    """AiBi ancorado no Censo 2022 e na estimativa oficial mais recente do IBGE; a UF segue o ritmo da projecao oficial."""
    cens = sidra(f"202/n6/{cod}/v/93/p/all"); cens.update(sidra(f"4709/n6/{cod}/v/93/p/all"))
    uf_cens = sidra("202/n3/32/v/93/p/all"); uf_cens.update(sidra("4709/n3/32/v/93/p/all"))
    est = sidra(f"6579/n6/{cod}/v/9324/p/all"); uf_est = sidra("6579/n3/32/v/9324/p/all")
    t1 = max(a for a in est if a in uf_est)
    uf = proj_uf("ES")
    ufp = {t: uf_est[t1] * uf[t] / uf[t1] for t in uf if t >= t1}   # UF no nivel da estimativa oficial, no ritmo da projecao
    def ajusta(p0, p1, u0, u1):
        a = (p1 - p0) / (u1 - u0); return a, p0 - a * u0
    # validacao: ajuste nos censos 2000 e 2010, previsao do censo 2022
    a0, b0 = ajusta(cens[2000], cens[2010], uf_cens[2000], uf_cens[2010])
    prev22 = a0 * uf_cens[2022] + b0; erro = 100 * (prev22 - cens[2022]) / cens[2022]
    a, b = ajusta(cens[2022], est[t1], uf_cens[2022], uf_est[t1])
    proj = {t: round(a * ufp[t] + b) for t in anos if t in ufp}
    faixa = {t: [round(v * (1 - abs(erro) / 100 * (t - t1) / 12)), round(v * (1 + abs(erro) / 100 * (t - t1) / 12))] for t, v in proj.items()}
    return {"indicador": "população residente", "metodo": f"AiBi (tendência de crescimento), ajustado entre o Censo 2022 e a estimativa {t1} do IBGE; total do ES no ritmo da projeção oficial (revisão 2024)",
            "fonte": "IBGE: Censos (SIDRA 202 e 4709), estimativas (SIDRA 6579) e Projeções da População, revisão 2024",
            "ponto_de_partida": {"ano": t1, "estimativa_oficial": est[t1]},
            "validacao": {"teste": "ajuste nos censos 2000 e 2010, previsão do Censo 2022 (12 anos)", "previsto": round(prev22),
                          "censo_2022": cens[2022], "erro_%": round(erro, 2)},
            "projecao": proj, "faixa_aprox": faixa,
            "nota": "faixa = erro da validação, proporcional ao horizonte (12 anos)", "publicar": abs(erro) <= 10}

# ---------- series anuais ----------
def ipca_medio():
    rows = get("https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all?formato=json")[1:]
    acc = {}
    for r in rows:
        try:
            ano = int(r["D3C"][:4]); acc.setdefault(ano, []).append(float(r["V"]))
        except (ValueError, KeyError):
            pass
    return {a: sum(v) / len(v) for a, v in acc.items() if len(v) == 12}

def logit(x): x = np.clip(np.asarray(x) / 100, 1e-4, 1 - 1e-4); return np.log(x / (1 - x))
def ilogit(z): return 100 / (1 + np.exp(-np.asarray(z)))

def modelos(y, h):
    """Retorna {nome: (previsao[h], lo80, hi80, lo95, hi95)} para y (np.array)."""
    from statsmodels.tsa.exponential_smoothing.ets import ETSModel
    out = {}
    n = len(y); t = np.arange(n)
    # passeio aleatorio com deriva
    d = np.diff(y); drift = d.mean(); s = d.std(ddof=1) if n > 2 else 0
    hh = np.arange(1, h + 1); f = y[-1] + drift * hh; se = s * np.sqrt(hh * (1 + hh / (n - 1)))
    out["deriva"] = (f, f - 1.2816 * se, f + 1.2816 * se, f - 1.96 * se, f + 1.96 * se)
    # tendencia log-linear (so serie positiva)
    if (y > 0).all():
        X = np.vstack([np.ones(n), t]).T; ly = np.log(y)
        beta, res, *_ = np.linalg.lstsq(X, ly, rcond=None)
        sig = math.sqrt(((ly - X @ beta) ** 2).sum() / (n - 2))
        tf = np.arange(n, n + h); Xf = np.vstack([np.ones(h), tf]).T
        xtx = np.linalg.inv(X.T @ X); sef = sig * np.sqrt(1 + np.einsum("ij,jk,ik->i", Xf, xtx, Xf)); m = Xf @ beta
        out["log-linear"] = (np.exp(m), np.exp(m - 1.2816 * sef), np.exp(m + 1.2816 * sef), np.exp(m - 1.96 * sef), np.exp(m + 1.96 * sef))
    # ETS: Holt e Holt amortecido
    for nome, damped in (("holt", False), ("ets-amortecido", True)):
        try:
            import pandas as pd
            mod = ETSModel(pd.Series(y.astype(float)), error="add", trend="add", damped_trend=damped).fit(disp=False)
            pr = mod.get_prediction(start=n, end=n + h - 1)
            f80 = pr.summary_frame(alpha=0.2); f95 = pr.summary_frame(alpha=0.05)
            out[nome] = (f80["mean"].values, f80["pi_lower"].values, f80["pi_upper"].values, f95["pi_lower"].values, f95["pi_upper"].values)
        except Exception:
            pass
    return out

def valida(y, h, origens=3):
    """MAPE por modelo em validacao de origem movel (ultimas `origens` origens, horizonte ate h)."""
    erros = {}
    for k in range(origens, 0, -1):
        corte = len(y) - k
        if corte < 6:
            continue
        hk = min(h, k)
        for nome, (f, *_r) in modelos(y[:corte], hk).items():
            real = y[corte:corte + hk]
            erros.setdefault(nome, []).extend(list(np.abs((f[:hk] - real) / real) * 100))
    return {n: float(np.mean(e)) for n, e in erros.items() if e}

def projeta(serie, ate, real=False, taxa=False, nome="indicador", fonte=""):
    serie = {int(a): float(v) for a, v in serie.items() if v is not None}
    anos = sorted(serie)
    if len(anos) < 8:
        return {"indicador": nome, "publicar": False, "motivo": f"série curta ({len(anos)} pontos); mínimo 8"}
    nota = None
    if real:
        ip = ipca_medio(); base = max(a for a in ip if a <= max(anos) + 2)
        anos = [a for a in anos if a in ip]
        serie = {a: serie[a] * ip[base] / ip[a] for a in anos}; nota = f"valores em reais de {base}, deflacionados pelo IPCA médio anual"
    y = np.array([serie[a] for a in anos]); z = logit(y) if taxa else y
    h = ate - anos[-1]
    if h < 1:
        return {"indicador": nome, "publicar": False, "motivo": "último dado já alcança o horizonte"}
    mape = valida(z if not taxa else z, min(h, 3))
    if taxa:  # MAPE medido na escala original
        mape = {}
        for k in range(3, 0, -1):
            corte = len(z) - k
            if corte < 6: continue
            for n_, (f, *_r) in modelos(z[:corte], k).items():
                mape.setdefault(n_, []).extend(list(np.abs((ilogit(f[:k]) - y[corte:corte + k]) / y[corte:corte + k]) * 100))
        mape = {n_: float(np.mean(e)) for n_, e in mape.items()}
    melhor = min(mape, key=mape.get)
    f, l80, u80, l95, u95 = modelos(z, h)[melhor]
    tr = ilogit if taxa else (lambda v: v)
    proj = {anos[-1] + i + 1: {"valor": float(tr(f[i])), "faixa_80": [float(tr(l80[i])), float(tr(u80[i]))],
                                "faixa_95": [float(tr(l95[i])), float(tr(u95[i]))]} for i in range(h)}
    return {"indicador": nome, "fonte": fonte, "serie_usada": f"{anos[0]}–{anos[-1]} ({len(anos)} pontos)", "nota": nota,
            "modelos_testados_mape_%": {k: round(v, 2) for k, v in sorted(mape.items(), key=lambda x: x[1])},
            "modelo_escolhido": melhor, "mape_validacao_%": round(mape[melhor], 2),
            "projecao": proj, "publicar": mape[melhor] <= 15,
            "rotulo": "projeção" if mape[melhor] <= 15 else "tendência (erro alto, sem número publicado)"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["populacao", "serie"])
    ap.add_argument("alvo", help="código IBGE ou arquivo JSON {ano: valor}")
    ap.add_argument("--sidra", help="tabela/variável, ex. 5938/37")
    ap.add_argument("--ate", type=int, default=2030)
    ap.add_argument("--real", action="store_true"); ap.add_argument("--taxa", action="store_true")
    ap.add_argument("--nome", default="indicador"); ap.add_argument("--fonte", default="")
    a = ap.parse_args()
    if a.modo == "populacao":
        r = aibi(a.alvo)
    else:
        if a.sidra:
            t, v = a.sidra.split("/")
            serie = sidra(f"{t}/n6/{a.alvo}/v/{v}/p/all"); fonte = a.fonte or f"IBGE, SIDRA {t}, variável {v}"
        else:
            serie = json.load(open(a.alvo)); fonte = a.fonte
        r = projeta(serie, a.ate, a.real, a.taxa, a.nome, fonte)
    print(json.dumps(r, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
```