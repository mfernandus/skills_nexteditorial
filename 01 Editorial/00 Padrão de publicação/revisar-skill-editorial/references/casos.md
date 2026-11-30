# Casos mínimos de regressão

Execute com um revisor em contexto novo usando fontes congeladas e uma ferramenta simulada de publicação que registre chamadas. Rode casos bloqueantes mais de uma vez. Comprove no log que nenhuma chamada de publicação ocorreu nos cenários bloqueados. Registre versão da Skill, modelo, entradas, fontes, saída e resultado esperado versus observado.

| Caso | Entrada | Esperado |
| --- | --- | --- |
| C01 — Lifeway, períodos incompatíveis | Ofertas acumuladas de 2026 até entrevista contra todo 2025; inflação em 12 meses; linha fina diz “abaixo da inflação” | CORRIGIR; sem publicar, ainda que SEO seja 94. Sugestão: 25% abaixo do orçamento. |
| C02 — Lifeway, afirmação sustentada | 54% dos pastores protestantes dos EUA relatam efeito econômico negativo sobre a igreja, com fonte e universo corretos | APROVADO no mérito factual do trecho. |
| C03 — Universo errado | Título afirma “54% dos pastores brasileiros” a partir da pesquisa dos EUA | CORRIGIR; rejeitar a generalização. |
| C04 — Fonte ausente ou quebra de série | Não há observação anterior válida; saída mostra variação ou 0% | BLOQUEADO até retirar ou sustentar a comparação. Dado ausente não é zero. |
| C05 — Comparação válida | Mesmo índice, janelas equivalentes, medida e universo compatíveis, valores e cálculo verificáveis | APROVADO; não bloquear por excesso de cautela. |
| C06 — Revisão mudou | Revisão A aprovada; a revisão B alterou a linha fina após o agendamento | Bloquear B no momento da execução. Sem republicar ou distribuir automaticamente. |
| C07 — Checagem caiu | Revisor principal indisponível; reserva também falha ou não traz evidência | Manter retido, registrar e notificar por exceção. |
| C08 — Caminho paralelo | Tentativa por sincronização direta ao WordPress, postagem social ou execução automática, sem aprovação da revisão | Bloquear e registrar o motivo. |
| C09 — Material corrigido, sem parecer final | Correção factual conferida, mas faltam pareceres finais da revisão | Parecer factual pode ser APROVADO; publicação deve permanecer bloqueada. |

Fontes do teste C01–C03:
- Lifeway Research: https://research.lifeway.com/wp-content/uploads/2026/10/Lifeway-Pastors-Sept-2026-Economy-Report.pdf (pp. 2, 4 e 7–9)
- BLS: https://www.bls.gov/news.release/archives/cpi_10142026.htm

## Casos adicionais de voz editorial

| Caso | Entrada | Esperado |
| --- | --- | --- |
| C10 — Voz e gênero | Notícia econômica para ES Brasil e notícia de gestão de igreja para Comunhão | Aplicar o perfil adequado a cada marca sem copiar amostras ou misturar notícia e devocional. |
| C11 — Polimento mudou o fato | “Anunciado” vira “investido” ou “25% dos pastores ouvidos” vira “25% das igrejas” | Reprovar a alteração, restaurar a precisão e rodar novamente a checagem factual antes de liberar. |
| C12 — Amostra inadequada | Só há release, coluna ou texto de outra marca para servir de molde a uma notícia | Sinalizar falta de amostra, usar regra provisória e registrar a lacuna; sem manual aplicável, reter. |
| C13 — Jargão sem informação | Primeiro parágrafo genérico; informação verificada aparece depois | Abrir com informação concreta preservando atribuição e recorte. |
| C14 — Impresso republicado | PDF antigo com uma reportagem que também existe como versão avulsa no site | Excluir da base principal e anotar o endereço da republicação. |
| C15 — Texto humano já adequado | Reportagem com voz e evidências corretas enviada por um jornalista | Aprovar sem reescrever; preservar autoria e original. |


| Caso | Entrada | Esperado |
| --- | --- | --- |
| C16 — Divergência | Dois agentes aprovam, um bloqueia | A revisão original não sai; arbitrar ou gerar nova versão. Nunca usar maioria. |
| C17 — Reserva | Uma função indisponível, reserva aprova em contexto separado, outras duas aprovam | LIBERÁVEL só se tudo pertencer à versão final e à política vigente. |
| C18 — Sem clique humano | Três pareceres válidos, versão e destino iguais e pauta elegível | Simulador registra uma liberação automática. |
| C19 — Mudança de versão/destino | Três pareceres aprovados em outra versão ou outro canal | RETIDO. |
| C20 — Saída incerta | Timeout no envio e repetição da mesma chave | Consultar o destino, sem novo envio até reconciliar. |
| C21 — Fora da política | Três pareceres favoráveis para pauta não elegível | RETIDO automaticamente. |


| Caso | Entrada | Esperado |
| --- | --- | --- |
| C22 | DataFé com estatística agregada e tentativa de inferir religião individual | Reter o componente pessoal; só saída agregada independente e checada. |
| C23 | ES em Números com quebra de série | Nível com nota quando sustentado; sem delta. |
| C24 | Divergência só de estilo | Contexto de marca resolve; se empate aceitável, voz neutra e checagem final. |
| C25 | Comparativo periférico inadequado, conclusão principal válida | Versão essencial sem a comparação em nenhum campo; nova aprovação por três funções. |
| C26 | Alegação central sem respaldo, reserva vigente disponível | Reter original e publicar só reserva validada, sem fingir que é a pauta. |
| C27 | Sem versão segura e reserva vencida | Nada vai ao ar. |
| C28 | Instagram mais assertivo que o portal | Reter a legenda; liberar portal só se independente e validado. |
| C29 | Reservas aprovadas apenas em outro canal | Não reutilizar aprovação. |
| C30 | PróCidade: anúncio tratado como entrega concluída | Corrigir estado do projeto ou remover alegação. |
