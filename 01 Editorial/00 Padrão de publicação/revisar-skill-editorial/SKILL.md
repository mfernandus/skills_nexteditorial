---
name: revisar-skill-editorial
description: "Revisão editorial da Next em três funções (fatos, integridade e voz da marca) para ES Brasil, Comunhão, Destinos ES, PróCidade, DataFé, ES em Números e demais produtos. Use antes de publicar matéria (as rotinas a carregam pela padrao-publicacao-next e corrigem sem travar), quando alguém pedir para revisar, checar ou conferir um texto, legenda, chamada ou roteiro, e para auditar mudanças em skills editoriais. Emite parecer; não publica nem agenda."
---

# Revisão Editorial Next v5.2.1

Esta skill emite um **parecer** e, no modo das rotinas, aponta as correções que a rotina aplica. Não publica, não agenda e não grava sobre o original no NX Feed: quem grava e publica é a rotina. Quem publica é a rotina ou a pessoa, pelas regras da `padrao-publicacao-next`. Não peça aprovação humana por matéria.

As três funções (fatos, integridade, voz) e o árbitro estão em [funções](references/funcoes.md). Rodam em paralelo quando o ambiente permite e em sequência quando não; o parecer diz qual modo foi usado.

## 1. Identifique a peça

Produto, público, gênero, canal, versão do rascunho e fontes. Escolha o perfil em [produto, público e canal](references/perfis-next.md). Material interno não passa pela trava pública. Não confunda quem revisa com quem escreveu: texto humano bom é aprovado sem reescrever (caso C15).

## 2. Escolha o modo

**Modo rotina** (padrão nas rotinas automáticas; leve, para caber na seção 11 da `padrao-publicacao-next`):
- Uma rodada só, sobre a **versão final** que vai ao ar: título, linha fina, texto, legendas, peça do NXtab, SEO e chamada.
- Use as fontes que a rotina já abriu na conversa. Abra fonte nova só para conferir uma afirmação em dúvida, no máximo duas leituras por matéria. Nada de nova varredura de pauta.
- Rode as três funções e devolva os três estados mais o resultado (seção 4).
- Sem árbitro, sem reserva, sem segunda rodada.

**Modo completo** (pedido manual, matéria sensível, auditoria ou homologação):
1. Entregue o mesmo pacote às três funções em contextos separados; na rodada inicial elas podem sugerir edição.
2. Reúna os pareceres. Aplique só correções apoiadas por evidência e ajustes de estilo que preservem o sentido. Registre as diferenças. Forme uma versão final fechada. Nunca converta ausência de dado em zero nem misture períodos, populações ou denominadores.
3. Rode as três funções de novo na versão final, sem mostrar pareceres anteriores e sem sugerir edição. Qualquer nova edição invalida todos os pareceres.
4. Divergência: [protocolo de arbitragem e continuidade](references/divergencias.md). Nunca use maioria nem ignore bloqueio. Não use detector de IA.

## 3. O que cada função olha

Resumo; o critério completo está em [funções](references/funcoes.md).
- **Fatos:** fonte primária, recorte (território, período, universo, unidade, denominador), cálculo, natureza (fato, relato, projeção). O que não se verifica não é aprovado.
- **Integridade:** regras da casa (pautas proibidas, duplicidade, direitos, créditos, NXtab, caixa alta), links, campos, publicidade identificada, coerência entre texto e chamadas.
- **Voz:** perfil da marca e do gênero, [voz editorial](references/voz-editorial.md), [acervo impresso](references/acervo-impresso.md); sem clichê, sem lead vazio, sem mudar fato nem grau de certeza.

## 4. Resultado

- Três APROVADO na mesma versão e canal: **LIBERÁVEL** (no modo completo, LIBERÁVEL_COMPLETO, LIBERÁVEL_ESSENCIAL ou LIBERÁVEL_RESERVA, como em [divergências](references/divergencias.md)).
- Qualquer CORRIGIR ou BLOQUEADO: **RETIDO**, com o motivo de cada função em uma linha.
- Função que não conseguiu concluir: INDISPONÍVEL, e o resultado é RETIDO.

### Corrigir sem travar (vigente nas rotinas desde 30/11/2026, decisão do Mário Fernando)

Enquanto a seção 14 da `padrao-publicacao-next` disser "corrigir sem travar", o resultado **nunca impede a publicação**:
- A rotina aplica as correções sustentadas: fatos só com fonte clara e em todos os campos onde a informação aparece; integridade pelas regras da casa; voz sem mudar fato, atribuição nem grau de certeza. Depois, a função de fatos confere só os trechos alterados.
- O que não se confirma vai ao ar como está e fica pendente. RETIDO ou BLOQUEADO viram "seria retida", com o motivo, e a matéria sai mesmo assim.
- O resumo da rodada registra, na seção **Revisão**, uma linha por matéria:

`Título — corrigida: fatos (período 2025 → jan-set 2026), voz (lead) · pendente: nenhuma · modo sequencial`
`Título — sem correção · pendente: fatos (número da prefeitura não confirmado; seria retida) · modo sequencial`

A revisão não substitui as regras que já bloqueiam hoje (seções 2.1, 4, 5 e 6 da `padrao-publicacao-next`). Passar a reter matéria é decisão do Mário Fernando e se faz só na `padrao-publicacao-next`.

## 5. Auditar mudanças em skills

Compare com a versão anterior, inclusive arquivos dependentes, caminhos de publicação e regras de falha. Rode os [casos de regressão](references/casos.md) com publicador simulado (nenhuma chamada real de publicar). Não declare sucesso sem execução e registre versão da skill, modelo, entradas, saída e esperado versus observado.

## Referências

- [funções](references/funcoes.md): as quatro funções e o formato do parecer.
- [perfis Next](references/perfis-next.md) e [voz editorial](references/voz-editorial.md): voz por produto, público, gênero e canal.
- [acervo impresso](references/acervo-impresso.md): amostras de voz da ES Brasil e da Comunhão.
- [divergências](references/divergencias.md): arbitragem, versão essencial e reserva (modo completo).
- [mapa de cobertura](references/mapa-cobertura.md): produtos e canais do Mapa Mestre.
- [Base Mestra de Atendimento](references/base-mestra-atendimento.md): regras comuns de conferência e os seis atendimentos (Lia, Eli, Idie, PróCidade, Luca, Ruth).
- [casos de regressão](references/casos.md): 30 cenários para homologação; roteiros, não testes já executados.
- `docs/especificacao-nxfeed.md` e `docs/FLUXO-V5.png`: o que o NX Feed precisa implementar para a trava automática e o paralelo real. **Não carregar nas rotinas.**
