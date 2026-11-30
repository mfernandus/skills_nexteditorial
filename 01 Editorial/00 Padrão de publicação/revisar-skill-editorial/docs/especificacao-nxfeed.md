# Especificação para o NX Feed (não é instrução das rotinas)

> Documento de engenharia herdado da V5.1. Descreve o que o NX Feed e os demais publicadores precisam implementar para a trava automática (código de versão, idempotência, fila de reservas, horário de corte, modo sombra no próprio sistema). A skill não executa nada disto: as rotinas não leem este arquivo. Fica aqui para o desenvolvimento (Brendew ou responsável designado).
>
> **Situação atual (30/11/2026):** nas rotinas a revisão está em "corrigir sem travar" (seção 14 da `padrao-publicacao-next`): a matéria sempre vai ao ar e RETIDO vira "seria retida" no resumo. As menções a "modo sombra", bloqueio e fila de reservas abaixo descrevem a trava automática futura do NX Feed, que só entra se o Mário Fernando decidir reter matéria.

# Como integrar no fluxo real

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
- Modo sombra primeiro (só registra), depois bloqueio em homologação. Teste agenda, saída direta, atualização e distribuição já existentes antes de ativar produção. Desligamento de emergência deve reter, não liberar tudo.

O Claude Code é o piloto. Orquestração real, modelo reserva, persistência e trava precisam de integração no NxFeed. O modo web pode seguir as etapas, mas não instala os agentes de projeto nem garante paralelismo ou bloqueio real.


## Adaptadores e continuidade V5

Registre para cada destino o produto, gênero, classe de risco, modo (sombra, homologação ou ativo), regras de disparo e capacidade de validação antes da entrega. Aplique a mesma trava ao envio/atualização no NxFeed e WordPress, à fila de newsletter/Nextor, ao agendador social, à exportação pública de NX Pages e aos fluxos de áudio, vídeo, dados e atendimento quando houver ponto de integração. Não suponha que uma ligação existe. Comece em sombra, depois teste em homologação por canal. Em impressão, a saída controlada é o arquivo final liberado para produção, não a redação do rascunho.

Armazene horário de corte por canal, prazo e limites de tentativas, decisão de elegibilidade, motivo de substituição e canal independente. Mantenha fila reserva por marca e gênero, com vencimento, fonte, destino e revalidação de atualidade. Use chaves distintas para a pauta original e a reserva. O estado RETIDO do original não impede que outro conteúdo elegível ocupe o espaço. Se nenhum passar, preserve a falha segura e registre o vazio.
