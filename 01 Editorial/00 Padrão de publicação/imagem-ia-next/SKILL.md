---
name: "imagem-ia-next"
description: "Apoio da padrao-publicacao-next (9.1 e 9.2): imagem por IA na Krea e legenda-fato. Carregar só quando nenhuma foto real com direito de uso servir para a matéria."
---

# Imagem por IA — apoio do padrão Next

**Grafia da marca** (decisão do Mário Fernando de 1º/12/2026, Manual de Redação da Next): a marca se escreve **DataFé**. Onde esta skill ainda escreve "Datafé", vale a grafia nova.

Estas são as seções 9.1 e 9.2 da skill `padrao-publicacao-next`, separadas em 17/11/2026 para economizar o plano (decisão do Mário Fernando): só são carregadas quando nenhuma foto real com direito de uso serviu, depois de seguir a ordem de busca e a conferência das seções 9 e 9.3 do padrão. Valem para todas as rotinas, como se estivessem no padrão.

### 9.1 Imagem por IA (último recurso; autorizada em 26/10/2026 para todas as rotinas; reforçada em 01/12/2026)

**Por que foi reforçada (01/12/2026, pedido do Mário Fernando).** A capa da matéria do DataFé de 30/11 saiu com imagem de IA defeituosa: uma sombra de gente no asfalto sem ninguém que a projetasse, rostos nítidos de gente que "não existia", livros flutuando e uma casa torta. Nada disso aparecia na miniatura; só aparecia ampliado. Imagem de IA com defeito é pior do que capa simples. Por isso a conferência ampliada abaixo é obrigatória e cena com gente deixou de ser permitida.

Só quando nenhuma foto real com direito de uso servir (uma foto real simples, sem gente em destaque, vale mais do que uma imagem de IA mediana):

- Krea: `mcp__Krea_AI__generate_image` (carregue com ToolSearch), modelo `krea/krea-2/large`, `aspect_ratio` 16:9, `resolution` 1K, `sync` = true.
- **Cena sem nenhuma pessoa.** Objeto, paisagem, vista aérea, interior vazio, natureza-morta, textura, luz. Nada de gente, nem de costas, nem em silhueta, nem pequena ao longe, nem em multidão, nem "caminhando" em dupla ou em grupo, nem mão, nem criança, nem sombra de pessoa. Quando a matéria é sobre pessoas, a imagem mostra o lugar ou o objeto do assunto, não a pessoa.
- **Teste do título:** cubra o título da matéria; a imagem ainda tem de dizer algo do assunto. Cena que ilustraria qualquer matéria (vista aérea de cidade sem nome, rua, paisagem solta) não serve só por não ter defeito. Escolha um objeto ou lugar ligado ao tema.
- **Evite o que a IA erra:** livro ou Bíblia nas mãos ou no ar (só pousado e fechado, sem texto legível, e na dúvida fora), instrumento musical, relógio com ponteiros, mãos, escadas, grades, fileiras repetidas de cadeiras ou janelas, vidro e reflexos, placas e qualquer texto, ruas longas com sombras compridas, fachada com cruz, torre, sino ou vitral.
- Prompt em inglês, com uma cena **genérica e ilustrativa** do tema, terminando com: "photorealistic editorial photo, natural light, no people, no human figures, no shadows of people, no faces, no hands, no text, no logos". Cena simples, com poucos elementos: quanto mais elementos, mais defeitos.
- **Proibido gerar:** pessoa real ou identificável; rosto de personagem da matéria; criança em contexto sensível; marca, logotipo, fachada, produto ou coleção de empresa real; escudo, uniforme ou patrocinador de clube real; símbolo ou templo de denominação específica; lugar reconhecível como se fosse foto real; recriar o próprio fato (gol, ataque, acidente, discurso, evento noticiado) como se fosse foto; procedimento, remédio ou dose; animal em sofrimento.
- **Inspeção ampliada, obrigatória antes de gravar.** Olhar a miniatura não basta. Baixe a imagem, corte em quatro quadrantes e no centro, amplie 2x e olhe cada pedaço com o Read:

  ```python
  from PIL import Image
  import sys
  im = Image.open(sys.argv[1]).convert("RGB"); w, h = im.size
  caixas = {"q1": (0, 0, w//2, h//2), "q2": (w//2, 0, w, h//2), "q3": (0, h//2, w//2, h),
            "q4": (w//2, h//2, w, h), "centro": (w//4, h//4, 3*w//4, 3*h//4)}
  for nome, c in caixas.items():
      r = im.crop(c); r = r.resize((r.width*2, r.height*2), Image.LANCZOS); r.save(f"{sys.argv[2]}_{nome}.png")
  ```

  Confira, nesta ordem: (a) sombra sem corpo que a projete, sombra repetida ou em direção diferente da luz; (b) mãos, dedos e objetos segurados ou flutuando; (c) rosto, pessoa duplicada ou silhueta (numa imagem pedida sem gente, qualquer figura humana reprova); (d) linhas tortas: casa, poste, horizonte, perspectiva impossível; (e) texto, letra, placa ou logotipo, inclusive minúsculo nas bordas; (f) cruz, torre, sino, vitral, santo ou outro símbolo religioso; (g) elementos clonados (carros, janelas, árvores, cadeiras); (h) cena que lembre outra denominação ou outra religião. **Um item reprovado e a imagem não vai ao ar.**
- Reprovou: gere de novo **uma** vez, com o prompt mudado (cena mais simples, menos elementos), e repita a inspeção ampliada. Reprovou de novo: não use IA. Siga com a melhor foto real com direito de uso; sem ela, como no caso de falha da Krea, abaixo. Nunca aceite "bom o bastante" nem "o defeito é pequeno".
- Grave com `definir_imagem_destacada`: fonte "Imagem gerada por IA"; autor "Krea AI / ES Brasil" (só Comunhão: "Krea AI / Comunhão"); título curto com o assunto da matéria; **descrição = a legenda-fato (9.2)**; legenda (alt) com até 125 caracteres dizendo o que a ilustração mostra, terminando com "(imagem ilustrativa gerada por IA)". Depois de gravar, confira com `ver_materia` que a imagem gravada é a aprovada.
- Se a Krea falhar (saldo ou erro), publique sem imagem e avise.
- Toda imagem de IA entra no resumo, na seção "Imagens de IA para validar", com a legenda-fato e a linha "inspeção ampliada: ok". É validação, não aprovação: não espere resposta. Imagem de IA reprovada na inspeção entra em Pendências com o motivo ("IA reprovada: sombra sem dono; usada foto real").

### 9.2 Legenda-fato da imagem por IA (decisão do Mário Fernando, 26/10/2026)

A descrição é o texto que aparece embaixo da imagem no site, seguido do crédito "Foto: Imagem gerada por IA/Krea AI / …", que já avisa que é ilustração. Por isso ela **não descreve a imagem**: entrega ao leitor um dado a mais sobre o assunto da matéria.

1. **Assunto, não cena.** Fala do tema da matéria, nunca do que a ilustração mostra. Nada de "na imagem", "na foto", "ilustração de".
2. **Fato novo.** Não está no título, na linha fina nem no texto: dado, número, data, regra, histórico ou serviço. Antes de gravar, confira que os números e os termos-chave da frase não aparecem no texto.
3. **Conferido e atribuído.** Vem de fonte oficial aberta com WebFetch e leva a atribuição na frase ("segundo o IBGE", "de acordo com a Anvisa"). Nunca de memória, nunca inventado.
4. **Coerente.** Não contradiz o texto nem muda o foco da matéria.
5. **Uma frase de 100 a 220 caracteres**, informativa: sem pergunta, chamada, exclamação ou adjetivo de propaganda.
6. **Saúde e pet:** sem dose nem prescrição. **Política:** dado oficial e neutro.
7. **Sem fato novo** conferido depois de duas buscas extras: use o dado de serviço mais útil da própria matéria (data, local, horário, prazo, canal de atendimento) e marque "legenda sem fato novo" no resumo.

Exemplos (matéria sobre apreensão de lote falsificado de toxina botulínica):
- Errado (descreve a imagem): "Sala de clínica de estética vazia, com cadeira reclinável branca e janela com cortinas claras."
- Errado (repete a matéria): "Anvisa manda apreender novo lote falsificado de toxina botulínica."
- Certo (forma): "<fato que o texto não traz, com número ou data>, segundo <fonte oficial>." Por exemplo: "O Espírito Santo tem N estabelecimentos de estética licenciados pela Vigilância Sanitária, segundo a Sesa." O número e a fonte vêm sempre da apuração do dia.