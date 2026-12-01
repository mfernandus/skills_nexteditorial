---
name: "auditoria-mapas-destinos-es"
description: "Auditoria contínua do mapas.nx.tv.br (Destinos ES), só no Mac antigo: começa pelas 50 principais atrações do ES e depois roda município a município, alternando regiões, com todo o sistema conferido em 30 dias."
---

# Auditoria contínua do mapas (Destinos ES)

Pedido do Mário Fernando em 01/12/2026. A skill não cria lugar novo (isso é da `atualizacao-mapas-destinos-es`). Ela confere o que já está no ar e garante que cada ficha diga a verdade sobre o lugar. Tudo em português do Brasil, sem caixa alta.

Apoios obrigatórios: `atualizacao-mapas-destinos-es` (sistema, API, helper `api`, categorias), `tratamento-fotos-next` (cor e luz), `estilo-redacao-next` (tom do Destinos ES), `busca-empresas-cnpj-next` (CNPJ Aberto), `raspagem-web-next` (site que não abre na leitura comum). Regras de enriquecimento: `claude/padrao-enriquecimento-destinos-es.md`. Roteiro de ambiente: `claude/rodada-diaria-mapas.md`, seção 1, no projeto Site Destinos ES (Novo).

**Modelo:** Sonnet na rotina. Opus só na dupla checagem semanal (seção 9).

## 0. Só no Mac antigo (regra do Mário, 01/12/2026)

Todas as skills e rodadas de atualização do Destinos ES rodam **somente no Mac antigo**: Claude in Chrome no navegador de deviceId `3d303eb2-37f7-4123-9f9c-41ed9726f567` (o nome na lista muda: "Browser 1", "Browser 2", "Mac Air 2024"; o que vale é o deviceId; confira também que o localStorage tem `KITB1` e `LOCK_MAPAS`).

- Mac antigo fora da lista ou sem responder: **não usar nenhum outro navegador**, nem para leitura. Marcar a rodada como "adiada" no ciclo, avisar o Mário (Mac ligado, Chrome aberto) e parar. O próximo disparo retoma.
- Caiu no meio: esperar a volta do mesmo deviceId e retomar pelo localStorage. Nunca terminar a rodada em outro Chrome.
- Login: `GET /api/me`; 401 = adiada e pedido de login ao Mário no Mac antigo. Nunca digitar senha.

## 1. A ordem: as 50 principais primeiro, depois os municípios em rodízio

### 1.1 Fase 1 — as 50 principais atrações do ES

A auditoria começa por elas, nesta ordem (as que o Mário citou vêm primeiro). Na primeira rodada, casar cada item com o id do mapas (nome, município e coordenada) e gravar o id no ciclo. Atração que não está no mapas não é criada aqui: vai para a fila como pedido à `atualizacao-mapas-destinos-es`. Itens que reúnem mais de um ponto (ex.: Itaúnas) auditam todos os pontos daquele lugar. O Mário pode trocar itens da lista.

| # | Atração | Município |
|---|---|---|
| 1 | Itaúnas (vila, dunas e rio) | Conceição da Barra |
| 2 | Praia do Morro | Guarapari |
| 3 | Pedra Azul | Domingos Martins |
| 4 | Rota do Lagarto | Domingos Martins e Venda Nova do Imigrante |
| 5 | Matilde e Cachoeira de Matilde | Alfredo Chaves |
| 6 | Urussuquara | São Mateus |
| 7 | O Frade e a Freira | Itapemirim, Cachoeiro de Itapemirim e Vargem Alta |
| 8 | Convento da Penha | Vila Velha |
| 9 | Pico da Bandeira e Parque Nacional do Caparaó | Ibitirama e Dores do Rio Preto |
| 10 | Guriri | São Mateus |
| 11 | Sítio Histórico do Porto de São Mateus | São Mateus |
| 12 | Pontal do Ipiranga | Linhares |
| 13 | Lagoa Juparanã | Linhares |
| 14 | Regência | Linhares |
| 15 | Reserva Natural Vale | Linhares |
| 16 | Pedra do Elefante | Nova Venécia |
| 17 | Pontões Capixabas | Pancas |
| 18 | Santa Cruz e Coqueiral | Aracruz |
| 19 | Mosteiro Zen Morro da Vargem | Ibiraçu |
| 20 | Praia Grande | Fundão |
| 21 | Praia da Costa e Farol Santa Luzia | Vila Velha |
| 22 | Morro do Moreno | Vila Velha |
| 23 | Centro histórico de Vitória (Palácio Anchieta e Catedral) | Vitória |
| 24 | Curva da Jurema e Ilha do Boi | Vitória |
| 25 | Parque da Pedra da Cebola | Vitória |
| 26 | Ilha das Caieiras | Vitória |
| 27 | Manguinhos | Serra |
| 28 | Mestre Álvaro | Serra |
| 29 | Parque Estadual Paulo César Vinha e Setiba | Guarapari |
| 30 | Meaípe | Guarapari |
| 31 | Enseada Azul | Guarapari |
| 32 | Areia Preta | Guarapari |
| 33 | Santuário Nacional de São José de Anchieta | Anchieta |
| 34 | Iriri | Anchieta |
| 35 | Monte Aghá (atrativo de Piúma) | Itapemirim |
| 36 | Ilhas e orla de Piúma | Piúma |
| 37 | Praia Central e Lagoa do Siri | Marataízes |
| 38 | Itaoca e Itaipava | Itapemirim |
| 39 | Praia das Neves | Presidente Kennedy |
| 40 | Pico do Itabira | Cachoeiro de Itapemirim |
| 41 | Casa dos Braga | Cachoeiro de Itapemirim |
| 42 | Centro histórico de Muqui | Muqui |
| 43 | Centro e Rua de Lazer | Domingos Martins |
| 44 | Agroturismo de Venda Nova do Imigrante | Venda Nova do Imigrante |
| 45 | Santa Teresa (Museu Mello Leitão e Vale do Canaã) | Santa Teresa |
| 46 | Parque Estadual do Forno Grande | Castelo |
| 47 | Gruta do Limoeiro | Castelo |
| 48 | Pedra Menina e Vale da Grama | Dores do Rio Preto |
| 49 | Cachoeira da Fumaça | Alegre e Ibitirama |
| 50 | Patrimônio da Penha | Divino de São Lourenço |

Cada rodada da fase 1 audita cerca de 10 itens, com o entorno de cada um. A fase dura uns 2 dias.

### 1.2 Fase 2 — os 78 municípios, um por rodada, alternando regiões

Depois das 50, uma rodada = um município inteiro (pontos turísticos com o entorno, depois os locais soltos do município). O rodízio é:

**norte → Grande Vitória → sul → montanhas e Caparaó → norte → …**

Dentro de cada bloco, a ordem é de norte para sul pela latitude da sede, começando por Conceição da Barra. Na primeira rodada, montar os quatro blocos com `/api/mapa/municipios` e `/api/mapa/regioes` (regiões da Setur-ES) e gravar a lista no ciclo:

- **Norte:** litoral norte, noroeste e vale do rio Doce (Conceição da Barra, Pedro Canário, Montanha, São Mateus, Nova Venécia, Linhares, Colatina, Aracruz…).
- **Grande Vitória:** Fundão, Serra, Vitória, Cariacica, Vila Velha, Viana, Guarapari.
- **Sul:** litoral sul e região do café do sul (Anchieta, Piúma, Itapemirim, Marataízes, Presidente Kennedy, Cachoeiro de Itapemirim, Muqui…).
- **Montanhas e Caparaó:** montanhas capixabas, região dos imigrantes e Caparaó (Santa Teresa, Santa Leopoldina, Domingos Martins, Venda Nova do Imigrante, Castelo, Alegre, Dores do Rio Preto…).

Regras do rodízio:
- Pontos já auditados na fase 1 não são refeitos no mesmo ciclo; o município audita o resto.
- Município grande que não fecha numa rodada continua na rodada seguinte, e depois o rodízio segue de onde parou.
- Bloco esgotado (a Grande Vitória acaba antes) sai do rodízio até o próximo ciclo.
- Atrasado para fechar em 30 dias: a rodada pode pegar dois municípios pequenos do mesmo bloco.
- Ciclo fechado: o próximo recomeça pelas 50 principais e depois pelo rodízio.

### 1.3 Disparos e arquivo do ciclo

- Três rodadas por dia (proposta: 10h51, 13h51 e 16h51), longe dos disparos do cadastro (19h51, 1h51, 7h51). Com 3 por dia, as 50 principais e os 78 municípios cabem em 30 dias.
- Arquivo: `claude/ciclo-auditoria-mapas.md` no projeto. Guarda a lista das 50 com os ids, os quatro blocos em ordem, o ponteiro do rodízio (último bloco e último município), e uma linha por município: situação (pendente, em andamento, adiada, feito), data, nota média e fichas vermelhas.
- Rodada nunca dobra: se outra sessão de auditoria usou a `api` há menos de 5 minutos (`LOCK_MAPAS.auditoria.ultimo`), encerrar em silêncio.
- Fichas vermelhas (nota abaixo de 60) voltam 15 dias depois, na rodada do mesmo bloco.

## 2. O modelo de auditoria (cinco camadas)

1. **Afirmação por afirmação.** Cada texto é quebrado em afirmações verificáveis (nome, distância, altitude, clima, estrada, horário, "tem estacionamento"). Cada uma recebe um selo: **confirmada** (fonte atual), **plausível** (fonte antiga ou indireta), **sem fonte** ou **contradita**.
2. **Risco por volatilidade.** Funcionamento, horário, telefone, preço e estrada exigem fonte de até 12 meses. História, geografia e relevo aceitam fonte antiga.
3. **Linguagem honesta.** O texto descreve o que é estável e observável; avalia só o que tem fonte (seção 4.3).
4. **Nota da ficha (0 a 100)** (seção 7).
5. **Olho humano:** dupla checagem semanal e, com o sim do Mário, conferência pelos guias da rede (seção 9).

## 3. Ambiente

- Tudo pelo Mac antigo (seção 0). Kit como no roteiro da rodada diária, seção 1: `(0,eval)(localStorage.getItem('KITB1'))`, fila global da `api`, `trava('auditoria')` e, ao fechar, `soltaTrava()`. Com outra rodada ativa, `__gap` 1100; com duas, 1700.
- Leitura da ficha: `GET /api/mapa/{id}` e `?lang=en`. Contas e scripts pesados (fotos, distâncias) no contêiner, com os dados que a aba devolve.
- Retorno do javascript_tool sem `?`, `&` ou `=`. Progresso no localStorage a cada item (`AUD_<data>`), para retomar se a aba fechar.

## 4. Passo a passo por ponto

### 4.1 Fontes, nesta ordem de força

1. prefeitura e secretaria de turismo, Setur-ES, DER-ES, ICMBio, Iema, IBGE;
2. INMET (normais climatológicas) e altitude do ponto;
3. Google pelo servidor do painel (endereço, situação, horários, avaliações);
4. CNPJ Aberto (situação cadastral);
5. Instagram e site oficial do lugar;
6. imprensa local recente, só como pista para estrada e obras (o fato se confirma na fonte oficial). ES Hoje é só pista, nunca fonte.

### 4.2 Nomes e referências locais

- Nome do lugar, município, distrito, bairro e rodovia com a grafia oficial (IBGE, prefeitura, DER-ES).
- **Município certo:** coordenada dentro do município (endereço do Google e malha do IBGE). Exceção decidida: Monte Aghá fica em Itapemirim, mas é atrativo de Piúma.
- **Distâncias:** recalcular cada `distance_km` dos vinculados pela coordenada (Haversine). Diferença acima de 20% ou de 0,5 km: corrigir. Distâncias citadas no texto também.
- Pontos de referência do texto (igreja, praça, trevo) precisam existir e estar perto.

### 4.3 Texto: linguagem honesta

Campos: `subtitle`, `description_headline`, `ai_description`, `about`, os 4 blocos com headline e as 6 informações importantes.

- **Estrada:** descrever o que é estável — tipo de via (asfalto, calçamento, terra), trecho, serra, curvas, o que se vê no caminho (cafezal, eucalipto, mata atlântica, pasto, mar). Estado de conservação só com fonte de até 12 meses e com o mês da fonte no texto: "trecho de terra que fica escorregadio na chuva (prefeitura, out/2026)". Sem fonte recente: nada de "recém-asfaltada", "estrada ótima", "linda estrada". Com obra ou buraco confirmado: dizer, sem drama, e sugerir veículo adequado.
- **Clima:** normais do INMET da estação mais próxima com altitude parecida e a altitude do ponto. Meses de chuva e de frio, temperatura típica, o que levar. Nunca o clima de outro município.
- **Como chegar:** rodovias e acessos reais, distância de Vitória pela rota, transporte público só se confirmado.
- **Proibido sem fonte:** superlativo, "imperdível", promessa ("sempre vazia", "água cristalina o ano todo"), número inventado.
- **Permitido:** descrição sensorial do que é estável ("cercada de mata nativa", "areia clara e mar aberto").
- Tom pela `estilo-redacao-next` (turismo). Sem caixa alta.

### 4.4 Entorno: aberto, fechado ou duvidoso

| Sinal | Situação | O que fazer |
|---|---|---|
| Google fechado permanentemente e nenhuma avaliação em 12 meses (hospedagem: também sem CNPJ ativo) | fechado | marcar "Fechado permanentemente" (padrão 8.2); desvincular só com o sim do Mário |
| Google fechado temporariamente | fechado temporariamente | marcar e voltar em 7 dias |
| Sinais em conflito, ou atrativo natural dado como fechado | duvidoso | fila |
| Aberto, mas última avaliação há mais de 18 meses e Instagram parado há mais de 12 | duvidoso | fila |
| Aberto com avaliação recente | aberto | conferir horário, telefone e site |

- Campo vazio: preenchido com o dado do Google. Campo diferente do Google: fila com os dois valores.
- Celular de 9 dígitos vira WhatsApp. Selo Sindihotéis-ES: conferir se o associado continua na lista.

### 4.5 Fotos

Para o ponto e os vinculados de comida, hospedagem e atrações:

**a) Medir** no contêiner (Pillow + OpenCV): lado maior, nitidez (variância do Laplaciano), estouro e empastamento, data do EXIF, marca de tratamento. E **olhar a foto**: mostra o lugar e o que ele tem de mais conhecido? Torta, com gente na frente, placa, lixo, céu cinza estourado?

**b) Nota da foto (0 a 5)** em resolução, nitidez, luz, composição, representatividade e atualidade. Mínimos: principal com 1920 px no lado maior; galeria com 1600 px; abaixo de 1200 px é baixa resolução.

**c) Comparar com o NX Fotos** (`buscar`, `fotos_relacionadas`, `mostrar_imagens`). Se houver foto melhor, trocar a principal ou reordenar sozinho (Claude escolhe a foto). A antiga fica na galeria.

**d) Comparar com a referência pública** (Setur-ES, prefeitura, Instagram oficial, fotos mais vistas no Google), só como referência de ângulo, hora e elemento-símbolo. **Nunca baixar nem subir essas imagens.** Se a nossa melhor foto não mostra o que o público espera ver, vai para a pauta.

**e) Tratar e ampliar** quando a melhor foto disponível é fraca:
1. ampliação primeiro, no original: super-resolução fiel 2x (4x só abaixo de 800 px), com Real-ESRGAN no contêiner (`pip install realesrgan --break-system-packages`, modelo `RealESRGAN_x4plus`) ou, se não instalar, `mcp__Krea_AI__enhance_image` com criatividade mínima;
2. depois a `tratamento-fotos-next` com `--marca destinos` (cor, luz, foco e contraste);
3. conferir artefato em rosto, letreiro, placa, folhagem e água; se a IA inventou detalhe, descartar a ampliada e usar a original tratada;
4. arquivo com `_upx2` ou `_upx4` no nome, crédito e legenda do original, cópia local e a anotação "ampliada por IA" no registro;
5. nunca degradê ou tom rosa e roxo; nunca trocar o céu; nunca foto de IA para lugar real.

**f) Pauta de captação.** Foto ampliada é remendo. Entra na pauta toda foto com nota de resolução abaixo de 3, ponto sem foto do elemento-símbolo, galeria só com fotos de mais de 5 anos ou com menos de 3 fotos boas. Cada linha: lugar, município, prioridade (alta para principal de ponto turístico, hotel e restaurante), o que fotografar, melhor horário e luz, ângulo de referência descrito em palavras e contato do lugar.

## 5. O que corrige direto e o que vai para a fila

**Direto (valor antigo guardado no registro):** campo vazio com dado do Google; distância dos vinculados; "Fechado" quando os sinais concordam (padrão 8.2); título sem SEO; WhatsApp; troca e reordenação de foto pelo NX Fotos; foto tratada e ampliada no lugar da fraca (a original fica na galeria).

**Fila (planilha Fila de curadoria, aba "Auditoria <município ou 50 principais> DD-MM"):** erro de fato em texto preenchido, com a correção proposta e a fonte (padrão 7: só corrige com o ok do Mário; se ele liberar correção direta, muda aqui); frase de estrada ou clima sem fonte, com a versão neutra proposta; fechar, desvincular, apagar ou tirar ponto turístico; dado divergente do Google; coordenada fora do município; local duvidoso.

## 6. Nunca sem o sim do Mário

Apagar local, foto ou vínculo; tirar ponto turístico; marcar verificado; criar ou renomear categoria ou tag; inventar dado; subir foto sem tratamento, crédito, marca no nome e cópia local; subir imagem baixada da web ou gerada por IA; raspar site que bloqueia robôs; rodar em outro navegador que não o Mac antigo; pôr chave ou senha em doc, skill ou Ponte; mandar a pauta ou a amostra para fora.

## 7. Nota da ficha

| Bloco | Peso | Perde ponto quando |
|---|---|---|
| Texto | 35 | afirmação contradita (−10 cada), sem fonte (−3), uma das 6 informações vazia (−3), clima ou estrada genéricos (−5) |
| Nomes e lugar | 15 | grafia errada (−5), município ou coordenada errados (−15), distância errada (−2 cada) |
| Entorno | 20 | vinculado fechado ainda no ar (−5 cada), duvidoso (−2), sem comida ou hospedagem num raio de 15 km quando existe (−5) |
| Fotos | 30 | principal abaixo de 1920 px (−10), sem elemento-símbolo (−8), galeria com menos de 3 boas (−6), foto ampliada por IA na principal (−3) |

85 ou mais: verde. 60 a 84: amarelo. Abaixo de 60: vermelho, volta em 15 dias e vai no topo do aviso.

## 8. Fechamento da rodada

1. Atualizar `claude/ciclo-auditoria-mapas.md` (situação, data, nota, ponteiro do rodízio).
2. Registro em `claude/auditoria-mapas-log.md`: pontos e vinculados auditados, correções com antes e depois, fotos trocadas, ampliadas e tratadas, itens na fila, custo.
3. Aba na planilha Fila de curadoria — Destinos ES (`upload_asset` no artefato `04ae0717-fae4-4357-8e17-d6612a8223c2`, `importFile` no workbook `1aWzYVCSZz2RH5DUkfEFDB`). A pauta acumula na aba fixa "Pauta de fotos".
4. Ponte: entrada no registro canônico `1-QLziD9_muoRfKIQ3kj2wio8O1bQjpGYRMThTvyWHyw`, status proposta; conferir a gravação.
5. Aviso curto ao Mário: o que foi auditado, % do ciclo, fichas vermelhas, fechados achados, fotos trocadas, pautas novas, link da aba e o próximo da fila.
6. Último dia do ciclo: resumo mensal com nota média por região e município, as 10 piores fichas e a pauta priorizada. Números em peça do NXtab.

## 9. Olho humano

- **Toda segunda:** sorteia 5% das fichas auditadas na semana e reaudita no Opus, sem ler o registro da primeira auditoria. Divergência vira lição no registro e, se repetir, regra nesta skill.
- **Fim do ciclo (só com o sim do Mário):** 2 fichas por região para os guias da rede conferirem no local.

## 10. Custo

- Google: só situação, horário e telefone; fotos do Google só quando forem usadas. Teto de US$ 5 por dia; acima, parar e avisar.
- Ampliação: Real-ESRGAN no contêiner primeiro; Krea só para a principal de ponto turístico.