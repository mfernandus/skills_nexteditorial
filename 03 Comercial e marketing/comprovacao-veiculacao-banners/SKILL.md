---
name: "comprovacao-veiculacao-banners"
description: "Rotina diária de comprovação de veiculação de banners publicitários do Nextor: tira print da página pública de cada campanha ativa, salva no Drive organizado por cliente/mês e registra tarefa no Nextor. Use ao pedir comprovação de veiculação, print de banners ou rodar a captura fora do horário agendado."
---

# Comprovação de Veiculação de Banners

Objetivo: para cada campanha publicitária ativa hoje, tirar um print screen da
página pública onde o banner aparece, guardar o arquivo organizado no Google
Drive e registrar a comprovação no Nextor (CRM da Next Editorial).

Esta é uma solução provisória enquanto a integração com a API de Reporting do
Google Ad Manager (GAM) não está pronta. Quando o Mário avisar que a API do
GAM está disponível (credencial de conta de serviço gerada), troque o passo 1
abaixo para puxar a lista de campanhas ativas de lá em vez da planilha — o
resto do fluxo (captura, Drive, Nextor, Log) não muda.

## Fontes de dados

- Planilha Google Sheets "Registro de Veiculação Ativa - Comprovação de
  Banners", ID `1OcNM8nNccaukJgiCtOS-UUC7iG7cWw5fkyVdCPV0Qlk`:
  - Aba "Veiculações Ativas": colunas Cliente | Campanha/Projeto (Nextor) |
    Projeto ID Nextor | URL da página | Data início | Data fim | Observações
  - Aba "Log de Capturas": colunas Data/Hora | Cliente | Campanha | Status |
    Link do print | Observação
- Pasta no Google Drive para guardar os prints, ID
  `1J1F0_AEAhQTBkIC1m-cGQja-zIaee-JM` ("Comprovação de Veiculação - Next
  Editorial")

## Passo a passo

1. Leia a aba "Veiculações Ativas" da planilha (Google Sheets).
2. Calcule a data de hoje no fuso America/Sao_Paulo. Filtre as linhas onde a
   data de hoje está entre "Data início" e "Data fim" (inclusive) E a coluna
   "URL da página" está preenchida. Linhas sem URL: registre no Log como
   "Sem URL cadastrada - pendente", para o Mário completar depois.
3. Se não houver nenhuma linha ativa com URL, registre uma linha no Log com
   status "Nenhuma veiculação ativa hoje" e encerre.
4. Para cada linha ativa com URL:
   a. Use um navegador headless (Playwright via Python — instale com
      `pip install playwright --break-system-packages` e
      `playwright install --with-deps chromium` se necessário) para abrir a
      URL e tirar um print da página inteira (full-page), viewport desktop
      1440x900, aguardando a página carregar completamente (network idle)
      antes de capturar, para garantir que o banner já carregou.
   b. Nomeie o arquivo como `<Cliente>_<Campanha>_<AAAA-MM-DD>.png` (sem
      acentos/caracteres especiais).
   c. No Drive, dentro da pasta raiz acima, verifique/crie uma subpasta com
      o nome do Cliente, e dentro dela uma subpasta com o mês corrente
      (`AAAA-MM`). Faça upload do print lá.
   d. Pegue o link de visualização do arquivo.
   e. Se a linha tiver "Projeto ID Nextor" preenchido, crie uma tarefa no
      Nextor (`create_task`) vinculada a esse projeto, título
      "Comprovação de veiculação - <Cliente> - <AAAA-MM-DD>", descrição com
      o link do print e a URL capturada. Sem Projeto ID: registre no Log
      como "Sem Projeto ID Nextor - não foi possível criar tarefa, print
      salvo no Drive", com o link do Drive mesmo assim.
   f. Adicione uma linha no Log: data/hora, Cliente, Campanha, Status
      ("Capturado com sucesso", "Falha ao abrir a página" etc.), link do
      print (se houver) e observação.
5. Falha ao carregar uma URL não interrompe a rotina — registre o erro no
   Log e siga para a próxima linha.
6. Não precisa responder em chat ao final quando rodando pela tarefa
   agendada — o controle é a aba "Log de Capturas". Quando chamada
   manualmente pelo Mário, pode resumir o resultado em texto curto.