---
name: "youtube-comunhao-titulos"
description: "Publica de ponta a ponta um vídeo da Revista Comunhão no YouTube: títulos A/B, descrição, tags, cards, tela final, capa publicada e 3 a 5 Shorts no corte limpo, com selos do programa e da marca e capa, prontos no canal. Download do original já liberado."
---

# Pacote de publicação no YouTube — Revista Comunhão

Esta skill padroniza a forma como a equipe da Comunhão publica os vídeos do canal oficial (youtube.com/revistacomunhaooficial): título, teste A/B, descrição, capítulos, links rastreados, tags, Spotify, tela final, cards, playlist, thumb e Shorts. O objetivo é fazer cada vídeo ser encontrado na busca do YouTube e do Google, ser clicado por quem vê a miniatura e levar o espectador para o próximo vídeo, para o canal e para o portal.

Use SEMPRE que alguém da equipe pedir título de vídeo, sugestão de título, teste A/B, descrição de YouTube, tags, capítulos, tela final, cards, playlist, thumb/capa, Shorts/cortes ou "subir vídeo" da Comunhão — mesmo que mande só o tema, o nome do convidado, uma transcrição ou um link.

## Estilo do texto

Decisão do Mário Fernando de 30/11/2026: antes de escrever títulos, descrição, capítulos, texto da capa, comentário fixado e textos dos Shorts, carregue a skill `estilo-redacao-next` (partes 1, 3 e 4) e siga-a: linguagem evangélica do meio (membros, e não fiéis; bordões de púlpito só em fala), nada de linguagem de IA, título sem artigo no início, citação bíblica curta em NTLH, NVI ou NVT com a referência abreviada no fim da frase (Mt 5.1). Regras de plataforma desta skill (tamanho dos campos, teste A/B, tags, capítulos, links, cards e tela final) continuam valendo onde o YouTube pedir. Vale também quando a `youtube-lote-noturno-next` rodar esta skill.

## Ferramentas do pacote

O arquivo `youtube-comunhao-titulos.skill` distribuído ao time traz tudo o que é preciso para reproduzir thumb e Shorts sem refazer o trabalho de base (se a pasta da skill não tiver `scripts/` e `assets/`, peça o arquivo .skill completo):

| Arquivo | Para quê |
|---|---|
| `scripts/gerar_thumb.py config.json saida.png` | Monta a thumb 1600×900 sobre a arte do template (manchete, nome, apoio opcional, foto). Centraliza o bloco na faixa sozinho (`"y0": "auto"`) e nunca deixa a manchete abaixo do corpo 38. Requer `pip install playwright` + Chromium. |
| `scripts/tratar_foto.py quadro.png recorte.png [0.6]` | Tratamento da foto: restauração facial com IA (GFPGAN), recorte com refino de cabelo, cor, rim light. Requer `gfpgan`, `rembg` e os pesos `weights/GFPGANv1.4.pth` (instruções no topo do arquivo). |
| `scripts/gerar_visual_short.py moldura\|capa config.json saida.png` | Visual dos Shorts no padrão **Comunhão play** (1080×1920 PNG): `moldura` saiu de uso em 18/11/2026 (os Shorts saem no corte limpo, Passo 13); `capa` gera o template antigo da miniatura (faixa laranja, logo play) e também saiu de uso: a capa do Short segue o modelo foto cheia (Passo 13, item 8). Requer `playwright` + Chromium. |
| `scripts/cortar_shorts.py video.mp4 shorts.json pasta [legendas.srt]` | Versão antiga, com moldura: não usar para montar. A montagem do corte limpo é o comando ffmpeg do Passo 13, item 7. |
| `assets/` | `base_clean.png` (template sem texto e sem a pessoa de exemplo), `template.jpg` (original), logos isolados (`logo_play.png`, `logo_entrevista.png`, `logo_comunhao.png` — só a palavra Comunhão, para a capa do Short) e fontes Inter ExtraBold/SemiBold Italic. Selos dos Shorts em `assets/selos/`: `com_quadrado.png` (quadradinho COM), `programa_[nome].png` (logos dos programas, fundo transparente) e as camadas prontas `selos_[programa].png` e `selos_so_marca.png` (1080×1920, transparentes). |
| `exemplos/` | Caso real (Danielle Nazário): `thumb_danielle.json`, a foto tratada, a thumb final e `shorts_danielle.json`. Use como modelo de configuração. Modelos aprovados dos Shorts: `exemplos/modelo_short_interno.jpg` e `exemplos/modelo_short_capa.jpg` (atenção: a palavra "linguágem" nos modelos está com acento errado; o certo é "linguagem"). |

Se os scripts não estiverem disponíveis, reproduza o mesmo resultado com Python (Pillow, numpy, rembg, faster-whisper) e ffmpeg, seguindo as especificações dos Passos 12 e 13. A thumb já publicada de outro vídeo (ex.: `thumb_comunhao_danielle.jpg` no Drive) serve de referência para amostrar cores e copiar os selos.

Configuração da thumb (exemplo real):
```json
{"linha1": "A fé me tirou\nda prostituição", "linha2": "Danielle Nazário",
 "foto": "recorte.png", "foto_h": 880, "foto_right": -190,
 "corpo1": 44, "corpo2": 24, "track": -1.6, "lh": 0.88, "gap": 0.34}
```

## Sobre a marca

A Revista Comunhão existe desde 1997 e apoia a família cristã e a Igreja no Brasil e em países de língua portuguesa. Os temas centrais são vida conjugal, educação de filhos, questões sociais, fé, Igreja e temas globais que afetam famílias e igrejas. O tom é acolhedor, sério e fundamentado — nunca sensacionalista. Pode despertar curiosidade, mas não promete o que o vídeo não entrega.

## Regra de ouro

**Nunca invente** tempos de capítulo, links, episódios do Spotify, dados, citações ou credenciais do convidado. Quando faltar a informação, deixe marcado e avise o que precisa ser preenchido.

## O que reunir antes de começar

- **Tema do vídeo** (obrigatório)
- **Convidado(s)**: nome e credencial
- **Formato**: entrevista, reflexão, estudo bíblico, reportagem, corte/Short, podcast
- **Transcrição com minutagem** — base dos capítulos, da manchete da thumb e dos Shorts. Se tiver acesso ao vídeo, busque você mesmo (ver Passo 4)
- **Playlist(s)** em que o vídeo está — base da tela final e da checagem de editoria
- **Episódio correspondente no Spotify**, se existir

Se só vier o tema, entregue assim mesmo e indique o que melhoraria com mais informação. Não trave o trabalho esperando dados.

## Passo 1 — Palavra-chave

Defina **uma palavra-chave principal**: o termo que uma pessoa comum digitaria no YouTube para achar esse conteúdo. Pense na dor ou na pergunta, não no nome do programa.

- Bom: "educação de filhos", "crise no casamento", "ansiedade e fé", "testemunho de conversão"
- Ruim: "Edição 327", "Bate-papo com Fulano", "Comunhão Entrevista"

Escolha também 2 ou 3 palavras-chave secundárias.

## Passo 2 — Títulos

Entregue **5 opções**, cada uma com um ângulo diferente, e indique a recomendada.

**Regras obrigatórias**
- Palavra-chave principal nos **primeiros 40 caracteres**
- Máximo de **70 caracteres**
- Nome do convidado só **depois** do tema, e só se ele for conhecido do público
- Nunca começar com "Comunhão Entrevista" ou nome de programa
- Sem caixa-alta no título inteiro; no máximo uma palavra em destaque
- Sem clickbait enganoso
- Português correto, com acentos

**Ângulos**: Pergunta · Promessa/benefício · Lista · Contraste/tensão · Autoridade.

Mostre a contagem de caracteres ao lado de cada opção.

**Shorts**: até 40 caracteres, palavra-chave logo no início. Shorts não entram em teste A/B, capítulos, tela final nem cards.

## Passo 3 — Par de títulos para teste A/B

O Studio tem o botão **Teste A/B** logo abaixo do campo de título. Ele mostra versões diferentes para públicos diferentes e escolhe a vencedora pelo tempo de exibição.

- **Título A** = o recomendado do Passo 2 (vai no campo principal).
- **Título B** = desafiante com **ângulo diferente** (ex.: A em promessa, B em pergunta; A com o nome do convidado, B só com o tema). Trocar uma palavra não vale.
- Os dois seguem todas as regras do Passo 2 e são **coerentes com a miniatura**, sem repetir o texto dela.
- Opcional: **Título C** se houver um terceiro ângulo forte.

| Versão | Título | Caracteres | Ângulo | Hipótese |
|---|---|---|---|---|
| A | ... | 00 | Promessa | Quem busca o tema clica pelo benefício |
| B | ... | 00 | Pergunta | A dúvida gera mais curiosidade que a promessa |

Orientações: não mexer no título durante o teste; vídeo com pouco tráfego pode terminar sem vencedor; registrar o ângulo vencedor e priorizá-lo nos próximos vídeos. O Studio roda um teste por vez (título, miniatura ou os dois juntos).

## Passo 4 — Capítulos

Capítulos dividem o vídeo em blocos com título próprio, aparecem na barra de progresso e podem aparecer na busca do Google.

**De onde vem a minutagem**
1. Transcrição enviada pela equipe, com tempos; ou
2. Studio → vídeo → **Legendas** → faixa "Português (automático)" — o texto vem com tempos; ou
3. Página pública do vídeo → descrição → **Mostrar transcrição** (ou as legendas automáticas do player).

**Como dividir**
- Leia a transcrição e marque cada **mudança de assunto** (nova pergunta do entrevistador, nova fase da história, novo tema).
- Entrevistas de 30 a 50 minutos: entre **6 e 10 capítulos**. Evite capítulos com menos de 1 minuto.
- O primeiro é sempre `00:00`. Mínimo de 3 capítulos, cada um com 10 segundos ou mais (exigência do YouTube).
- Use o tempo em que o assunto **começa**, não o meio da fala.

**Como titular cada capítulo**
- 2 a 6 palavras, dizendo o assunto do bloco — não "Parte 2" nem "Pergunta 3".
- Prefira termos de busca: "Como começou na prostituição", "O momento da conversão", "Preconceito na igreja".
- Pelo menos um capítulo deve conter a palavra-chave principal ou uma secundária.
- Último bloco: "Considerações finais", "Mensagem final" ou o assunto real do encerramento.

**Capítulos automáticos**
No Studio → Detalhes → Mostrar mais → **Capítulos automáticos**, manter **"Permitir capítulos automáticos" marcado**. Ele funciona como reserva: quando a descrição traz capítulos manuais, o YouTube usa os manuais. Se não houver minutagem real, publique sem o bloco de capítulos e deixe os automáticos agirem — nunca publique marcadores `00:00` vazios.

## Passo 5 — Spotify do episódio

A mesma entrevista costuma sair como episódio no podcast da Comunhão no Spotify (programa: https://open.spotify.com/show/49HHKf3Bn0gEkTjLGU0aOQ).

- Procure o **episódio correspondente** (busca no Spotify por nome do convidado + Comunhão) e confira que é do programa Revista Comunhão. Use o link do episódio: `https://open.spotify.com/episode/[ID]`.
- Linha na descrição: `🎧 Ouça este episódio no Spotify: [link do episódio]`
- Se o episódio ainda não existir, use o link do programa com a linha `🎧 Ouça a Comunhão no Spotify:` e avise que o link deve ser trocado quando o episódio sair.

## Passo 6 — Marcação de analíticas (UTM)

Todo link para o **portal** (comunhao.com.br) e para o **Spotify** leva parâmetros UTM, para o GA4 do portal mostrar quanta visita veio de cada vídeo.

Padrão:
```
?utm_source=youtube&utm_medium=video&utm_campaign=[slug-do-video]
```
- `slug-do-video`: palavra-chave + convidado, minúsculas, sem acento, com hífen. Ex.: `testemunho-conversao-danielle-nazario`.
- Se o link já tiver `?`, use `&` antes do primeiro UTM.
- Não colocar UTM em links de Instagram, TikTok e Facebook.
- Se houver link para matéria específica do portal sobre o mesmo tema, prefira-o à home, também com UTM.

## Passo 7 — Descrição

```
[Linha 1 — resumo com a palavra-chave principal, até 150 caracteres.]

[Parágrafo 1 — o problema ou a pergunta que o vídeo responde. 2 a 3 frases.]

[Parágrafo 2 — quem é o convidado e por que vale ouvir. 2 a 3 frases.]

📌 CAPÍTULOS
00:00 [Abertura / assunto inicial]
MM:SS [Título do capítulo]
MM:SS [Título do capítulo]
...
MM:SS Considerações finais

📖 Leia mais no portal: https://comunhao.com.br/?utm_source=youtube&utm_medium=video&utm_campaign=[slug]
🎧 Ouça este episódio no Spotify: [link do episódio]?utm_source=youtube&utm_medium=video&utm_campaign=[slug]

Siga a Revista Comunhão:
Instagram: https://instagram.com/oficialcomunhao
TikTok: https://www.tiktok.com/@revistacomunhao
Facebook: https://www.facebook.com/revistacomunhao/

Desde 1997, a Revista Comunhão apoia a família cristã e a Igreja no Brasil e em países de língua portuguesa.

#RevistaComunhão #[TemaDoVídeo] #FamíliaCristã
```

- A primeira linha aparece na busca: precisa se sustentar sozinha.
- O Instagram oficial é **@oficialcomunhao** (perfil ativo, ~20 mil seguidores). **Não use @revistacomunhao**: é um perfil vazio. O portal comunhao.com.br ainda aponta para @revistacomunhao no menu de redes; se continuar assim, inclua como pendência na mensagem ao administrador.
- Como o YouTube não deixa card apontar para o Instagram (ver Passo 10), o site e o Instagram também vão no **comentário fixado** (Passo 10.1).
- No máximo 3 hashtags.

## Passo 8 — Tags

Até **500 caracteres**. Primeiro as específicas (5 a 10: palavra-chave, secundárias, convidado, variações de busca), depois a base:
```
revista comunhão, comunhão, revista cristã, família cristã, vida cristã, fé cristã, igreja, cristianismo
```

Bancos por tema:
- Casamento: casamento cristão, vida conjugal, relacionamento a dois, crise no casamento
- Filhos: educação de filhos, criação de filhos, pais cristãos, família e fé
- Igreja: liderança cristã, pastores, missões, igreja evangélica
- Sociedade: fé e sociedade, ética cristã, cristãos na política, temas atuais
- Espiritualidade: oração, estudo bíblico, devocional, saúde emocional e fé
- Testemunho: testemunho de conversão, testemunho cristão, recomeço, fé transforma vidas

Entregue separadas por vírgula, com a contagem. No Studio, o campo Tags fica em Detalhes → rolar até o fim → **Mostrar mais**.

## Passo 9 — Tela final (multitelas)

Studio → vídeo → **Tela final**. Ela aparece nos últimos 5 a 20 segundos (o vídeo precisa ter pelo menos 25 segundos). Use o modelo **"1 vídeo, 1 playlist, 1 botão de inscrição"**, durante os últimos 20 segundos:

1. **Vídeo específico** — o **mesmo vídeo do card "Próximo vídeo"** (Passo 10): o próximo vídeo da **playlist da categoria** (Passo 11). Se ele for o último da playlist, use o vídeo mais assistido dela.
2. **Playlist** — a **playlist da categoria**, para quem quiser maratonar o tema.
3. **Inscrever-se** — botão de inscrição no canal.

Regras:
- Não usar "Vídeo mais recente" nem "Melhor para o espectador" como substituto — a categoria é o que segura o espectador.
- Os elementos ficam à esquerda e não cobrem rosto nem texto importante do encerramento; confira na prévia.
- Se o canal tiver card/elemento de **Link** liberado (ver Passo 10), o modelo passa a ser "1 vídeo, 1 link, 1 botão de inscrição", com o link para comunhao.com.br.

## Passo 10 — Cards (padrão fixo, nesta ordem)

Studio → vídeo → **Editor** → **Cards de informações**. Tipos disponíveis: **Vídeo, Playlist, Canal e Link**. A mensagem personalizada e o teaser têm **no máximo 30 caracteres**; o tempo é digitado em **MM:SS:QQ** (16:40 vira `16:40:00`). Espaçar os cards em pelo menos 3 minutos e nunca usar os primeiros 30 segundos.

| # | Papel | Tipo | Destino | Mensagem / teaser | Quando |
|---|---|---|---|---|---|
| 1 | **Acesse nosso perfil** (canal) | **Canal** | Revista Comunhão (@revistacomunhaooficial) — abre a página do canal com o botão Inscrever-se | Siga o canal da Comunhão / Acesse nosso perfil | Logo após o 1º momento forte (25%–40% do vídeo) |
| 2 | **Acesse nosso site** | **Link** | comunhao.com.br (matéria do mesmo tema, com UTM) | Leia a matéria completa / Acesse comunhao.com.br | Perto da metade, quando o assunto da matéria estiver em pauta |
| 3 | **Playlist da categoria** | **Playlist** | Playlist temática (Passo 11) | Mais sobre [categoria] / Playlist [nome] | Entre o card 2 e o fim |
| 4 | **Próximo vídeo** | **Vídeo** | Próximo vídeo da playlist da categoria | Assista ao próximo / Próxima: [tema curto] | No final, logo após a mensagem final e antes da tela final |

**Limites do YouTube (não contornar):**
- **Card de Link (site)** só funciona para canais no **Programa de Parcerias do YouTube** e para **sites associados ao canal** (Studio → Configurações → Canal → Recursos avançados → Site associado). Se, ao escolher "Link", o Studio não abrir o campo de URL ou recusar o endereço, o canal ainda não está liberado: **pule o card 2**, registre a pendência ("associar comunhao.com.br ao canal / habilitar cards de link") na mensagem ao administrador e mantenha o site no comentário fixado e na descrição.
- **Instagram não pode ser destino de card** nem de tela final — o YouTube não permite redes sociais nesses elementos. Nunca escreva "Siga nosso Instagram" no teaser de um card que leva a outro lugar (é enganoso). O convite ao Instagram vai no **comentário fixado** (10.1), na descrição e nos links do banner do canal.
- Card 1 com o próprio canal funciona (testado). Se um dia o Studio recusar, use Playlist → HOME COMUNHÃO com os mesmos textos.
- Se a equipe já tiver ajustado tempos ou textos dos cards, **não sobrescreva**: compare com o padrão e só complete o que falta.

**Complemento (configuração única do canal):** Studio → Personalização → **Marca d'água do vídeo** (botão de inscrição em todos os vídeos) e **links no banner do canal** com site e Instagram @oficialcomunhao. Se ainda não estiverem ativos, inclua na mensagem ao administrador.

### 10.1 — Comentário fixado (site + Instagram)

Logo após publicar, comente no vídeo **como Revista Comunhão** e **fixe** o comentário. Modelo:
```
📖 Leia a matéria completa no portal: https://comunhao.com.br/[materia]?utm_source=youtube&utm_medium=comentario&utm_campaign=[slug]
📸 Curta e siga nosso Instagram oficial: https://instagram.com/oficialcomunhao
🔔 Inscreva-se no canal e ative o sininho!
```
Como fazer: página pública do vídeo → pause o player → role até os comentários e **espere carregar** (alguns segundos) → "Adicione um comentário…" → colar o texto → **Comentar** → ⋮ do comentário → **Fixar no topo** → confirmar. Confira se aparece "Fixado por @revistacomunhaooficial".

## Passo 11 — Playlist por categoria (checagem obrigatória)

Todo vídeo precisa estar em **duas** playlists: a do **formato** (ex.: Comunhão Entrevista) e a da **categoria temática**, usando só playlists públicas que já existem no canal (Studio → Detalhes → Playlists). A playlist da categoria alimenta os cards 3 e 4 e a tela final.

| Assunto do vídeo | Playlist da categoria | Editoria no portal |
|---|---|---|
| Casamento, filhos, família, espiritualidade no dia a dia | Comunhão Vida e Família | /categoria/vida-e-familia/ |
| Igreja, liderança, pastores, ministério, missões, fé e sociedade/política | Comunhão Igreja | /categoria/igreja/ |
| Notícias e factuais | Comunhão Notícias | /categoria/noticias/ |
| Debates com mais de um convidado | Comunhão Debate | — |
| Testemunhos de conversão e de vida | Entrevistas e testemunhos | /categoria/colunas/testemunho/ |
| Música e artistas gospel | A Música do Dia | /categoria/mercado-gospel-cristao/ |
| Devocionais | Devocional | /categoria/multimidia/devocional/ |
| Reportagens | Matérias e Reportagens | — |
| Viagens e roteiros | Comunhão Na Estrada | /categoria/na-estrada/ |

Playlists de formato: Comunhão Entrevista e HOME COMUNHÃO (complementares, não substituem a de categoria). Não use playlists privadas, não listadas ou de temporadas antigas ("Revista Comunhão" do podcast é privada; "Café da Comunhão" é não listada; "Testemunho de fé" está vazia e fora da página do canal).

- **Se a playlist da categoria não estiver marcada, não marque por conta própria:** registre como pendência e prepare a **mensagem ao administrador** (destinatários: edineim@nxte.net, audiovisual@nxte.com.br, esdrase@nxte.net), relacionando todas as pendências do processo. Mostre a mensagem e só envie com aprovação explícita.

Modelo da mensagem:
```
Assunto: Pendências de publicação — [título do vídeo]

Olá, equipe,
Na revisão do vídeo "[título]" ([link]) ficaram estas pendências:
1. Playlist: o vídeo não está em "[playlist da categoria]".
2. [outra pendência]
Podem ajustar até [prazo]? Obrigado!
```

## Passo 12 — Thumb (capa) no template Comunhão Entrevista

A thumb é uma **capa de revista**, não uma legenda. Ela vende a história em dois segundos, numa tela de celular. Pense como editor de capa: uma manchete forte, um rosto bonito e bem tratado olhando para quem rola o feed, e nada mais competindo. Por padrão, a thumb tem **duas camadas de texto: manchete e nome**. A linha de apoio é **opcional** (ver 12.3).

### 12.1 — A manchete (linha 1)

O título da thumb é uma **manchete planejada**, escrita para a capa — não precisa ser uma frase dita pelo convidado. Ela tem de ser **muito boa**: é o que decide o clique.

- **Máximo de 38 caracteres**, em **2 linhas** (padrão) ou 3 linhas, conforme a avaliação (12.6).
- Nasce da **virada da história**, do conflito central ou da promessa do vídeo. Pergunte: qual é o "antes e depois"? Qual é a frase que a pessoa contaria a um amigo depois de assistir?
- Em testemunhos, prefira a **primeira pessoa, afirmativa e direta**: soa como a voz do convidado e cria identificação imediata. Ex.: "A fé me tirou da prostituição" — sem rodeios, sem "Como" quando a afirmação é mais forte.
- Palavras concretas e verbos fortes; corte artigos e adjetivos vazios.
- Fiel ao conteúdo: a manchete resume o que o vídeo entrega, sem exagero nem promessa falsa.
- Diferente do título do YouTube: os dois se completam (o título traz a palavra-chave de busca; a thumb traz a emoção).
- Quebre as linhas por sentido, com as linhas de largura parecida; evite uma linha curta isolada ("A fé" sozinho em cima enfraquece a capa). Em 3 linhas, prefira quebras como "A Bíblia / diz em quem / votar?".

**Fórmulas que funcionam** (escolha a que a história pede):
| Fórmula | Exemplo |
|---|---|
| Afirmação em 1ª pessoa (padrão para testemunhos) | "A fé me tirou / da prostituição" |
| Antes → depois | "Da prostituição / para Jesus" |
| A virada | "Deus fechou / todas as portas" |
| A pergunta que dói | "A Bíblia / diz em quem / votar?" |
| O contraste | "Famosa na noite, / livre em Cristo" |
| A revelação | "Seu candidato / não é Deus" |
| A frase do convidado | “Deus me libertou” (só quando a fala for mais forte que qualquer manchete; fiel à transcrição) |

**Quando o nome vai em destaque:** se o convidado é conhecido do público (pastor famoso, artista, autoridade), o nome pode ser a manchete e a linha 2 vira o gancho. Caso contrário, a manchete vem primeiro e o **nome vai na linha 2**.

Entregue sempre **duas manchetes com fórmulas diferentes** (A = recomendada, B = alternativa), justificando a escolha em uma frase — servem para teste A/B de miniatura.

### 12.2 — Linha 2: o nome
- Nome do convidado (ou o gancho, se o nome for a manchete).

### 12.3 — Linha 3 (opcional): a linha de apoio
- **Por padrão, não use.** Só entra se o usuário pedir ou se a avaliação (12.6) mostrar que ela acrescenta sem pesar a capa.
- Quando usada: frase curta que reforça a história de transformação, sem repetir a manchete (ex.: "A transformação de vida da Dani"), até ~32 caracteres, inteira dentro da faixa.
- Créditos, cargos e informações técnicas nunca entram na thumb: vão na descrição.

### 12.4 — Tipografia e diagramação: Inter ITÁLICO, grande, letras coladas, bloco centralizado
| Linha | Fonte | Corpo | Entreletras (tracking) |
|---|---|---|---|
| 1 — manchete | Inter ExtraBold Italic (800) | **mínimo 38; padrão 44** | **apertado: −1,6** (letras quase coladas) |
| 2 — nome | Inter ExtraBold Italic (800) | **22 a 24** (padrão 24) | **apertado: −1,6** |
| 3 — apoio (opcional) | Inter SemiBold Italic (600) | 13 a 14 | −0,6 |

- **Sempre itálico, nunca reto.** As letras ficam **juntas, quase encostando** — é o entreletras que dá peso de capa.
- O corpo **38 é piso, não teto.** Nunca reduza a manchete abaixo de 38. Se a linha não couber, afaste a foto do convidado para a direita ou reescreva a manchete.
- **Entrelinha da manchete ~0,88 do corpo**: justa, mas sem que descendentes e acentos de uma linha encostem na linha de baixo. Espaço entre manchete e nome ~0,34 do corpo da manchete.
- **Bloco centralizado na faixa amarela:** o conjunto manchete + nome (+ apoio, se houver) fica **equilibrado no meio da faixa**, com a mesma folga em cima e embaixo. Nada encosta nas bordas da faixa, nada sai dela. Centro vertical da faixa na margem esquerda: y≈503 px.
- Na arte 1600×900, 1 unidade ≈ 3,05 px (38 → 116 px; 44 → 134 px; 24 → 73 px; entreletras −1,6 → −4,9 px). Largura máxima da manchete: ~1.000 px.
- Cor creme (#FFF4DC), sombra suave laranja-escura, texto inclinado junto com a faixa (−4,95°), alinhado à esquerda em x≈70 px.

### 12.5 — Base e imagem
**Base: o template oficial.** Use a arte do template oficial como base (1600×900). Nunca redesenhe fundo, faixa ou selos. Se o arquivo não estiver disponível, use uma thumb já publicada no template (ex.: `thumb_comunhao_danielle.jpg` no Drive): copie dela os selos e amostre as cores. Remova só o texto e a pessoa de exemplo e reconstitua a faixa e o fundo com as cores amostradas do próprio template (faixa amarelo #FBB800 → laranja/vermelho; fundo vermelho escuro com vinheta e retícula). Selo **Comunhão ENTREVISTA** (canto superior esquerdo) e **Comunhão ▶ play** (canto inferior esquerdo) ficam intactos.

**Imagem do convidado — tratamento obrigatório, nesta ordem:**
1. **Escolha do quadro:** percorra o vídeo e teste vários momentos (pause e capture em tela cheia, na maior resolução). A imagem tem de ser **focada** (nítida, sem borrão de movimento) e ter **boa expressão facial e boa comunicação**: olhos abertos, rosto frontal, olhando para a câmera, boca fechada ou em fim de frase. **Nunca** careta nem "caras e bocas": nada de boca aberta no meio da palavra, olhos semicerrados ou fechados, mão no rosto, testa franzida ou rosto inclinado. **Tom da foto conforme a pauta:** assunto sério (luto, perseguição, doença, crise, política, finanças) pede **foto sóbria**, com expressão serena e sem sorriso aberto; sorriso aberto só em pauta leve (louvor, testemunho de vitória, celebração). Regras do Mário Fernando, 18/11/2026. Capture um quadro a cada 1 a 2 segundos nos trechos em que o convidado está de frente, compare os candidatos lado a lado e descarte os borrados. Antes de capturar quadros, procure no **NX Fotos** as fotos de estúdio da gravação (busca pelo nome do convidado e do programa; costumam estar lá em alta, com crédito do fotógrafo e direito de uso da casa). Foto de estúdio (inclusive na miniatura antiga do vídeo) ou da matéria da revista tem preferência sobre o quadro do vídeo, desde que passe pelos mesmos critérios (foco, expressão, tom).
2. **Restauração do rosto com IA:** passe o quadro por um modelo de restauração facial (ex.: GFPGAN v1.4, ampliação 2×, intensidade ~0,6). Ele reduz manchas, ruído de webcam e compressão, e deixa olhos e boca mais nítidos. Regra: **embelezar sem descaracterizar** — o convidado tem de continuar reconhecível; nada de mudar formato do rosto, cor de pele, idade aparente ou traços. Se o resultado parecer artificial, reduza a intensidade (0,4–0,5). Foto de estúdio profissional dispensa esta etapa. Compare antes/depois lado a lado antes de seguir.
3. **Recorte de qualidade:** remova o fundo com modelo de segmentação (ex.: rembg isnet-general-use) **com refino de bordas (alpha matting)**, para preservar os fios de cabelo soltos em vez de cortá-los reto. Limpe restos de cenário (cantos, móveis), esfume a borda onde o corpo encosta no limite do quadro e confira o recorte sobre um fundo de cor chapada antes de compor.
4. **Tratamento de cor:** foto de estúdio ou da revista que já passou pela skill `tratamento-fotos-next` (confira com `python3 tratar_foto_next.py --verificar foto.jpg`, que acha também a marca invisível) ou que o fotógrafo já tratou no Lightroom ou no Photoshop não recebe contraste, saturação e brilho de novo: só nitidez leve e o tom levemente aquecido da faixa (decisão do Mário Fernando de 25/11/2026). Quadro do vídeo ou foto crua: +10% de contraste, +8% de saturação, +5% de brilho, nitidez leve (unsharp mask) e tom levemente aquecido para conversar com o laranja da faixa.
5. **Integração:** luz de recorte (rim light) laranja na borda, brilho laranja suave atrás do convidado e escurecimento leve na base para fundir com o fundo.
6. **Posição:** à direita, ancorado na base, rosto no terço superior, altura ~860–880 px. O rosto nunca fica atrás do texto; se a manchete precisar de espaço, a foto vai para a direita.

### 12.6 — Avaliação obrigatória: gerar, comparar, escolher

Nunca entregue a primeira versão. Para cada thumb:

1. **Gere ao menos duas composições** da mesma manchete (ex.: 2 linhas no corpo 44 × 3 linhas com corpo maior; com e sem linha de apoio, quando ela for cogitada). Quando houver duas manchetes (A e B), aplique a avaliação a cada uma.
2. **Olhe as versões lado a lado e reduzidas a 320×180** (tamanho real no celular).
3. **Dê nota de 1 a 5** em cada critério:

| Critério | Pergunta |
|---|---|
| Legibilidade no celular | Em 320×180, a manchete se lê sem esforço? |
| Impacto | A manchete é o primeiro elemento que o olho pega? |
| Equilíbrio | O bloco de texto está centralizado na faixa, com linhas de largura parecida e sem linhas encostando? |
| Hierarquia | Manchete → nome (→ apoio) ficam claramente em pesos diferentes? |
| Rosto | O rosto está livre do texto, nítido, bem tratado e reconhecível? |
| Fidelidade | A manchete corresponde ao que o vídeo entrega? |

4. **Escolha a versão com maior soma** e, se algum critério ficou abaixo de 4, corrija e reavalie (reposicionar o bloco, ajustar entrelinha, mover a foto, refazer o tratamento, reescrever a manchete).
5. Na entrega, mostre a versão escolhida e diga **em uma frase por que ela venceu** (ex.: "2 linhas no 44 ficou mais equilibrada que 3 linhas, que deixava 'A fé' isolado").

### 12.7 — Conferência final
- Manchete com corpo ≥ 38 e nome entre 22 e 24 — confira o corpo **final** renderizado, não só o pedido.
- Bloco de texto centralizado na faixa; nada encosta nos selos, no rosto nem nas bordas da faixa.
- Rosto tratado e reconhecível; recorte sem restos de fundo.
- Exportar JPG 1600×900 com menos de 2 MB.
- **Publicar no Studio** (Detalhes → Miniatura → Enviar arquivo → Salvar) e conferir a miniatura pública (`i.ytimg.com/vi/[ID]/hqdefault.jpg`).

## Passo 13 — Shorts (mínimo 3, máximo 5 por entrevista) — com capa

1. Leia a transcrição inteira e escolha de **3 a 5 trechos** que se sustentam sozinhos: começo com gancho, uma ideia completa, final que fecha.
2. Duração ideal de **30 a 60 segundos** (máximo 90). Corte no início e no fim de frases completas.
3. Evite trechos com detalhes sexuais explícitos, uso de drogas descrito em detalhe, menção a menores, nomes de terceiros, candidatos/partidos citados nominalmente ou falas fora de contexto. Prefira virada de vida, ensino bíblico, frase de impacto, conselho final.
4. Para cada Short: tempos, duração, título (até 40 caracteres, palavra-chave no início, terminando em #Shorts), **título da capa do Short (até 30 caracteres, contando espaços, em 2 linhas), escrito como chamada para o público: pergunta direta ou convite, fiel ao que o trecho entrega, nunca só o tema descrito**, o **nome do convidado** (1 linha) e descrição neste modelo:
   ```
   [1–2 frases com a palavra-chave e o nome do convidado]

   ▶️ Entrevista completa: https://www.youtube.com/watch?v=[ID do vídeo completo]
   📸 Instagram oficial: https://instagram.com/oficialcomunhao
   🌐 https://comunhao.com.br/?utm_source=youtube&utm_medium=shorts&utm_campaign=[slug]

   #[Tema] #[Tema2] #RevistaComunhão
   ```
5. **Arquivo original — download liberado, sem pergunta:** Studio → vídeo → ⋮ (Opções, ao lado de Salvar) → **Baixar**. **Não pergunte "posso baixar?"**: o download do original do próprio canal já está autorizado (ver "Download liberado", na Execução completa). Avise em uma linha o que está sendo baixado (nome do arquivo, origem e tamanho) e siga. O arquivo vai para **Downloads** do computador. Peça acesso à pasta Downloads uma vez. Se o envio direto do arquivo inteiro para o ambiente de trabalho for recusado (arquivo grande ou "hardlinked"), **corte os trechos brutos no próprio computador** com ffmpeg (`-ss início -t duração -c copy`, com 1 s de folga de cada lado) e traga só os trechos.
6. **Tempo exato por palavra:** transcreva cada trecho com faster-whisper (modelo `small`, `language='pt'`, `word_timestamps=True`). Use os tempos das palavras para cortar no começo e no fim da frase e para as legendas. (Alternativa: `.srt` do Studio → Legendas → ⋮ → Baixar, com `cortar_shorts.py`.)
7. **Montagem 1080×1920 (30 fps, H.264 + AAC) no corte limpo — o mesmo padrão dos Reels e dos Shorts da ES Brasil (desde 18/11/2026, decisão do Mário Fernando):**
   - **Sem moldura:** nada de faixa laranja em cima nem rodapé vermelho com o logo play. O vídeo ocupa a tela inteira; por cima dele vão só os selos e a legenda. Título e nome do convidado ficam na capa do Short (item 8), no título e na descrição.
   - **Selos no alto, do começo ao fim do Short (estrutura casa, produto e programa):**
     - Short de programa (Comunhão Entrevista, Na Estrada, O Pastor Responde, Fim de Papo, Persona, Texto & Contexto e outros com logo próprio): **logo do programa no canto esquerdo** e **quadradinho da marca (COM) no canto direito**.
     - Short sem programa: **só o quadradinho COM, no canto direito**.
     - Medidas iguais às da ES Brasil: os dois com 120 px de altura, topo em y=220, a 48 px das bordas laterais, sombra leve; o quadradinho com cantos levemente arredondados (raio 14 px). Se um selo encostar no rosto, ajuste o `centro_x` ou reduza os dois para 100 px; nunca tire um só.
     - Arquivos oficiais, nunca redesenhados: `assets/selos/com_quadrado.png` (o mesmo selo COM das artes da @oficialcomunhao) e `assets/selos/programa_[nome].png`; o do Comunhão Entrevista é o `logo_entrevista.png`. Monte uma vez por programa a camada `selos_[programa].png` (1080×1920 transparente, com os dois selos e a sombra) e reutilize. Programa sem logo oficial na pasta: use só o quadradinho e registre a pendência na mensagem ao administrador.
   - **Enquadramento:** corte vertical 9:16 na altura inteira do original (largura = altura × 9/16), centrado no rosto de quem fala (`centro_x`, de 0 a 1), escalado para 1080×1920 com lanczos. Em entrevistas com dois enquadramentos, o corte acompanha quem está falando. Monte sempre a partir do original baixado pelo Studio, na maior resolução disponível.
   - **Legendas queimadas:** Inter ExtraBold Italic, creme (#FFF6D8) com contorno preto, blocos de até 4 palavras, centralizadas, com a base em y≈1450. A trava do texto vale aqui também: bloco que passe de 840 px (1080 − 2 × 120) quebra em duas linhas pelo próprio .ass (WrapStyle 0, o padrão), nunca em três e nunca para fora da tela; se fosse quebrar em três, divida o bloco. Deixe livres as áreas que o YouTube e o Instagram cobrem: 420 px de baixo, 220 px de cima e 120 px de cada lado.
   - Se a tarja com nome/cargo do vídeo original aparecer cortada no enquadramento vertical, **desfoque a tarja** no intervalo em que ela aparece. As marcas d'água dos cantos do original normalmente ficam fora do corte; se um pedaço entrar, ajuste o `centro_x`.
   - Fade de áudio de 0,15 s na entrada e 0,3 s na saída.
   - Como fazer (ffmpeg): gere as legendas do trecho em `.ass` (tempos por palavra do item 6) com `PlayResX: 1080`, `PlayResY: 1920` e este estilo:
     ```
     Style: Legenda,Inter ExtraBold,96,&H00D8F6FF,&H00D8F6FF,&H00000000,&H64000000,0,-1,0,0,100,100,0,0,1,6,2,2,120,120,470,1
     ```
     e monte o Short com a camada de selos (CX = `centro_x`; DURACAO = FIM − INICIO, em segundos; SELOS = `selos_[programa].png` ou `selos_so_marca.png`):
     ```
     ffmpeg -ss INICIO -to FIM -i original.mp4 -i SELOS.png \
       -filter_complex "[0:v]crop=w='ih*9/16':h=ih:x='min(max(iw*CX-ih*9/32,0),iw-ih*9/16)':y=0,scale=1080:1920:flags=lanczos,setsar=1[v];[v][1:v]overlay=0:0,subtitles=legendas.ass:fontsdir=assets/fonts[out]" \
       -map "[out]" -map 0:a \
       -af "afade=t=in:d=0.15,afade=t=out:st=DURACAO-0.3:d=0.3" \
       -r 30 -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart short_01.mp4
     ```
     Comando e estilo testados em 18/11/2026 (o `fontsdir` aponta para as fontes do kit). O `cortar_shorts.py` aplica a moldura antiga: não use para montar.
   - **Um arquivo só para todas as redes:** o Short limpo é o mesmo que segue para Instagram, TikTok e Facebook (exportação da skill `youtube-lote-noturno-next`), sem versão separada.
8. **Capa de cada Short (1080×1920), modelo foto cheia, o mesmo da ES Brasil (aprovado pelo Mário Fernando em 18/11/2026):** a capa leva título, nome e marca, já que o vídeo sai limpo, e serve também de capa no Reels e no TikTok. O template vermelho com faixa laranja e logo play (`exemplos/modelo_short_capa.jpg`) saiu de uso nos Shorts. Tudo o que importa fica no miolo 3:4 que a grade do Instagram mostra (y 240 a 1680).
   - Foto do convidado (escolhida pelos mesmos critérios da capa do vídeo, em "Escolha do quadro": focada, boa expressão e boa comunicação, nunca careta nem "caras e bocas", sóbria quando a pauta for séria, sem tarja; a foto aprovada para a capa do vídeo serve também para os Shorts; enquadre com pouco teto: recortada (rembg isnet-general-use) e assentada sobre o azul #00427B, com o topo da cabeça em y≈262, logo abaixo da linha dos selos, e rosto grande e centrado (x=540); Short sem convidado usa a foto do assunto em tela cheia; pode ser tratada com `tratar_foto.py`). **A foto tem de ser do próprio convidado do Short.**
   - **Véu só na base:** degradê de 760 px de altura, do transparente a 85% do azul-marinho (rgb 0, 25, 60) no pé da tela, para ler o texto. Nunca cobre o rosto nem apaga a foto.
   - **Selos no alto (casa, produto e programa):** logo do programa à esquerda (Comunhão Entrevista: `logo_entrevista.png`) e quadradinho COM à direita (`assets/selos/com_quadrado.png`), os dois com 132 px de altura, topo em y=272, a 56 px das bordas, sombra leve, cantos do quadradinho com raio de 16 px. Produto sem programa: só o quadradinho. Sempre os arquivos oficiais, nunca redesenhados.
   - **Bloco de texto**, alinhado à esquerda, a 96 px de cada lateral, com a base em y=1652: filete de 96×10 px amarelo-ouro (#FFC220), o **mesmo título** do Short (item 4: até 30 caracteres em 2 linhas), o nome (Inter Bold, 48 px, branco) e o cargo ou a linha de apoio (Inter Regular, 36 px, creme #FFF6D8). Espaço de 28 px entre filete, título e nome.
   - **Título:** Inter ExtraBold, sem itálico, em caixa normal, entreletras −2%, entrelinha 1,08, sombra leve (0 2 16 px, azul-marinho a 55%). Escrito como chamada, nunca rótulo.
   - **Trava do texto (nada cortado, nada espremido):** meça cada linha com a fonte real (Pillow, `ImageFont.truetype("Inter-ExtraBold.otf", corpo).getlength(linha)`, descontando 2% do corpo por letra pelo entreletras; a fonte do sistema fica em `/usr/share/fonts/opentype/inter/`, e se faltar instale o pacote `fonts-inter`) e use o maior corpo, entre 56 e 92 px, em que a linha mais longa × 1,08 caiba em 888 px (1080 − 2 × 96). Os 8% de folga cobrem a diferença entre a medida e a renderização. Nunca encolha a margem, nunca deixe o texto passar da borda e nunca abra uma 3ª linha: se não couber em 56 px, reescreva o título mais curto. A mesma trava vale para nome e cargo (corpo mínimo de 30 px). Depois de gerar, confira a imagem: o último caractere de cada linha, inclusive "?" e "!", aparece inteiro, com sobra até a margem.
   - Monte em Pillow com essas medidas (o modo `capa` do `gerar_visual_short.py` gera o template antigo: não use). Gere todas as capas e confira lado a lado, no tamanho real e reduzidas a 360×640; revise a acentuação do título antes de exportar. JPG com menos de 2 MB para o Studio.
9. **Publicar (sem parar para perguntar)** — passo a passo testado:
   - **Arquivo ≤ 10 MB:** o envio pelo navegador aceita no máximo 10 MB por arquivo. Recomprima cada Short em 1080×1920 com H.264 em **duas passagens** e taxa-alvo `9,2 MB × 8 ÷ duração − 130 kbps` (áudio AAC 128k). Guarde a versão cheia; suba a comprimida.
   - **Caminho do arquivo:** o envio só aceita arquivos de pasta conectada **trazidos para o ambiente de trabalho** (`/mnt/user-data/uploads/...`). Grave os comprimidos em `Downloads/shorts_[convidado]/envio/` no computador e traga-os (stage) antes de enviar. Arquivos só em `/mnt/user-data/outputs` ou com caminho do Mac são recusados.
   - Studio → `.../videos/upload?d=ud` → localizar o `input type=file` e enviar o arquivo (nunca clicar no botão "Selecionar arquivos").
   - **Título e descrição:** o Studio preenche os padrões do canal alguns segundos depois de abrir a janela e sobrescreve o que foi digitado antes. Espere ~6 s, **clique de verdade no campo Título**, e só então substitua o conteúdo dos dois campos (selecionar o conteúdo do campo e inserir o texto). Releia os dois campos antes de avançar.
   - **Capa:** envie o JPG no `input type=file` da seção Miniatura.
   - Público: "Não é conteúdo para crianças" → Avançar ×3 → **Privado** → Salvar.
   - **Vídeo relacionado** não aparece na janela de envio: depois de salvar, abra a página de edição de cada Short → campo **Vídeo relacionado** → buscar colando o **link** do vídeo completo (buscar pelo título novo costuma não achar) → escolher → Salvar. A janela de escolha às vezes abre duas vezes; digite na que está visível.
   - **Conferência:** Conteúdo → aba Shorts. Todos devem estar "Privado" (se algum ficar "Rascunho", abra "Editar rascunho" e conclua). Se a miniatura de algum aparecer em branco, reenvie a capa na página de edição do Short e salve.
   - Tornar público só com aprovação.
10. Salve os Shorts e as capas também em `Downloads/shorts_[convidado]/` no computador.

## Formato da entrega

Em blocos fáceis de copiar, nesta ordem:

1. Palavra-chave principal e secundárias
2. 5 títulos (com caracteres) + recomendado
3. Teste A/B: tabela A/B (e C)
4. Capítulos: lista com tempos reais e títulos (ou aviso de que não há minutagem)
5. Descrição completa, já com capítulos, Spotify do episódio e UTMs
6. Tags + contagem
7. Tela final: vídeo sugerido, playlist, inscrição, tempo de início
8. Cards: tabela no padrão do Passo 10 (perfil/canal, site, playlist da categoria, próximo vídeo) + comentário fixado com site e Instagram
9. Playlists: marcadas x corretas (formato + categoria), pendências e mensagem ao administrador (se houver)
10. Thumb: versão escolhida após a avaliação (12.6), com a fórmula da manchete e a frase que explica por que venceu
11. Shorts: tabela com 3 a 5 recortes (tempos, título, gancho) + capas
12. Checklist de publicação:
    - Palavra-chave no título, na 1ª linha da descrição, em um capítulo e nas tags
    - Teste A/B configurado
    - Capítulos com tempos reais e "Permitir capítulos automáticos" marcado
    - Links do portal e do Spotify com UTM
    - Link do episódio no Spotify (ou programa, com aviso)
    - Vídeo na playlist de formato e na da categoria (ou pendência ao administrador)
    - Thumb sobre a arte do template: manchete planejada (≤ 38 caracteres, corpo ≥ 38), nome em 22–24, linha de apoio só se pedida, Inter itálico com letras coladas, bloco centralizado na faixa, foto tratada e bem recortada, versão escolhida por avaliação
    - Capa publicada no Studio
    - Original baixado pelo Studio (download liberado) e trechos cortados
    - 3 a 5 Shorts no corte limpo (vídeo em tela cheia 1080×1920, sem faixa nem rodapé; no alto, logo do programa à esquerda e quadradinho COM à direita, ou só o quadradinho quando não há programa; legenda dentro da área segura), com capa no modelo foto cheia (selos no alto, título até 30 caracteres em 2 linhas com a trava do texto, nada cortado, e nome), publicados como privados, com vídeo relacionado
    - Tela final com o próximo vídeo da playlist da categoria + essa playlist + inscrição
    - Cards: perfil (canal), site (se liberado), playlist da categoria, próximo vídeo
    - Comentário fixado com site e Instagram @oficialcomunhao

## Aplicando no Studio

Na execução completa, salve direto (ver "Execução completa"); em pedidos avulsos, mostre o pacote antes de salvar. Depois de salvar, recarregar a página e conferir título, descrição, tags, tela final e cards (os cards podem levar alguns minutos para aparecer na página pública).

**Notas práticas (aprendidas na execução):**
- Título e descrição são campos editáveis do tipo `#textbox`. Selecione todo o conteúdo e substitua de uma vez; "Ctrl+A + digitar" pode inserir o texto no meio do antigo. Se isso acontecer, use **Desfazer alterações** e refaça.
- Depois de clicar em **Salvar**, espere alguns segundos antes de recarregar — recarregar cedo demais descarta a alteração.
- Tags ficam em **Mostrar mais** → Tags. O botão "Remover tudo" limpa as antigas.
- Card: tempo em `MM:SS:QQ` e mensagem com até 30 caracteres (ver Passo 10).
- **Teste A/B:** o Studio roda **um teste por vez** por vídeo. Com teste de título em andamento, a capa pode ser trocada normalmente (vale para todas as variantes); um teste de **miniatura** só começa depois que o de título terminar.
- **Download do original (liberado):** ⋮ (Opções, ao lado de Salvar) → Baixar, sem pedir confirmação. Se o primeiro clique só fechar o menu, abra o menu de novo e clique em Baixar; confira em Downloads se surgiu o `.crdownload` e espere ele virar `.mp4` antes de cortar.
- **Transcrição com minutagem:** se o painel de transcrição não abrir, ligue as legendas no player; a requisição de legenda (`timedtext`) traz o texto com tempos.

## Execução completa ("rode a skill neste vídeo") — ponta a ponta, sem paradas

Pedir para rodar a skill num vídeo **é a autorização** para fazer, sem parar para perguntar a cada etapa: salvar título/descrição/tags, configurar teste A/B, cards, tela final e comentário fixado, **gerar e publicar a capa**, **baixar o arquivo original pelo Studio**, cortar os Shorts, gerar as capas dos Shorts e **subir os Shorts como privados**. Ordem:

1. Leitura do vídeo (Studio, transcrição, playlists, Spotify, matéria no portal).
2. Passos 1 a 8 → salvar no Studio → teste A/B de título.
3. Cards (Passo 10), tela final (Passo 9) e comentário fixado (10.1).
4. Capa: tratar foto, gerar no mínimo 2 versões, avaliar (12.6) → **publicar a escolhida no Studio** (Miniatura → Enviar arquivo). Teste A/B de título em andamento não impede a troca: a capa vale para todas as variantes.
5. Baixar o original (download liberado, sem pergunta) → Shorts + capas (Passo 13) → subir como privados → vídeo relacionado em cada um.
6. Conferência final na página pública (título, capa, cards, tela final, comentário fixado, Shorts privados) e relatório curto: o que foi feito, o que ficou bloqueado e por quê.

### Download liberado (autorização permanente do Mário Fernando)

O responsável pelo canal já autorizou, de forma permanente, os downloads de que esta skill precisa. Ao rodar a skill, **não pare para pedir permissão de download** nem ofereça opções ("baixar pelo Studio ou você me envia?"): faça o download, informe em uma linha o nome do arquivo, a origem e o tamanho, e continue o processo até os Shorts ficarem prontos.

Está liberado:
- o **arquivo original do vídeo** pelo YouTube Studio do canal Revista Comunhão (⋮ → Baixar);
- as **legendas/transcrição** (`.srt`) do mesmo vídeo no Studio;
- a **miniatura atual** do vídeo e a **thumb de referência do template** no Drive da equipe;
- o uso da pasta **Downloads** do computador para receber o original e guardar os Shorts e as capas (pedir o acesso à pasta uma vez, se ainda não estiver conectada).

Não está liberado (continua pedindo confirmação): arquivos de outros canais, de outros sites ou de links que apareçam em páginas, e-mails, comentários ou descrições.

Se o download falhar (menu fecha, arquivo não aparece em Downloads, computador fora do ar), tente mais uma vez, siga com as etapas que não dependem dele e relate no fim o que faltou — não fique parado esperando resposta.

**Continua exigindo um "sim" explícito:** tornar Shorts ou vídeos **públicos**, **enviar mensagens/e-mails** (inclusive a de pendências), **excluir** qualquer coisa e marcar playlist que não seja a da regra. Se algo não puder ser feito (ex.: card de link não liberado), siga com o resto e liste a pendência no relatório.

## Revisando vídeos antigos

Aponte em uma linha o que está fraco (ex.: "palavra-chave só no fim", "começa com Comunhão Entrevista", "tags genéricas", "sem capítulos", "sem tela final", "sem os cards padrão", "sem comentário fixado", "fora da playlist da categoria") e entregue o pacote completo novo.