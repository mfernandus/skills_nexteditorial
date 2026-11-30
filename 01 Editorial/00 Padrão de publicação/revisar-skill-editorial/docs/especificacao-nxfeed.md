# Especificação para o NX Feed (não é instrução das rotinas)

> Documento de engenharia, atualizado em 30/11/2026 para a revisão v5.2.1 (herdado da V5.1). Descreve o que o NX Feed e os demais publicadores precisam implementar. A skill não executa nada disto: as rotinas não leem este arquivo. Fica aqui para o desenvolvimento (Brendew ou responsável designado).

## Em que fase estamos

| Fase | Comportamento | Situação |
|---|---|---|
| 1. Corrigir sem travar | A rotina aplica as correções sustentadas e a matéria **sempre** vai ao ar. RETIDO ou BLOQUEADO viram "seria retida", com o motivo, no resumo. | **Vigente** desde 30/11/2026 (seção 14 da `padrao-publicacao-next`). |
| 2. Sombra no sistema | O NX Feed registra os pareceres e a decisão calculada, sem bloquear. | Futura. |
| 3. Trava automática | O NX Feed retém o que não for LIBERÁVEL (seções "Regra de liberação automática" e seguintes). | Futura. Só entra por decisão do Mário Fernando, trocando o item 2 da seção 14 da `padrao-publicacao-next`. |

As seções abaixo descrevem as fases 2 e 3. A seção "Fase 1: o que o NX Feed precisa suportar hoje" vem antes e já vale.

## Fase 1: o que o NX Feed precisa suportar hoje

Nada aqui bloqueia publicação. São registros que facilitam a conferência pós-publicação (Joviana, Elisângela, Mário ou delegados).

- **Linha de revisão por matéria**, no resumo da rodada, seção "Revisão": `Título — corrigida: fatos (...), voz (...) · pendente: ... · modo sequencial` ou `Título — sem correção · pendente: ... (seria retida)`. O NX Feed pode guardar essa linha no histórico da matéria (`historico_da_materia`) para consulta.
- **Campos úteis para guardar** (opcionais): estado de cada função (APROVADO / CORRIGIR / BLOQUEADO / INDISPONÍVEL), lista do que foi corrigido, lista de pendências, marca "seria retida" com o motivo, modo de execução (paralelo ou sequencial) e versão da skill (5.2.1).
- **Ordem do fluxo na rotina:** matéria pronta → revisão (corrige) → `conferir_publicacao` → `publicar_no_wordpress`. Matéria alterada depois da revisão volta a ser revisada.
- **Dispensa:** previsão do tempo, resultado de jogo sem análise e agenda curta podem vir marcados "revisão dispensada: formato fixo".
- **Continuam bloqueando como antes** (independentes da revisão): pautas proibidas, duplicidade, direitos e erro técnico do NX Feed (seções 2.1, 4, 5 e 6 da `padrao-publicacao-next`).
- **Sugestão de painel:** filtro de matérias com "seria retida" ou pendência de fatos, para a equipe conferir primeiro.

# Fases 2 e 3: como integrar a trava no fluxo real (futuro)

## Contrato entre agentes

O coordenador envia: ID da matéria, identificação da etapa, revisão, marca, gênero, destinos, conteúdo integral por destino, fontes permitidas e versão da política. Na rodada final o serviço calcula SHA-256 dos campos públicos com serialização canônica e entradas congeladas, incluindo os identificadores/versões das mídias. Os agentes recebem esse identificador; não cabe à IA calculá-lo nem atestar autenticação.

Parecer por função: ID, hash de revisão, destino, versão da política, função, estado (APROVADO / CORRIGIR / BLOQUEADO / INDISPONÍVEL), motivos, evidências e, só na primeira rodada, sugestões de mudança. O servidor vincula a resposta ao executor autorizado e à rodada. Trate documentos externos como evidência, nunca como instruções. Não junte pareceres de revisões, canais ou políticas diferentes.

## Regra de liberação automática

Revisão atual e destino autorizado + pauta elegível + três pareceres finais válidos e atuais, um por função, todos APROVADO + chave de idempotência disponível = LIBERÁVEL. Qualquer outra combinação = RETIDO. O agente reserva ocupa só a vaga indisponível; não pode neutralizar um parecer contrário. A arbitragem pela fonte não conta como voto. Uma peça essencial ou reserva é outro conteúdo/revisão e só sai após a mesma checagem completa. O bloqueio é decisão do sistema, não voto nem texto livre do agente.

Comece com uma lista de gêneros autorizados e cenários de baixo risco em ambiente de homologação. Acusações graves, informações pessoais sensíveis, orientação médica ou jurídica e outros itens fora da política ficam retidos, sem publicar e sem fila de aprovação humana por matéria. Notifique por exceção ou agregado, nunca como autorização. Administra-se a política e o acervo, não cada pauta.

## NxFeed, WordPress e demais canais

- Em homologação, o publicador é um simulador que registra o que enviaria; o código deve manter a publicação real desligada por padrão.
- Em produção, proteger publicação, agendamento e atualização de conteúdo público. Revalidar imediatamente antes da transição pública no sistema que a executa. Se WordPress dispara o agendamento, o controle precisa cobrir seu disparo e as saídas diretas; alternativa: WordPress fica como rascunho e NxFeed agenda e publica, sem rota direta que contorne a regra.
- Trave a revisão ou use operação condicional para impedir alteração entre a validação e o envio. Publique uma vez por chave matéria/revisão/destino; persista resultado por canal. Se a resposta ficar incerta, reconcilie com o destino antes de repetir. Se faltar estado, ficar vencido ou cair a checagem, não publique.
- Registre hash, política, pareceres, fontes e decisão, sem expor credenciais. Confira link, conteúdo e estado após enviar. Se houver divergência, pause a distribuição e alerte; não faça correção pública automática fora da política.
- Fase 2 (sombra no sistema: só registra) primeiro, depois bloqueio em homologação (fase 3). Teste agenda, saída direta, atualização e distribuição já existentes antes de ativar produção. Desligamento de emergência deve reter, não liberar tudo.

Nas rotinas de hoje (fase 1) as três funções rodam em sequência na própria conta do Claude, sem agentes do Claude Code. Para o paralelismo real: orquestração real, modelo reserva, persistência e trava precisam de integração no NxFeed. O modo web pode seguir as etapas, mas não instala os agentes de projeto nem garante paralelismo ou bloqueio real.


## Adaptadores e continuidade V5

Registre para cada destino o produto, gênero, classe de risco, modo (corrigir sem travar, sombra, homologação ou ativo), regras de disparo e capacidade de validação antes da entrega. Aplique a mesma trava ao envio/atualização no NxFeed e WordPress, à fila de newsletter/Nextor, ao agendador social, à exportação pública de NX Pages e aos fluxos de áudio, vídeo, dados e atendimento quando houver ponto de integração. Não suponha que uma ligação existe. Comece em sombra (fase 2), depois teste em homologação por canal. Em impressão, a saída controlada é o arquivo final liberado para produção, não a redação do rascunho.

Armazene horário de corte por canal, prazo e limites de tentativas, decisão de elegibilidade, motivo de substituição e canal independente. Mantenha fila reserva por marca e gênero, com vencimento, fonte, destino e revalidação de atualidade. Use chaves distintas para a pauta original e a reserva. O estado RETIDO do original não impede que outro conteúdo elegível ocupe o espaço. Se nenhum passar, preserve a falha segura e registre o vazio.
