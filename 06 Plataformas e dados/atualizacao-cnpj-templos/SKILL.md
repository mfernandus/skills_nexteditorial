---
name: "atualizacao-cnpj-templos"
description: "Atualização mensal dos CNPJs de organizações religiosas do DataFé (datafe.com.br): baixa a base da Receita, classifica, carrega pela função templos-ingest e confere os números."
---

# Atualização mensal dos CNPJs de templos (DataFé)

**Grafia da marca** (decisão do Mário Fernando de 1º/12/2026, Manual de Redação da Next): a marca se escreve **DataFé**. Onde esta skill ainda escreve "Datafé", use "DataFé" no relatório e nos avisos. Endereços, funções e nomes técnicos (datafe.com.br, templos-ingest, tabelas e slugs do banco) não mudam.

Atualiza a tabela `templos` (origem `cnpj`) do portal DataFé com a base mensal da Receita Federal. **Metodologia v2 — aprovada em 07/12/2026, 12h29, aplicada à competência 2026-11:** incluir a união de (CNAE principal 9491000 e situação ativa) OU (natureza jurídica 3220, qualquer situação). Não restringir o primeiro grupo à natureza jurídica 3220; incluir 3999, 3069 e demais naturezas. Usar o CNPJ completo (raiz + ordem + DV), sem dupla contagem. O CNAE principal corresponde à coluna 11 usada pelo script anterior; confirmar esse recorte na homologação da carga de novembro, sem incluir CNAEs secundários por inferência.

A seleção cadastral precede a classificação religiosa. CNPJ não equivale a igreja, prédio, congregação, membro ou data de início de culto. A metodologia seleciona estabelecimentos; a religião é estimada pelo nome. A matéria mensal depende de carga e série homologadas, conforme passo 11.

**Fonte da decisão:** [Registro de trabalho DataFé, 07/12/2026](https://docs.google.com/document/d/15TCFZZjqHUnwaAy7ptvBsAy8lr3pjL7tkFrzDmjNcjs/edit), e `claude/fase2-templos.md` (referência registrada, conferir no projeto). Esta versão é proposta para aprovação; não executa carga automaticamente.

## Onde estão as coisas

- **Portal:** https://datafe.com.br. É o projeto Lovable `bd496ff6-6711-470b-aef0-fc1c2b6a611e` (consultas SQL com `query_database` do conector Lovable).
- **Supabase:** https://mvxzozxjzbrzndaunlxj.supabase.co. A leitura pública usa a chave publicável que já está no script.
- **Função de carga:** `templos-ingest` (POST com `{token, acao, origem, rows}`; `acao` = `validar` | `upsert` | `refresh` | `apagar_origem`; até 5.000 linhas por chamada).
  - O token é conferido pelo hash SHA-256 na tabela `ingest_tokens` (colunas `id`, `token_hash`, `escopo`, `criado_em`, `expira_em`).
  - `refresh` roda `refresh_templos_views()`, que atualiza as views `mv_templos_municipio`, `mv_cnpj_aberturas_mes`, `mv_cnpj_baixas_mes`, `mv_templos_base`, `templos_cnpj_resumo` e `templos_cnpj_leituras`.
- **Receita Federal:** compartilhamento WebDAV `https://arquivos.receitafederal.gov.br/public.php/webdav/Dados/Cadastros/CNPJ/`, com uma pasta por mês (`AAAA-MM`).
  - Cada pasta tem Empresas0–9 (cerca de 1,3 GB) e Estabelecimentos0–9 (cerca de 5,2 GB).
  - O servidor entrega perto de 1 MB/s por conexão; o script usa 4 conexões e retoma downloads interrompidos.
  - Os CSV vêm em latin-1, separados por `;`.
- **Municípios:** o código SIAFI da Receita vira código IBGE pela tabela kelvins/municipios-brasileiros, que o script baixa sozinho.
- **Base de referência:** a carga de 11/11/2026 usou a base 2026-10, com 209.864 linhas no total.
  - 121.825 CNPJs evangélicos ativos.
  - Em 2025: 6.525 aberturas e 816 baixas, números históricos da metodologia v1, não reutilizar sem recalcular.
- **Nova referência (registro de 07/12/2026):** 2026-11: 265.195 linhas; 162.005 CNPJs classificados como evangélicos ativos; 55.348 incorporados e 17 removidos; ES 5.513 e Cariacica 755 evangélicos ativos. Caso de regressão: 02834087000128, natureza 3999, CNAE 9491000, ativa, evangélica / assembleia-de-deus.
- **Quebra de série:** +55.331 registros líquidos e +40.180 evangélicos ativos entre as duas bases (26,37% e 32,98%). Não são taxas de crescimento. Para separar efeito metodológico, executar v1 e v2 na mesma competência, com a mesma versão do classificador e a mesma regra de município, e comparar v2 entre competências. A inclusão histórica não é abertura nova; saída do recorte não é baixa. Não usar o total de inativos v2 para medir mortalidade: fora da natureza 3220, o recorte exclui não ativos.

## Regras que não mudam

- **Classificação:** CNPJ que já está no banco com a mesma razão social e o mesmo nome mantém religião, denominação e regra. Só CNPJ novo ou que mudou de nome passa pelo `classificador.py`. Isso deixa as séries estáveis de um mês para o outro. O classificador concordava com a carga v1 de referência em 98,9% das linhas; não confundir concordância histórica com acurácia v2. Auditar amostra estratificada dos novos grupos e nomes ambíguos; não alterar regras ou classificações históricas nesta revisão.
- **Token:**
  - Nunca imprima o token, nunca o coloque na linha de comando nem em mensagem ou relatório.
  - Ele fica num arquivo com permissão 600 e entra no script pela variável de ambiente `CARGA_TOKEN`.
  - O token vale 6 horas e é apagado no fim, tanto a linha do banco quanto o arquivo.
- **Linhas que sumiram da base:** só são apagadas se forem até 1% da base anterior, após backup verificável e aprovação do lote. Acima disso, pare e avise o Mário. Distinguir saída por situação/CNAE/natureza, ausência na fonte e município não mapeado. Nunca apagar por falha de mapeamento. Amostra ou leitura incompleta não permite gravação nem exclusão. Preservar CNEFE.
- **Sem base nova:** se `verificar` disser que não há base nova, encerre sem tocar em nada e diga isso em uma linha.
- **Recusa:** se qualquer etapa de gravação for recusada (permissão, conector, classificador de segurança), não procure outro caminho. Pare, deixe os arquivos preparados e diga ao Mário o que falta.

## Passo a passo

### 1. Preparar a pasta de trabalho

Crie a pasta `~/cnpj-templos` e grave nela os quatro arquivos do fim desta skill, exatamente como estão: `classificador.py`, `atualiza_cnpj.py`, `valida_local.py` e `test_atualiza_cnpj.py`. Rode `python3 -m unittest -v test_atualiza_cnpj` antes de preparar. Confira o espaço em disco com `df -h ~`; o download precisa de pelo menos 7 GB livres, além de espaço para artefatos e backup. Use ambiente de homologação separado; não crie token durante revisão.

### 2. Verificar se há base nova

```bash
cd ~/cnpj-templos && python3 atualiza_cnpj.py verificar
```

- **Código de saída 3:** não há base nova. Encerre.
- **Código de saída 0:** anote `mais_nova_na_receita` (o `MES` a carregar) e `carregada` (o mês anterior).

### 3. Baixar e preparar (40 a 90 minutos)

Rode em segundo plano, com log, e acompanhe:

```bash
cd ~/cnpj-templos && nohup python3 atualiza_cnpj.py preparar --mes MES > preparar_MES.log 2>&1 &
```

Acompanhe o log com `sleep` de alguns minutos e `tail -5 preparar_MES.log`.

- Se cair (rede), rode de novo o mesmo comando: os downloads retomam de onde pararam.
- Se a pasta do mês ainda estiver incompleta (menos de 10 Empresas ou 10 Estabelecimentos), encerre e avise. A Receita costuma completar a pasta em poucos dias.

### 4. Conferir o resumo

Leia `dados/resumo_MES.json` e compare com o mês anterior (consulta no banco ou o relatório anterior):

| Campo | Faixa aceitável | O que significa |
|---|---|---|
| `linhas` | até ±3%, somente sob metodologia equivalente | estabelecimentos selecionados por v2 |
| `evangelicos_ativos` | até ±3%, somente sob metodologia equivalente | CNPJs classificados como evangélicos e ativos |
| `sem_municipio` | algumas dezenas, no máximo | estabelecimentos sem código de município válido (ficam de fora) |
| `pct_sumiram` | até 1 | percentual de CNPJs do banco que não vieram na base nova |
| `classificados_agora` | investigar variação | CNPJs novos ou renomeados que passaram pelo classificador |
| `metodologia`, `amostra`, `sha256_jsonl` | v2, false, hash conferido | controle de integridade e versão |
| `por_regra_inclusao`, `por_natureza` | soma reconciliada com `linhas` | grupos exclusivos: 3220 e outras naturezas ativas 9491000 |
| `novos_na_base`, `sumiram_da_base` | reconciliar com estoque anterior | movimentos da base, não abertura/baixa |

Qualquer número fora da faixa: pare e mostre ao Mário antes de carregar. A quebra v1/v2 é motivo para homologação específica, não para relaxar os limites futuros. Validar a base 2026-11 pelos totais registrados, pelo CNPJ de Cariacica e por amostras estratificadas. Divergência exige explicação; não ajustar artificialmente o resultado. Registrar contagens v1/v2 na mesma competência e os motivos das diferenças. Não considerar competência válida quando houver mais de uma referência ou referência nula.

### 5. Validar localmente

```bash
python3 valida_local.py dados/cnpj_MES.jsonl
```

Precisa sair com `"erros": 0`. A validação local verifica o contrato da função `templos-ingest` e regras adicionais de CNPJ completo, competência única e manifesto. A natureza jurídica é auditada no arquivo lateral `criterios_MES.jsonl`, não enviada ao banco (contrato atual não a persiste). Conferir a regra de inclusão no manifesto antes de qualquer gravação. Registrar hash, competência e aprovação. Backup da origem CNPJ, contagem e hash devem estar conferidos e haver plano de restauração; não iniciar sem autorização específica.

### 6. Criar o token de carga

1. Gere o token sem mostrá-lo e grave só o hash num arquivo à parte:

   ```bash
   cd ~/cnpj-templos && umask 077 && python3 -c "import secrets,hashlib;t=secrets.token_urlsafe(48);open('.carga_token','w').write(t);open('.carga_hash','w').write(hashlib.sha256(t.encode()).hexdigest())" && cat .carga_hash
   ```

2. Insira o hash (só o hash, nunca o token) com `query_database` do Lovable no projeto `bd496ff6-6711-470b-aef0-fc1c2b6a611e`:

   ```sql
   insert into ingest_tokens (id, token_hash, escopo, expira_em)
   select coalesce(max(id), 0) + 1, 'HASH', 'templos', now() + interval '6 hours' from ingest_tokens
   returning id, expira_em;
   ```

3. Anote o `id` devolvido.

Se a inserção for recusada, não tente de outra forma:

- Apague `.carga_token` e `.carga_hash`.
- Mande ao Mário o resumo do passo 4 e diga que a base está pronta, faltando só a autorização da carga.
- Encerre.

### 7. Carregar

```bash
cd ~/cnpj-templos && CARGA_TOKEN="$(cat .carga_token)" python3 atualiza_cnpj.py carregar --mes MES --aprovar-hash HASH_SHA256_DO_JSONL
```

O script bloqueia amostras, arquivos divergentes, competências mistas e exclusão acima de 1%; valida todos os lotes antes de gravar qualquer um, grava em lotes de 5.000 (upsert por origem e identificador) e exige confirmação de quantidade. A aprovação do hash pelo operador pressupõe a autorização e o backup do passo 5. Não há transação única entre lotes; se falhar, bloquear publicação, registrar o lote e reconciliar/restaurar o backup. O `refresh` é feito após as exclusões autorizadas no passo 8.

### 8. Apagar as linhas que sumiram (só se `pct_sumiram` ≤ 1)

Se `dados/apagar_MES.txt` não estiver vazio, confira o hash da lista contra `sha256_apagar` e os motivos em `exclusoes_MES.jsonl` antes da exclusão aprovada:

1. Apague essas linhas em blocos de até 1.000 identificadores com `query_database`:

   ```sql
   delete from templos where origem = 'cnpj' and identificador = any (array['ID1','ID2', ...]);
   ```

2. Depois (mesmo sem exclusões), atualize os resumos:

   ```bash
   CARGA_TOKEN="$(cat .carga_token)" python3 atualiza_cnpj.py refresh
   ```

### 9. Limpar

1. Apague o token do banco com `query_database`:

   ```sql
   delete from ingest_tokens where id = ID_DO_PASSO_6;
   ```

2. Apague os arquivos locais:

   ```bash
   rm -f .carga_token .carga_hash
   rm -rf zips
   ```

### 10. Conferir no banco e relatar

Rode com `query_database`:

```sql
select referencia, count(*) from templos where origem = 'cnpj' group by 1;   -- só deve aparecer "CNPJ Receita Federal MES"
select religiao, situacao, count(*) from templos where origem = 'cnpj' group by 1, 2 order by 3 desc;
select * from templos_cnpj_resumo;
select * from mv_cnpj_aberturas_mes order by 1 desc limit 6;
select * from mv_cnpj_baixas_mes order by 1 desc limit 6;
```

Abra também a página de igrejas abertas (https://datafe.com.br/igrejas-abertas) e confira se os números novos aparecem. A página é feita em JavaScript e o WebFetch só mostra o cabeçalho: leia com `scrape` da skill `raspagem-web-next` (rode antes `creditos` e `teto 2`).

O relatório para o Mário deve ser curto e em português:

- a base carregada;
- as linhas gravadas;
- os evangélicos ativos, comparados apenas com competência equivalente; se houver quebra, informar estoque, diferença e motivo, sem chamar de crescimento;
- as aberturas e baixas dos últimos meses, com recorte, censura de baixas e flag de mês parcial; não confundir entrada/saída do universo com evento cadastral;
- quantos CNPJs foram classificados agora;
- quantos sumiram e foram apagados;
- qualquer alerta.

Grave também um resumo no doc do projeto `claude/fase2-templos.md`, na seção de atualizações mensais.

### 11. Matéria

Com a carga conferida, só siga para `materia-igrejas-abertas-comunhao` se a série comparável estiver homologada, as views reconciliarem e o portal estiver na mesma competência e metodologia. Caso contrário, bloquear matéria comparativa, manchetes, gráficos, newsletters e chamadas automáticas de CNPJ; eventual pauta de ampliação metodológica depende de revisão editorial específica. Atualizar `validacao-diaria-datafe`, `datafe-materia-diaria-comunhao`, `datafe-manchetes-semana`, a tarefa mensal dos dias 16/26 e `ComoContamos.tsx`; revisar referências fixas, Anuário, projeções e republicações. Não reescrever matérias históricas nem reprocessar produção sem autorização.

## Arquivos

### classificador.py

```python
"""Classificador de religião e denominação pelo nome (razão social + nome fantasia).

Regras em ordem; a primeira que casa decide. Texto normalizado: sem acento, maiúsculas,
pontuação vira espaço. Reconstruído em 13/11/2026 a partir das 209.864 classificações da
carga de 11/11/2026 (base CNPJ 2026-10).
"""
import re, unicodedata

def normalizar(s):
    s = unicodedata.normalize('NFD', s or '')
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').upper()
    s = re.sub(r'[^A-Z0-9]+', ' ', s)
    return ' ' + re.sub(r'\s+', ' ', s).strip() + ' '

# (regra, religiao, denominacao_slug, padrão)
REGRAS = [
    # 1. exceções católicas
    ('catolica_joao_batista', 'catolica', None, r' (SAO|S|SANTO) JOAO BATISTA '),
    ('catolica_medalha', 'catolica', None, r' MEDALHA MILAGROSA '),
    # 2. outras religiões
    ('icab', 'outras', None, r' CATOLICA APOSTOLICA BRASILEIRA | ICAB '),
    ('sud', 'outras', None, r' SANTOS DOS ULTIMOS DIAS | MORMON'),
    ('jeova', 'outras', None, r' TESTEMUNHAS DE JEOVA | SALAO DO REINO | MACONIC| VALE DO AMANHECER '),
    ('seicho', 'outras', None, r' SEICHO | MESSIANICAS? | ESTUDANTES DA BIBLIA | PERFECT LIBERTY | SGI | SOKA GAKKAI | RELIGIAO DE DEUS | LEGIAO DA BOA VONTADE | LBV | MAHIKARI | TENRIKYO | OOMOTO '),
    ('rosacruz', 'outras', None, r' ROSACRUZ| ROSA CRUZ | AMORC | GNOSTIC| RACIONALISMO CRISTAO | TEOSOF| EUBIOSE | LECTORIUM | ESOTERIC'),
    ('daime', 'outras', None, r' DAIME | UNIAO DO VEGETAL | UDV | BARQUINHA | AYAHUASCA | CEFLURIS | ICEFLU'),
    ('ortodoxa', 'outras', None, r' ORTODOX'),
    ('krishna', 'outras', None, r' KRISHNA| KRSNA| ISKCON | BRAHMA KUMARIS | RAMAKRISHNA | VEDANTA | HARE KRISHNA '),
    ('budista', 'outras', None, r' BUDIS| BUDDH| BUDA | ZEN | HONGWANJI | KADAMPA | DHARMA | NICHIREN | TIBET| GONPA | SANGHA '),
    ('islamica', 'outras', None, r' ISLAM| MUCULMAN| MESQUITA | MUSULMAN'),
    ('judaica', 'outras', None, r' ISRAELITA | JUDAIC| SINAGOGA | BEIT | BETH | CHABAD | JUDEU| JUDAISMO '),
    # 3. matriz africana
    ('afro', 'matriz_africana', None, r' UMBANDA | CANDOMBL| ORIXA| ORISA| TERREIRO | CABOCLO | IEMANJA | YEMANJA | OXALA | OGUM | OGUN | OXOSSI | XANGO | ILE | AXE | ASE | QUIMBAND| MATRIZ(ES)? AFRICANA| AFRO BRASILEIR| PRETO VELHO | PAI JOAO | JUREMA | BATUQUE | BABALORIXA | IALORIXA | EGBE | ABASSA '),
    # 4. espírita
    ('espirita', 'espirita', None, r' ESPIRITAS? | ESPIRITISM| KARDEC| ESPIRITUALISTA | CASA DO CAMINHO | ESPIRITUALISTAS | CENTRO REDENTOR '),
    # 5. denominações evangélicas
    ('iurd', 'evangelica', 'universal-do-reino-de-deus', r' UNIVERSAL DO REINO DE DEUS | IURD | IGREJA UNIVERSAL '),
    ('ccb', 'evangelica', 'congregacao-crista-do-brasil', r' CONGREGACAO CRISTA (NO|DO) BRASIL '),
    ('ieq', 'evangelica', 'evangelho-quadrangular', r' QUADRANGULAR '),
    ('mundial', 'evangelica', 'mundial-do-poder-de-deus', r' MUNDIAL DO PODER | IGREJA MUNDIAL '),
    ('graca', 'evangelica', 'internacional-da-graca', r' INTERNACIONAL DA GRACA | IGREJA DA GRACA '),
    ('sara', 'evangelica', 'sara-nossa-terra', r' SARA NOSSA TERRA | S NOSSA TERRA '),
    ('bpc', 'evangelica', 'o-brasil-para-cristo', r' BRASIL PARA CRISTO | OBPC '),
    ('dea', 'evangelica', 'deus-e-amor', r' DEUS E AMOR | IPDA '),
    ('boladeneve', 'evangelica', 'bola-de-neve', r' BOLA DE NEVE '),
    ('renascer', 'evangelica', 'renascer-em-cristo', r' RENASCER EM CRISTO '),
    ('casabencao', 'evangelica', 'casa-da-bencao', r' CASA DA BENCAO | TABERNACULO EVANGELICO DE JESUS '),
    ('adventista', 'evangelica', 'adventista', r' ADVENTISTA'),
    ('luterana', 'evangelica', 'luterana', r' LUTERAN| IECLB | IELB '),
    ('metodista', 'evangelica', 'metodista', r' METODIST| WESLEYAN'),
    ('presbiteriana', 'evangelica', 'presbiteriana', r' PRESBITER| PREBISTER| PRESBETER'),
    ('congregacional', 'evangelica', 'congregacional', r' CONGREGACIONA'),
    ('nazareno', 'evangelica', 'nazareno', r' NAZARENO '),
    ('anglicana', 'evangelica', 'anglicana', r' ANGLICAN| EPISCOPAL '),
    ('batista', 'evangelica', 'batista', r' BATISTA| BASTISTA'),
    ('ad', 'evangelica', 'assembleia-de-deus', r' AS+[EI]N?M?B?L?[EI]+I?AS? DE DEUS | ASSEMBLEIAS? | IEAD | ADVEC | AD | ASS DE DEUS '),
    ('maranata', 'evangelica', 'maranata', r' MARANATA '),
    ('novavida', 'evangelica', 'nova-vida', r' NOVA VIDA '),
    # 6. católica forte
    ('catolica', 'catolica', None, r' PAROQUIA | DIOCES| ARQUIDIOCES| MITRA | CATOLIC| FRANCISCAN| BENEDITIN| CARMELITA| JESUITA| SALESIAN| NOSSA SENHORA | N SRA | IRMAS | CONVENTO | MOSTEIRO | SEMINARIO | SANTUARIO | PADRE | PADRES | FREI | FREIS | CAPUCHINH| DOMINICAN| VICENTIN| SAGRADO CORACAO | CANCAO NOVA | CURIA | BASILICA | IRMANDADE | CONFRARIA | PASTORAL | IRMAZINHAS | MARIST| CLARISSAS | OBLATA| PALOTIN| REDENTORIST| SACRAMENTIN| PROVINCIA | PASSIONIST| RELIGIOSAS | OFICINAS DE ORACAO | BISPADO | PRELAZIA | ROSARIO | CATEDRAL | SAGRADA FAMILIA | DIVINO ESPIRITO SANTO | PAROQUIAL | CLERICAL | SCHOENSTATT | CAPELINHA | MAE RAINHA | RENOVACAO CARISMATICA '),
    # 7. pentecostal genérica
    ('pentecostal', 'evangelica', 'outras-pentecostais', r' PENTECOST| PENTENCOST| PETENCOST| PENTESCOST'),
    ('comunidadeevang', 'evangelica', 'comunidade-evangelica', r' COMUNIDADE EVANGELICA '),
    ('pentecostal', 'evangelica', 'outras-pentecostais', r' APOSTOLIC| AVIVAMENTO | IGREJA DE DEUS | DEUS E FIEL | PODER DE DEUS | GRACA DE DEUS | VIDA DE DEUS '),
    # 8. evangélica genérica
    ('evangelica', 'evangelica', None, r' EVANG | EVANGEL| MINISTERIO | CRISTA | MISSIONARI| CHURCH | EVANGELHO | RESTAURACAO | VIDEIRA | TABERNACULO | AGAPE | VERBO | UNCAO | CASA DE ORACAO | IGREJA DE CRISTO | IGREJA DA PAZ | JERUSALEM | PRIMITIVA | FILADELFIA | PAO DIARIO '),
    # 9. católica fraca
    ('catolica_fraca', 'catolica', None, r' CAPELA | SANTO | SANTA | SAO | SANTISSIM| CAPELANIA | IMACULAD| CARMELO | ORDEM TERCEIRA | CORACAO DE MARIA | N S DE '),
    # 10. evangélica fraca
    ('evangelica_fraca', 'evangelica', None, r' BIBLIC| MISSAO | ALIANCA | BOAS NOVAS | GRACA | PALAVRA | ADORACAO | MILAGRE| DIVULGADORA | PLENITUDE | DEUS VIVO | COMUNHAO | MANANCIAL | FOGO | PREGADORES | BETEL | REINO | SENHOR JESUS| JESUS CRISTO | SEMEAR | SHADDAI | LIBERTACAO '),
]
_COMPILADAS = [(r, rel, slug, re.compile(p)) for r, rel, slug, p in REGRAS]

def classificar(razao_social, nome_fantasia=None):
    texto = normalizar(razao_social) + '|' + normalizar(nome_fantasia)
    sem_es = texto.replace(' ESPIRITO SANTO ', ' ')
    for regra, religiao, slug, padrao in _COMPILADAS:
        if padrao.search(sem_es if regra == 'catolica_fraca' else texto):
            return religiao, slug, regra
    return 'nao_identificada', None, 'sem_regra'
```

### atualiza_cnpj.py

```python
"""Atualização mensal dos CNPJs do DataFé — metodologia v2 (07/12/2026).

Uso:
  python3 atualiza_cnpj.py verificar
      Mostra a pasta mais nova da Receita e a base já carregada. Sai com código 3 se não houver base nova.
  python3 atualiza_cnpj.py preparar --mes AAAA-MM [--so-arquivos Empresas1,Estabelecimentos1]
      Baixa Empresas e Estabelecimentos, seleciona 3220 OU (9491000 principal e ativo), monta as linhas no formato
      da tabela templos e grava dados/cnpj_AAAA-MM.jsonl, dados/resumo_AAAA-MM.json e
      dados/apagar_AAAA-MM.txt (identificadores que sumiram da base).
  CARGA_TOKEN=... python3 atualiza_cnpj.py carregar --mes AAAA-MM --aprovar-hash SHA256
      Valida e grava em lotes de 5.000; refresh separado, depois da reconciliação e exclusões.
  CARGA_TOKEN=... python3 atualiza_cnpj.py refresh
      Só atualiza os resumos (use depois de apagar linhas que sumiram da base).

A classificação de religião e denominação fica a mesma para CNPJ que já está no banco com o
mesmo nome; só CNPJ novo ou que mudou de nome passa pelo classificador.py.
Nunca imprime o token.
"""
import argparse, csv, io, json, os, re, sys, time, unicodedata, urllib.request, zipfile, base64, hashlib
import concurrent.futures as cf
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from classificador import classificar, normalizar  # noqa: E402
from valida_local import validar_linhas, validar_criterios, sha256_arquivo  # noqa: E402

METODOLOGIA = "cnpj-v2-2026-11"

RF_BASE = 'https://arquivos.receitafederal.gov.br/public.php/webdav/Dados/Cadastros/CNPJ/'
RF_SHARE = os.environ.get('RFB_SHARE_TOKEN', 'gn672Ad4CF8N6TK')
SUPA = 'https://mvxzozxjzbrzndaunlxj.supabase.co'
PUB_KEY = 'sb_publishable_ewekwTa4nrpdlXkhyfdYGg_IZkZskj2'
INGEST = SUPA + '/functions/v1/templos-ingest'
KELVINS = 'https://raw.githubusercontent.com/kelvins/municipios-brasileiros/main/csv/municipios.csv'
DADOS = os.path.join(AQUI, 'dados')
ZIPS = os.path.join(AQUI, 'zips')
SITUACAO = {'01': 'nula', '1': 'nula', '02': 'ativa', '2': 'ativa', '03': 'suspensa', '3': 'suspensa',
            '04': 'inapta', '4': 'inapta', '08': 'baixada', '8': 'baixada'}
MINUSCULAS = {'de', 'do', 'da', 'em', 'e', 'dos', 'no', 'das', 'a', 'o', 'para', 'com', 'na', 'ao', 'nos', 'nas'}
MAIUSCULAS = {'II', 'III', 'IV', 'AD', 'IASD', 'IECLB', 'PIB', 'IEAD', 'IPB', 'CCB', 'IELB', 'IPDA', 'IEQ', 'IURD'}


def _auth():
    return 'Basic ' + base64.b64encode((RF_SHARE + ':').encode()).decode()


def _req(url, method='GET', headers=None, data=None, timeout=120):
    h = dict(headers or {})
    return urllib.request.Request(url, method=method, headers=h, data=data)


def meses_receita():
    req = _req(RF_BASE, 'PROPFIND', {'Depth': '1', 'Authorization': _auth()})
    with urllib.request.urlopen(req, timeout=120) as r:
        xml = r.read().decode('utf-8', 'replace')
    return sorted(set(re.findall(r'/CNPJ/(\d{4}-\d{2})/</d:href>', xml)))


def arquivos_do_mes(mes):
    req = _req(RF_BASE + mes + '/', 'PROPFIND', {'Depth': '1', 'Authorization': _auth()})
    with urllib.request.urlopen(req, timeout=120) as r:
        xml = r.read().decode('utf-8', 'replace')
    out = {}
    for resp in re.findall(r'<d:response>(.*?)</d:response>', xml, re.S):
        href = re.search(r'<d:href>([^<]*)</d:href>', resp).group(1)
        tam = re.search(r'<d:getcontentlength>(\d+)</d:getcontentlength>', resp)
        nome = href.rstrip('/').split('/')[-1]
        if tam and nome.endswith('.zip'):
            out[nome] = int(tam.group(1))
    return out


def base_carregada():
    atual = classificacao_atual()
    return competencia_unica(atual)


def competencia_unica(atual):
    if not atual:
        raise RuntimeError('base anterior vazia ou inacessível; homologar antes de prosseguir')
    refs = {r.get('referencia') for r in atual.values()}
    if len(refs) != 1:
        raise RuntimeError('competências mistas na base CNPJ; bloquear carga')
    ref = next(iter(refs))
    m = re.fullmatch(r'CNPJ Receita Federal (\d{4}-(?:0[1-9]|1[0-2]))', ref or '')
    if not m:
        raise RuntimeError('referência CNPJ inválida')
    return m.group(1)


def cnae_ativo(c):
    return c[11].strip() == '9491000' and SITUACAO.get(c[5].strip()) == 'ativa'


def regra_inclusao(natureza, c):
    if natureza == '3220':
        return 'natureza_3220'
    if natureza and cnae_ativo(c):
        return 'cnae_9491000_ativo_outra_natureza'
    return None


def cnpj_completo(c):
    cnpj = ''.join(c[:3])
    if not re.fullmatch(r'[A-Z0-9]{12}\d{2}', cnpj):
        raise RuntimeError('CNPJ inválido no arquivo de origem')
    return cnpj


def baixar(mes, nome, tamanho, tentativas=8):
    """Baixa com retomada (Range). Servidor lento (cerca de 1 MB/s por conexão)."""
    os.makedirs(ZIPS, exist_ok=True)
    destino = os.path.join(ZIPS, f'{mes}_{nome}')
    for t in range(tentativas):
        atual = os.path.getsize(destino) if os.path.exists(destino) else 0
        if atual == tamanho:
            return destino
        if atual > tamanho:
            os.remove(destino)
            atual = 0
        h = {'Authorization': _auth()}
        if atual:
            h['Range'] = f'bytes={atual}-'
        try:
            with urllib.request.urlopen(_req(RF_BASE + mes + '/' + nome, headers=h), timeout=300) as r, \
                    open(destino, 'ab' if atual else 'wb') as f:
                while True:
                    bloco = r.read(1 << 20)
                    if not bloco:
                        break
                    f.write(bloco)
        except Exception as e:  # noqa: BLE001
            print(f'  {nome}: tentativa {t + 1} falhou ({type(e).__name__}); retomando', flush=True)
            time.sleep(min(60, 5 * (t + 1)))
    if os.path.getsize(destino) != tamanho:
        raise RuntimeError(f'download incompleto de {nome}')
    return destino


def linhas_csv(caminho):
    with zipfile.ZipFile(caminho) as z:
        for info in z.infolist():
            with z.open(info) as f:
                texto = io.TextIOWrapper(f, encoding='latin-1', newline='')
                yield from csv.reader(texto, delimiter=';', quotechar='"')


def sem_acento(s):
    s = unicodedata.normalize('NFD', s or '')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def titulo(s, siglas=True):
    """Maiúscula inicial por palavra; preposições em minúscula (menos na primeira palavra)."""
    s = re.sub(r'\s+', ' ', (s or '').strip())
    if not s:
        return None
    palavras = s.split(' ')
    out = []
    for i, w in enumerate(palavras):
        up = w.upper()
        if siglas and up in MAIUSCULAS:
            out.append(up)
        elif i > 0 and w.lower() in MINUSCULAS:
            out.append(w.lower())
        else:
            out.append(w[:1].upper() + w[1:].lower())
    return ' '.join(out)


def data_iso(s):
    s = (s or '').strip()
    if not re.fullmatch(r'\d{8}', s) or s == '00000000':
        return None
    try:
        time.strptime(s, '%Y%m%d')
    except ValueError:
        return None
    return f'{s[:4]}-{s[4:6]}-{s[6:]}'


def mapa_siafi():
    caminho = os.path.join(DADOS, 'municipios_kelvins.csv')
    if not os.path.exists(caminho):
        os.makedirs(DADOS, exist_ok=True)
        with urllib.request.urlopen(KELVINS, timeout=120) as r, open(caminho, 'wb') as f:
            f.write(r.read())
    with open(caminho, encoding='utf-8') as f:
        return {int(r['siafi_id']): int(r['codigo_ibge']) for r in csv.DictReader(f)}


def classificacao_atual():
    """Lê do banco (leitura pública) a classificação e os nomes de cada CNPJ já carregado."""
    url = SUPA + '/rest/v1/templos?select=identificador,nome,razao_social,religiao,denominacao_slug,regra,situacao,referencia&origem=eq.cnpj&order=identificador'
    atual = {}

    def pagina(i):
        req = _req(url, headers={'apikey': PUB_KEY, 'Authorization': 'Bearer ' + PUB_KEY, 'Range': f'{i * 1000}-{i * 1000 + 999}', 'Prefer': 'count=exact'})
        for t in range(5):
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    rows = json.load(r)
                    total = r.headers.get('Content-Range', '').rsplit('/', 1)[-1]
                    if not total.isdigit():
                        raise RuntimeError('contagem exata da base anterior indisponível')
                    return rows, int(total)
            except Exception:  # noqa: BLE001
                time.sleep(3 * (t + 1))
        raise RuntimeError('falha ao ler o banco')
    primeira, total = pagina(0)
    if total == 0:
        raise RuntimeError('base anterior vazia')
    paginas = (total + 999) // 1000
    def guardar(rows, total_pagina, i):
        if total_pagina != total or len(rows) != min(1000, total - 1000*i):
            raise RuntimeError('leitura incompleta ou base alterada durante paginação')
        for r in rows:
            if r['identificador'] in atual:
                raise RuntimeError('CNPJ repetido na leitura do banco')
            atual[r['identificador']] = r
    guardar(primeira, total, 0)
    with cf.ThreadPoolExecutor(8) as ex:
        for i, (rows, total_pagina) in enumerate(ex.map(pagina, range(1, paginas)), 1):
            guardar(rows, total_pagina, i)
    if len(atual) != total:
        raise RuntimeError('contagem da leitura não reconciliada')
    return atual


def preparar(mes, so=None):
    t0 = time.time()
    arquivos = arquivos_do_mes(mes)
    emp = sorted(n for n in arquivos if n.startswith('Empresas'))
    est = sorted(n for n in arquivos if n.startswith('Estabelecimentos'))
    if so:
        emp = [n for n in emp if n.split('.')[0] in so]
        est = [n for n in est if n.split('.')[0] in so]
    if not so and ({n.split('.')[0] for n in emp} != {f'Empresas{i}' for i in range(10)} or
                   {n.split('.')[0] for n in est} != {f'Estabelecimentos{i}' for i in range(10)} or
                   len(emp) != 10 or len(est) != 10):
        raise RuntimeError(f'pasta {mes} incompleta: {len(emp)} Empresas e {len(est)} Estabelecimentos')
    print(f'{mes}: baixando {len(emp)} Empresas e {len(est)} Estabelecimentos '
          f'({sum(arquivos[n] for n in emp + est) / 1e9:.1f} GB)', flush=True)
    with cf.ThreadPoolExecutor(4) as ex:
        caminhos = dict(zip(emp + est, ex.map(lambda n: baixar(mes, n, arquivos[n]), emp + est)))
    print(f'  download em {(time.time() - t0) / 60:.0f} min', flush=True)

    # Primeiro localiza raízes do CNAE principal ativo; depois junta Empresas.
    # Não materializa todos os milhões de Empresas na memória.
    candidatos = set()
    for n in est:
        for c in linhas_csv(caminhos[n]):
            if len(c) < 21:
                raise RuntimeError('linha de Estabelecimentos incompleta')
            if cnae_ativo(c):
                candidatos.add(c[0])
    razoes = {}
    for n in emp:
        for row in linhas_csv(caminhos[n]):
            if len(row) < 3:
                raise RuntimeError('linha de Empresas incompleta')
            natureza = row[2].strip()
            if natureza == '3220' or row[0] in candidatos:
                if not re.fullmatch(r'\d{4}', natureza):
                    raise RuntimeError('natureza jurídica ausente ou inválida em candidato')
                par = (row[1], natureza)
                if row[0] in razoes and razoes[row[0]] != par:
                    raise RuntimeError('raiz com Empresas conflitantes')
                razoes[row[0]] = par
    faltantes = candidatos - razoes.keys()
    if faltantes and not so:
        raise RuntimeError(f'{len(faltantes)} raízes ativas sem Empresa correspondente')
    print(f'  raízes selecionadas: {len(razoes):,}', flush=True)

    siafi = mapa_siafi()
    atual = classificacao_atual() if not so else {}
    anterior = competencia_unica(atual) if atual else None
    linhas, sem_municipio, novos, mantidos = [], 0, 0, 0
    criterios, vistos, exclusoes, sem_municipio_ids = [], set(), {}, set()
    ref = f'CNPJ Receita Federal {mes}'
    for n in est:
        for c in linhas_csv(caminhos[n]):
            if c[0] not in razoes:
                # Acompanhar CNPJs anteriores que deixaram de satisfazer o recorte.
                cnpj = ''.join(c[:3])
                if cnpj in atual:
                    exclusoes[cnpj] = 'fora_do_recorte'
                continue
            razao_original, natureza = razoes[c[0]]
            inclusao = regra_inclusao(natureza, c)
            cnpj = cnpj_completo(c)
            if not inclusao:
                if cnpj in atual:
                    exclusoes[cnpj] = 'fora_do_recorte'
                continue
            if cnpj in vistos:
                raise RuntimeError(f'CNPJ duplicado no recorte: {cnpj}')
            vistos.add(cnpj)
            try:
                ibge = siafi[int(c[20])]
            except (ValueError, KeyError):
                sem_municipio += 1
                sem_municipio_ids.add(cnpj)
                continue
            razao = titulo(razao_original)
            nome = titulo(c[4]) or razao
            numero = (c[15] or '').strip()
            numero = 'S/N' if numero == '0' else numero
            log = ' '.join(x.strip() for x in (c[13], c[14]) if x and x.strip())
            endereco = titulo(', '.join(x for x in (log, numero) if x))
            antigo = atual.get(cnpj)
            if antigo and normalizar(antigo['razao_social']) == normalizar(razao) and normalizar(antigo['nome']) == normalizar(nome):
                religiao, slug, regra = antigo['religiao'], antigo['denominacao_slug'], antigo['regra']
                mantidos += 1
            else:
                religiao, slug, regra = classificar(razao, nome if nome != razao else None)
                novos += 1
            criterios.append({'identificador': cnpj, 'natureza': natureza, 'regra_inclusao': inclusao,
                              'cnae': c[11].strip() or None, 'situacao': SITUACAO.get(c[5].strip())})
            linhas.append({
                'origem': 'cnpj', 'identificador': cnpj, 'codigo_ibge': ibge, 'nome': nome, 'razao_social': razao,
                'endereco': endereco, 'bairro': titulo(c[17]), 'cep': (re.sub(r'\D', '', c[18] or '') or None),
                'latitude': None, 'longitude': None, 'precisao_coord': None,
                'religiao': religiao, 'denominacao_slug': slug, 'regra': regra,
                'situacao': SITUACAO.get((c[5] or '').strip(), None),
                'data_abertura': data_iso(c[10]), 'data_situacao': data_iso(c[6]),
                'cnae': (c[11] or '').strip() or None, 'referencia': ref, 'selo': 'Real',
            })
    if sem_municipio_ids & atual.keys():
        raise RuntimeError('CNPJ anterior sem município mapeado; não apagar nem carregar')
    erros = validar_linhas(linhas, mes) + validar_criterios(linhas, criterios)
    if erros:
        raise RuntimeError(f'validação local falhou: {erros[:10]}')
    # Amostras têm nomes próprios e jamais sobrescrevem artefatos de carga.
    pasta = os.path.join(DADOS, 'amostras') if so else DADOS
    os.makedirs(pasta, exist_ok=True)
    novos_ids = {r['identificador'] for r in linhas}
    sumiram = sorted(set(atual) - novos_ids) if atual else []
    def gravar_jsonl(nome, registros):
        caminho = os.path.join(pasta, nome)
        with open(caminho + '.tmp', 'w', encoding='utf-8') as f:
            for r in registros:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
        os.replace(caminho + '.tmp', caminho)
        return sha256_arquivo(caminho)
    hash_jsonl = gravar_jsonl(f'cnpj_{mes}.jsonl', linhas)
    hash_criterios = gravar_jsonl(f'criterios_{mes}.jsonl', criterios)
    hash_exclusoes = gravar_jsonl(f'exclusoes_{mes}.jsonl', [
        {'identificador': c, 'motivo': exclusoes.get(c, 'ausente_na_fonte')} for c in sumiram])
    lista_apagar = os.path.join(pasta, f'apagar_{mes}.txt')
    with open(lista_apagar + '.tmp', 'w') as f:
        f.write('\n'.join(sumiram))
    os.replace(lista_apagar + '.tmp', lista_apagar)
    rel = Counter(r['religiao'] for r in linhas)
    ev_ativas = sum(1 for r in linhas if r['religiao'] == 'evangelica' and r['situacao'] == 'ativa')
    v1_ids = {c['identificador'] for c in criterios if c['natureza'] == '3220'}
    ev_v1 = sum(r['identificador'] in v1_ids and r['religiao'] == 'evangelica' and r['situacao'] == 'ativa' for r in linhas)
    resumo = {'mes': mes, 'metodologia': METODOLOGIA, 'amostra': bool(so), 'linhas': len(linhas),
              'competencia_anterior': anterior, 'linhas_anteriores': len(atual),
              'evangelicos_ativos_anteriores': sum(r['religiao'] == 'evangelica' and r['situacao'] == 'ativa' for r in atual.values()),
              'sem_municipio': sem_municipio, 'raizes_sem_empresa': len(faltantes),
              'classificados_agora': novos, 'classificacao_mantida': mantidos,
              'novos_na_base': len(novos_ids - atual.keys()) if atual else None,
              'evangelicos_ativos': ev_ativas, 'por_religiao': dict(rel),
              'por_regra_inclusao': dict(Counter(c['regra_inclusao'] for c in criterios)),
              'por_natureza': dict(Counter(c['natureza'] for c in criterios)),
              'v1_mesmo_lote': {'linhas': len(v1_ids), 'evangelicos_ativos': ev_v1},
              'efeito_ampliacao_mesmo_lote': {'linhas': len(linhas) - len(v1_ids), 'evangelicos_ativos': ev_ativas - ev_v1},
              'sumiram_da_base': len(sumiram),
              'pct_sumiram': round(100 * len(sumiram) / len(atual), 3) if atual else None,
              'sha256_jsonl': hash_jsonl, 'sha256_criterios': hash_criterios,
              'sha256_apagar': sha256_arquivo(lista_apagar), 'sha256_exclusoes': hash_exclusoes,
              'minutos': round((time.time() - t0) / 60, 1)}
    with open(os.path.join(pasta, f'resumo_{mes}.json.tmp'), 'w') as f:
        json.dump(resumo, f, ensure_ascii=False, indent=1)
    os.replace(os.path.join(pasta, f'resumo_{mes}.json.tmp'), os.path.join(pasta, f'resumo_{mes}.json'))
    print(json.dumps(resumo, ensure_ascii=False, indent=1), flush=True)
    return resumo


def _ingest(payload):
    corpo = json.dumps(payload).encode()
    h = {'Content-Type': 'application/json', 'apikey': PUB_KEY}
    for t in range(5):
        try:
            with urllib.request.urlopen(_req(INGEST, 'POST', h, corpo), timeout=300) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode('utf-8', 'replace')[:500]
            if e.code < 500:
                raise RuntimeError(f'templos-ingest {e.code}: {msg}')
            time.sleep(5 * (t + 1))
        except Exception:  # noqa: BLE001
            time.sleep(5 * (t + 1))
    raise RuntimeError('templos-ingest indisponível')


def conferir_lote(mes, aprovar_hash):
    with open(os.path.join(DADOS, f'resumo_{mes}.json'), encoding='utf-8') as f:
        resumo = json.load(f)
    if resumo.get('metodologia') != METODOLOGIA or resumo.get('amostra') is not False or resumo.get('mes') != mes:
        raise RuntimeError('manifesto incompatível ou amostra')
    if not aprovar_hash or aprovar_hash != resumo.get('sha256_jsonl'):
        raise RuntimeError('hash do lote não aprovado')
    for nome, chave in [(f'cnpj_{mes}.jsonl', 'sha256_jsonl'), (f'criterios_{mes}.jsonl', 'sha256_criterios'),
                        (f'apagar_{mes}.txt', 'sha256_apagar'), (f'exclusoes_{mes}.jsonl', 'sha256_exclusoes')]:
        if sha256_arquivo(os.path.join(DADOS, nome)) != resumo.get(chave):
            raise RuntimeError(f'arquivo alterado: {nome}')
    with open(os.path.join(DADOS, f'cnpj_{mes}.jsonl'), encoding='utf-8') as f:
        linhas = [json.loads(x) for x in f]
    with open(os.path.join(DADOS, f'criterios_{mes}.jsonl'), encoding='utf-8') as f:
        criterios = [json.loads(x) for x in f]
    erros = validar_linhas(linhas, mes) + validar_criterios(linhas, criterios)
    if erros or not linhas or len(linhas) != resumo.get('linhas'):
        raise RuntimeError(f'lote inválido: {erros[:10]}')
    atual = classificacao_atual()
    if competencia_unica(atual) != resumo.get('competencia_anterior') or len(atual) != resumo.get('linhas_anteriores'):
        raise RuntimeError('base anterior mudou; preparar novamente')
    if mes <= resumo['competencia_anterior']:
        raise RuntimeError('competência não é nova; reprocessamento exige procedimento específico')
    ids = {r['identificador'] for r in linhas}
    sumiram = set(atual) - ids
    with open(os.path.join(DADOS, f'apagar_{mes}.txt'), encoding='utf-8') as f:
        apagar = f.read().splitlines()
    if sorted(sumiram) != apagar or len(sumiram) != resumo.get('sumiram_da_base') or len(sumiram) / len(atual) > .01:
        raise RuntimeError('exclusões não reconciliadas ou acima de 1%')
    return linhas


def carregar(mes, aprovar_hash=None):
    linhas = conferir_lote(mes, aprovar_hash)
    token = os.environ.get('CARGA_TOKEN')
    if not token:
        raise SystemExit('defina CARGA_TOKEN no ambiente (não passe na linha de comando)')
    t0 = time.time()
    gravadas = 0
    lotes = [linhas[i:i + 5000] for i in range(0, len(linhas), 5000)]
    # valida tudo antes de gravar qualquer coisa
    for i, lote in enumerate(lotes):
        r = _ingest({'token': token, 'acao': 'validar', 'origem': 'cnpj', 'rows': lote})
        if not r.get('ok'):
            raise RuntimeError(f'lote {i + 1} inválido: {json.dumps(r.get("resumo"), ensure_ascii=False)[:800]}')
    for i, lote in enumerate(lotes):
        r = _ingest({'token': token, 'acao': 'upsert', 'origem': 'cnpj', 'rows': lote})
        if not r.get('ok') or r.get('quantidade') != len(lote):
            raise RuntimeError(f'upsert não reconciliado no lote {i + 1}; bloquear publicação e reconciliar')
        gravadas += r['quantidade']
        print(f'  lote {i + 1}/{len(lotes)}: {gravadas:,} linhas', flush=True)
    t1 = time.time()
    out = {'mes': mes, 'linhas_gravadas': gravadas, 'minutos_carga': round((t1 - t0) / 60, 1),
           'refresh_pendente': True}
    print(json.dumps(out, ensure_ascii=False), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('acao', choices=['verificar', 'preparar', 'carregar', 'refresh'])
    ap.add_argument('--mes')
    ap.add_argument('--aprovar-hash', help='SHA256 do JSONL homologado, obrigatório para carregar')
    ap.add_argument('--so-arquivos', help='teste: lista de arquivos, ex.: Empresas1,Estabelecimentos1')
    a = ap.parse_args()
    if a.acao == 'verificar':
        meses = meses_receita()
        carregada = base_carregada()
        if not meses:
            raise RuntimeError('Receita sem competências retornadas; não confundir com ausência de base nova')
        nova = meses[-1]
        print(json.dumps({'mais_nova_na_receita': nova, 'carregada': carregada,
                          'ha_base_nova': bool(nova and carregada and nova > carregada)}))
        sys.exit(0 if nova and carregada and nova > carregada else 3)
    if a.acao == 'refresh':
        token = os.environ.get('CARGA_TOKEN')
        if not token:
            raise SystemExit('defina CARGA_TOKEN no ambiente')
        t = time.time()
        if not _ingest({'token': token, 'acao': 'refresh'}).get('ok'):
            raise RuntimeError('refresh não confirmado')
        print(json.dumps({'refresh_segundos': round(time.time() - t)}))
        return
    if not a.mes or not re.fullmatch(r'\d{4}-\d{2}', a.mes):
        raise SystemExit('informe --mes AAAA-MM')
    if a.acao == 'preparar':
        preparar(a.mes, set(a.so_arquivos.split(',')) if a.so_arquivos else None)
    else:
        carregar(a.mes, a.aprovar_hash)


if __name__ == '__main__':
    main()
```

### valida_local.py

```python
"""Validação offline de CNPJ v2 e trilha de seleção; sem acesso à rede."""
import datetime
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

REL = {"evangelica", "catolica", "espirita", "matriz_africana", "outras", "nao_identificada"}
TEXTOS = ["nome", "razao_social", "endereco", "bairro", "cep", "denominacao_slug", "regra", "situacao", "cnae"]
SITUACOES = {"ativa", "baixada", "inapta", "suspensa", "nula", None}


def sha256_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1024 * 1024), b''):
            h.update(bloco)
    return h.hexdigest()


def data_ok(v):
    if v is None:
        return True
    if not isinstance(v, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        return False
    try:
        datetime.date.fromisoformat(v)
        return True
    except ValueError:
        return False


def validar_linhas(linhas, mes=None):
    erros = []
    vistos = set()
    refs = set()
    if not linhas:
        return [(0, 'arquivo_vazio')]
    for i, r in enumerate(linhas, 1):
        if not isinstance(r, dict):
            erros.append((i, 'linha'))
            continue
        if r.get('origem') != 'cnpj':
            erros.append((i, 'origem'))
        if type(r.get('codigo_ibge')) is not int or not 1000000 <= r['codigo_ibge'] <= 9999999:
            erros.append((i, 'codigo_ibge'))
        if r.get('religiao') not in REL:
            erros.append((i, 'religiao'))
        cnpj = r.get('identificador')
        if not isinstance(cnpj, str) or not re.fullmatch(r'[A-Z0-9]{12}\d{2}', cnpj):
            erros.append((i, 'identificador'))
        else:
            if cnpj in vistos:
                erros.append((i, 'duplicado'))
            vistos.add(cnpj)
        ref = r.get('referencia')
        if not isinstance(ref, str) or not re.fullmatch(r'CNPJ Receita Federal \d{4}-(?:0[1-9]|1[0-2])', ref):
            erros.append((i, 'referencia'))
        else:
            refs.add(ref)
            if mes and ref != f'CNPJ Receita Federal {mes}':
                erros.append((i, 'competencia'))
        if r.get('selo') != 'Real':
            erros.append((i, 'selo'))
        for c in TEXTOS:
            if r.get(c) is not None and not isinstance(r[c], str):
                erros.append((i, c))
        if r.get('situacao') not in SITUACOES:
            erros.append((i, 'situacao'))
        for c in ('data_abertura', 'data_situacao'):
            if not data_ok(r.get(c)):
                erros.append((i, c))
        for c in ('latitude', 'longitude', 'precisao_coord'):
            if r.get(c) is not None:
                erros.append((i, c))  # carga CNPJ não fornece coordenadas
    if len(refs) != 1:
        erros.append((0, 'competencias_mistas_ou_invalidas'))
    return erros


def validar_criterios(linhas, criterios):
    erros = []
    if len(linhas) != len(criterios):
        erros.append((0, 'quantidade_criterios'))
    por_id = {}
    for i, c in enumerate(criterios, 1):
        id_ = c.get('identificador')
        if id_ in por_id:
            erros.append((i, 'criterio_duplicado'))
        por_id[id_] = c
        nat = c.get('natureza')
        esperado = ('natureza_3220' if nat == '3220' else
                    'cnae_9491000_ativo_outra_natureza' if isinstance(nat, str) and bool(re.fullmatch(r'\d{4}', nat)) and
                    c.get('cnae') == '9491000' and c.get('situacao') == 'ativa' else None)
        if not esperado or c.get('regra_inclusao') != esperado:
            erros.append((i, 'regra_inclusao'))
    for i, r in enumerate(linhas, 1):
        c = por_id.pop(r.get('identificador'), None)
        if c is None or any(c.get(k) != r.get(k) for k in ('cnae', 'situacao')):
            erros.append((i, 'criterio_incompativel'))
    if por_id:
        erros.append((0, 'criterios_sem_linha'))
    return erros


def ler_jsonl(p):
    with open(p, encoding='utf-8') as f:
        return [json.loads(l) for l in f]


def main():
    caminho = Path(sys.argv[1])
    mes = caminho.stem.removeprefix('cnpj_')
    linhas = ler_jsonl(caminho)
    criterios = ler_jsonl(caminho.with_name(f'criterios_{mes}.jsonl'))
    resumo = json.loads(caminho.with_name(f'resumo_{mes}.json').read_text())
    erros = validar_linhas(linhas, mes) + validar_criterios(linhas, criterios)
    if resumo.get('metodologia') != 'cnpj-v2-2026-11' or resumo.get('mes') != mes:
        erros.append((0, 'manifesto'))
    if resumo.get('sha256_jsonl') != sha256_arquivo(caminho) or resumo.get('sha256_criterios') != sha256_arquivo(caminho.with_name(f'criterios_{mes}.jsonl')):
        erros.append((0, 'hash'))
    if resumo.get('linhas') != len(linhas) or resumo.get('por_regra_inclusao') != dict(Counter(c['regra_inclusao'] for c in criterios)):
        erros.append((0, 'reconciliacao'))
    print(json.dumps({'linhas': len(linhas), 'erros': len(erros), 'exemplos': erros[:10], 'amostra': resumo.get('amostra')}, ensure_ascii=False))
    sys.exit(1 if erros else 0)


if __name__ == '__main__':
    main()
```

### test_atualiza_cnpj.py

```python
"""Regressão da regra aprovada, sem rede nem produção (fixtures sintéticas)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import atualiza_cnpj as a
from classificador import classificar
from valida_local import validar_linhas, validar_criterios


def est(raiz='02834087', ordem='0001', dv='28', situacao='02', cnae='9491000', municipio='1234', fantasia=''):
    c = [''] * 21
    c[:3] = [raiz, ordem, dv]
    c[4], c[5], c[6], c[10], c[11], c[20] = fantasia, situacao, '20261101', '19990101', cnae, municipio
    return c


class Regra(unittest.TestCase):
    def test_todas_naturezas_ativas(self):
        for nat in ('3220', '3999', '3069', '2062'):
            with self.subTest(nat=nat):
                self.assertTrue(a.regra_inclusao(nat, est()))

    def test_3220_todas_situacoes_e_cnaes(self):
        for st in ('01', '02', '03', '04', '08', '1', '2', '3', '4', '8', ''):
            self.assertEqual(a.regra_inclusao('3220', est(situacao=st, cnae='0000000')), 'natureza_3220')

    def test_outras_naturezas_inativas_excluidas(self):
        for st in ('01', '03', '04', '08', ''):
            self.assertIsNone(a.regra_inclusao('3999', est(situacao=st)))

    def test_outras_naturezas_cnae_diferente_excluidas(self):
        self.assertIsNone(a.regra_inclusao('3999', est(cnae='9499500')))

    def test_cnae_secundario_nao_incluido(self):
        c = est(cnae='9499500'); c[12] = '9491000'
        self.assertIsNone(a.regra_inclusao('3999', c))

    def test_sem_dupla_contagem_3220(self):
        self.assertEqual(a.regra_inclusao('3220', est()), 'natureza_3220')

    def test_cariacica_regressao(self):
        self.assertEqual(a.cnpj_completo(est()), '02834087000128')
        self.assertTrue(a.regra_inclusao('3999', est()))
        self.assertEqual(classificar('Assembleia de Deus no Bairro Porto de Santana')[:2], ('evangelica', 'assembleia-de-deus'))

    def test_classificacao_nao_automatica(self):
        self.assertEqual(classificar('Centro de Umbanda')[0], 'matriz_africana')
        self.assertEqual(classificar('Loja Maçônica')[0], 'outras')
        self.assertEqual(classificar('Associação X')[0], 'nao_identificada')

    def test_competencias_mistas(self):
        with self.assertRaises(RuntimeError):
            a.competencia_unica({'a': {'referencia': 'CNPJ Receita Federal 2026-10'}, 'b': {'referencia': 'CNPJ Receita Federal 2026-11'}})
        self.assertEqual(a.competencia_unica({'a': {'referencia': 'CNPJ Receita Federal 2026-11'}}), '2026-11')

    def test_competencia_vazia_e_invalida(self):
        for base in ({}, {'a': {'referencia': None}}, {'a': {'referencia': 'CNPJ Receita Federal 2026-13'}}):
            with self.assertRaises(RuntimeError):
                a.competencia_unica(base)

    def test_identificador_completo(self):
        self.assertNotEqual(a.cnpj_completo(est()), a.cnpj_completo(est(ordem='0002')))
        with self.assertRaises(RuntimeError):
            a.cnpj_completo(est(raiz='1'))


class IntegracaoOffline(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name)
        self.arquivos = {f'{p}{i}.zip': 1 for p in ('Empresas', 'Estabelecimentos') for i in range(10)}
        self.emp = [['02834087', 'ASSEMBLEIA DE DEUS NO BAIRRO PORTO DE SANTANA', '3999'],
                    ['11111111', 'IGREJA BATISTA', '3220'], ['22222222', 'CENTRO DE UMBANDA', '3069'],
                    ['33333333', 'ASSOCIACAO X', '3999']]
        self.est = [est(), est(raiz='11111111'), est(raiz='11111111', ordem='0002', situacao='08', cnae='0000000'),
                    est(raiz='22222222'), est(raiz='33333333', situacao='08'), est(raiz='33333333', ordem='0002', cnae='9499500')]
        self.atual = {'11111111000128': {'referencia': 'CNPJ Receita Federal 2026-10', 'religiao': 'evangelica', 'situacao': 'ativa',
                       'nome': 'Igreja Batista', 'razao_social': 'Igreja Batista', 'denominacao_slug': 'batista', 'regra': 'manual'}}

    def executar(self, so=None):
        def linhas(nome):
            if nome == 'Empresas0.zip': return iter(self.emp)
            if nome == 'Estabelecimentos0.zip': return iter(self.est)
            return iter([])
        with patch.multiple(a, DADOS=str(self.d), arquivos_do_mes=lambda _: self.arquivos, baixar=lambda m,n,t:n,
                            linhas_csv=linhas, mapa_siafi=lambda: {1234: 3201308}, classificacao_atual=lambda: self.atual):
            return a.preparar('2026-11', so)

    def ler(self, nome):
        return [json.loads(l) for l in (self.d / nome).read_text().splitlines()]

    def test_join_filtro_classificacao_e_efeito(self):
        r = self.executar()
        self.assertEqual(r['linhas'], 4)
        self.assertEqual(r['evangelicos_ativos'], 2)
        self.assertEqual(r['v1_mesmo_lote'], {'linhas': 2, 'evangelicos_ativos': 1})
        self.assertEqual(r['efeito_ampliacao_mesmo_lote'], {'linhas': 2, 'evangelicos_ativos': 1})
        self.assertEqual(r['novos_na_base'], 3)
        self.assertEqual(r['sumiram_da_base'], 0)
        linhas = self.ler('cnpj_2026-11.jsonl')
        self.assertEqual(next(x['regra'] for x in linhas if x['identificador'] == '11111111000128'), 'manual')
        self.assertEqual(validar_linhas(linhas, '2026-11'), [])
        self.assertEqual(validar_criterios(linhas, self.ler('criterios_2026-11.jsonl')), [])

    def test_duplicado_bloqueia(self):
        self.est.append(self.est[0])
        with self.assertRaisesRegex(RuntimeError, 'duplicado'):
            self.executar()

    def test_empresa_faltante_bloqueia(self):
        self.emp.pop(0)
        with self.assertRaisesRegex(RuntimeError, 'sem Empresa'):
            self.executar()

    def test_municipio_anterior_nao_apaga(self):
        self.est[1][20] = '9999'
        with self.assertRaisesRegex(RuntimeError, 'sem município'):
            self.executar()
        self.assertFalse((self.d / 'apagar_2026-11.txt').exists())

    def test_arquivo_incompleto_bloqueia(self):
        self.arquivos.pop('Empresas9.zip')
        with self.assertRaisesRegex(RuntimeError, 'incompleta'):
            self.executar()

    def test_amostra_isolada(self):
        self.executar({'Empresas0', 'Estabelecimentos0'})
        self.assertFalse((self.d / 'cnpj_2026-11.jsonl').exists())
        self.assertTrue((self.d / 'amostras/cnpj_2026-11.jsonl').exists())
        self.assertTrue(json.loads((self.d / 'amostras/resumo_2026-11.json').read_text())['amostra'])

    def test_hash_e_validacao_antes_de_escrever(self):
        r = self.executar()
        with patch.multiple(a, DADOS=str(self.d), classificacao_atual=lambda: self.atual), patch.object(a, '_ingest') as ingest:
            with self.assertRaisesRegex(RuntimeError, 'hash'):
                a.carregar('2026-11', 'errado')
            self.assertEqual(len(a.conferir_lote('2026-11', r['sha256_jsonl'])), 4)
            p = self.d / 'cnpj_2026-11.jsonl'; p.write_text(p.read_text() + '\n')
            with self.assertRaisesRegex(RuntimeError, 'alterado'):
                a.carregar('2026-11', r['sha256_jsonl'])
            ingest.assert_not_called()

    def test_amostra_nao_carrega(self):
        r = self.executar({'Empresas0', 'Estabelecimentos0'})
        with patch.multiple(a, DADOS=str(self.d / 'amostras')), patch.object(a, '_ingest') as ingest:
            with self.assertRaisesRegex(RuntimeError, 'amostra'):
                a.carregar('2026-11', r['sha256_jsonl'])
            ingest.assert_not_called()

    def test_saida_de_recorte_nao_e_baixa(self):
        self.atual['33333333000128'] = dict(self.atual['11111111000128'])
        r = self.executar()
        self.assertEqual(r['sumiram_da_base'], 1)
        self.assertEqual(self.ler('exclusoes_2026-11.jsonl')[0]['motivo'], 'fora_do_recorte')
        with patch.multiple(a, DADOS=str(self.d), classificacao_atual=lambda: self.atual), patch.object(a, '_ingest') as ingest:
            with self.assertRaisesRegex(RuntimeError, '1%'):
                a.carregar('2026-11', r['sha256_jsonl'])
            ingest.assert_not_called()

    def test_criterio_invalido(self):
        self.executar()
        linhas = self.ler('cnpj_2026-11.jsonl'); criterios = self.ler('criterios_2026-11.jsonl')
        criterios[0]['situacao'] = 'baixada'
        self.assertTrue(validar_criterios(linhas, criterios))
        linhas.append(dict(linhas[0]))
        self.assertTrue(validar_linhas(linhas, '2026-11'))


if __name__ == '__main__':
    unittest.main()
```