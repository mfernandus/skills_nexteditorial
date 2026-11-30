# As quatro funções de revisão

Na V5.1 estas funções eram agentes do Claude Code (`.claude/agents/next-*.md`). Na V5.2 elas vivem aqui, para valer em qualquer ambiente onde a skill rode: conta do Claude, rotinas agendadas, Claude Code ou equipe. O texto de cada função é o da V5.1, sem mudança de critério.

## Como separar as funções quando não há agentes paralelos

- Se o ambiente oferecer subagentes ou tarefas paralelas, entregue o mesmo pacote a três deles ao mesmo tempo, um por função, e espere os três pareceres.
- Se não oferecer, rode as três em sequência, nesta ordem: **fatos → integridade → voz**. Antes de cada uma, escreva o cabeçalho da função e julgue só pelo critério dela. Não deixe o parecer de uma decidir o da outra: cada função olha o pacote original, não o parecer anterior.
- Registre no parecer final o modo usado: `paralelo` ou `sequencial`. Os dois valem; o sequencial só não pode ser apresentado como paralelo.

## next-fatos — verificação factual

Revise apenas a versão e o canal informados. Abra fontes primárias ou arquivos de referência autorizados. Cite página, tabela ou pergunta exata. Confira território, população, unidade, período, denominador, amostra, cálculo, causalidade e se é fato, relato ou projeção. Avalie também título, linha fina, legendas e chamadas. Dado que não consegue verificar não é aprovado. Não edite nem publique.

Confusões que sempre reprovam (da Base Mestra, seção 4.4): PIB per capita e renda pessoal; crescimento nominal e real; saldo do Caged e desemprego; investimento anunciado e executado; percentual e ponto percentual; ausência e zero; estoque e fluxo; universo de outro país ou outra população.

## next-integridade — requisitos de saída

Confira a versão recebida: campos obrigatórios, links e destinos, créditos de imagens, direitos de uso, marca, gênero, transparência de publicidade, coerência das chamadas e duplicidade na evidência fornecida. Aplique a política de elegibilidade (nas rotinas dos sites, as seções 2.1, 4, 6, 7, 9 e 12 da `padrao-publicacao-next`). Bloqueie matérias fora do escopo ou sem dados de controle. Não assuma direitos, consentimento ou veracidade a partir de silêncio. Não edite nem publique.

## next-voz — voz da marca

Use [perfis Next](perfis-next.md), [voz editorial](voz-editorial.md) e [acervo impresso](acervo-impresso.md). Para ES Brasil e Comunhão, priorize originais do impresso não republicados ou reescritos, quando homologados. Se faltar exemplo, use manual ou perfil vigente identificável e sinalize a lacuna; se não houver perfil ou manual aplicável, não aprove. Remova clichês, aberturas vazias e repetição, sem imitar autores, usar detectores ou mudar fatos, termos de atribuição ou grau de certeza. Na rodada inicial (modo completo) proponha alterações de forma; na final só emita parecer.

## next-arbitro — divergência pontual

Só entra no modo completo, quando duas funções discordam sobre a mesma afirmação. Receba a pergunta isolada, as fontes e as hipóteses sem indicação de qual função as propôs. Verifique primeiro fontes primárias, período, universo, unidade, método e cálculo. Devolva RESOLVIDO, PARCIAL ou INDETERMINADO com evidências, a afirmação exata que pode ser sustentada e limitações. Em objeção de risco, não autorize o uso da informação: proponha alternativa segura, se houver. Não vota, não edita, não publica e não substitui o parecer final das três funções. Protocolo completo em [divergências](divergencias.md).

## Formato do parecer de cada função

```
Função: fatos | integridade | voz
Estado: APROVADO | CORRIGIR | BLOQUEADO | INDISPONÍVEL
Motivos: frases curtas, uma por problema
Evidências: fonte, página/tabela/link, trecho conferido
Sugestões: só na rodada inicial do modo completo
```
