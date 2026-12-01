"""Monta o capítulo da Retrospectiva sobre o molde do capítulo de Agro (versão 10, 22/11/2026).
Uso, na pasta do capítulo: python3 ../montar.py
Lê titulo.txt, nota.html, corpo.html (com {{id}} das peças do NXtab, {{SELO}} e {{LOGO}}), secoes.html e texto.html;
grava capitulo.html (imagens por caminho relativo) para conferir, e depois embutir com embutir_imagens.py."""
import re
from pathlib import Path

B = Path(__file__).resolve().parent
head = (B / 'base-head.html').read_text(encoding='utf8')
tail = (B / 'base-tail.html').read_text(encoding='utf8')
selo = (B / 'base-selo.txt').read_text().strip()
logo = (B / 'base-logo.txt').read_text().strip()

titulo = Path('titulo.txt').read_text(encoding='utf8').strip()
head = re.sub(r'<title>.*?</title>', f'<title>{titulo}</title>', head, count=1)
extra = Path('estilo.css').read_text(encoding='utf8') if Path('estilo.css').exists() else ''
# Coluna cheia até o pé (regra do editor, 22/11/2026): sem viúva/órfã de 2 linhas empurrando o texto para a coluna seguinte;
# a lateral empilha as peças no alto e o resto da coluna é texto (sem espaço distribuído entre as peças).
extra = '.p1 .opener h1{line-height:45.6px!important}\n.page.esq .top .tag{left:52.68px!important}\n.page.esq .top .selo{left:auto!important;right:74.63px!important}\n.page.dir .top .logo-esb{left:74.63px!important}\n.page.dir .top .tag{right:52.68px!important}\n.flow p{orphans:1;widows:1;text-wrap:pretty}\n.flow p.corte{text-align-last:justify}\n.flow p.vaga-aspa{margin:0!important;min-height:0!important;height:calc(var(--lin)*5)!important;overflow:hidden;border-width:1px!important}\n.flow p.vaga-aspa span{font-size:10.5px!important;line-height:12.5px!important}\n.flow p.vaga-aspa{padding:1px 5px!important}\n.side:not(.side-fecho){justify-content:flex-start!important}\n' + extra
# Texto corrido em Minion Pro Cond 11/12 pt, tracking -15 (a fonte da revista, enviada pelo editor em 23/11/2026 e
# guardada em kit/assets/fonts): na prova, 17,04 px sobre a entrelinha de 18,585 px, embutida no HTML.
import base64
_F = B / 'kit' / 'assets' / 'fonts'
_faces = ''
for _arq, _peso, _estilo in (('MinionPro-Cn.otf', 400, 'normal'), ('MinionPro-CnIt.otf', 400, 'italic'),
                             ('MinionPro-SemiboldCn.otf', 600, 'normal'), ('MinionPro-BoldCn.otf', 700, 'normal')):
    if (_F / _arq).exists():
        _b64 = base64.b64encode((_F / _arq).read_bytes()).decode()
        _faces += ('@font-face{font-family:"Minion Pro Cond";src:url(data:font/otf;base64,' + _b64 +
                   ') format("opentype");font-weight:' + str(_peso) + ';font-style:' + _estilo + '}\n')
if _faces:
    extra = _faces + '.flow{font-family:"Minion Pro Cond","Crimson Pro",Georgia,serif!important;font-size:17.04px!important;letter-spacing:-.015em}\n' + extra
# Todas as fotos, inclusive a de abertura, com cantos arredondados no raio do estilo de objeto "Frame Box de foto 2026"
# (5 pt, 7,74 px na prova), como no InDesign (23/11 e 26/11/2026; abertura corrigida na v18, 30/11/2026).
# Intertítulo sem palavra sozinha na última linha (text-wrap: balance, mais espaço inseparável entre as duas últimas palavras).
extra = '.ph>img,.ph.opener>img{border-radius:7.74px!important}.ph .qr img{border-radius:0!important}\n.flow h4{text-wrap:balance}\n.page>figure.ph:not(.opener){margin-bottom:8px!important}\n.page>figure.nxtab[data-vaga="tabela"]{margin-bottom:6px!important}\n.page .flow h4{margin:var(--lin) 0 0!important;position:relative;top:calc(var(--lin)*-.35)}\n.page .flow>h4:first-child{margin-top:0!important;top:0!important}\n.page .flow h4.topo{top:0!important}\n' + extra
if extra:
    head = head.replace('</style></head>', extra + '\n</style></head>', 1)

corpo = Path('corpo.html').read_text(encoding='utf8')
corpo = corpo.replace('{{SELO}}', selo).replace('{{LOGO}}', logo)


def peca(m):
    sobre, nome = m.group(1), m.group(2)
    f = Path('graficos') / f'{nome}.html'
    if not f.exists():
        raise SystemExit(f'peça não encontrada: {f}')
    h = f.read_text(encoding='utf8')
    if sobre:   # peça ligeiramente sobre a foto de abertura, alinhada à última coluna da direita
        h = h.replace('class="nxtab"', 'class="nxtab sobre"', 1)
    return h


corpo = re.sub(r'\{\{(sobre:)?([a-z0-9\-]+)\}\}', peca, corpo)
nota = Path('nota.html').read_text(encoding='utf8').strip()
secoes = Path('secoes.html').read_text(encoding='utf8')
texto = Path('texto.html').read_text(encoding='utf8').strip()
# Hifenização em português (o Chromium não traz dicionário pt-BR): hífens discricionários (U+00AD), que o InDesign
# também lê como hífen opcional, como na hifenização dos estilos da base V5.
import pyphen
_hif = pyphen.Pyphen(lang='pt_BR', left=2, right=3)
def _hifeniza(trecho):
    return re.sub(r'(?<![-\w])[A-Za-zÀ-ÿ][a-zà-ÿ]{6,}(?![-\w])', lambda w: _hif.inserted(w.group(0), hyphen='\u00ad'), trecho)
texto = re.sub(r'>([^<]+)<', lambda mm: '>' + _hifeniza(mm.group(1)) + '<', texto)
texto = re.sub(r'<h4>.*?</h4>', lambda mm: mm.group(0).replace('\u00ad',''), texto, flags=re.S)
texto = re.sub(r'(<h4>[^<]*?) (\S+</h4>)', lambda mm: mm.group(1) + '\u00a0' + mm.group(2), texto)
html = head + '<div class="wrap" lang="pt-BR">' + nota + '\n' + corpo + '\n' + secoes + '</div>\n' + texto + tail


def revisar_texto(corpo: str, texto: str) -> list[str]:
    """Avisos de revisão (regras da produção, 30/11/2026). Só avisa; quem corrige é o texto."""
    limpa = lambda t: re.sub(r'<[^>]+>', '', t).replace('\u00ad', '').strip()
    artigo = re.compile(r'^(O|A|Os|As|Um|Uma|Uns|Umas)\s', re.I)
    avisos = []
    pecas = ([('título', m) for m in re.findall(r'<h1[^>]*>(.*?)</h1>', corpo, re.S)]
             + [('linha fina', m) for m in re.findall(r'<p class="fina[^"]*"[^>]*>(.*?)</p>', corpo, re.S)]
             + [('legenda', m) for m in re.findall(r'class="(?:leg|legenda)[^"]*"[^>]*>(.*?)</(?:span|p|div|figcaption)>', corpo, re.S)]
             + [('intertítulo', m) for m in re.findall(r'<h4[^>]*>(.*?)</h4>', texto, re.S)])
    for tipo, m in pecas:
        t = limpa(m)
        if artigo.match(t):
            avisos.append(f'{tipo} começa com artigo: "{t[:70]}"')
    for m in re.finditer(r'([^.>]{0,70}):\s*(?:</p>\s*<p[^>]*>\s*)?(?:<span[^>]*>)?\s*[“"]', texto):
        avisos.append(f'dois-pontos antes de aspa: "...{limpa(m.group(1))[-60:]}:"')
    if 'class="mont' in texto:
        avisos.append('aspa montada (span.mont) no texto: retire só a fala, sem reescrever os parágrafos vizinhos (limpeza mínima, 01/12/2026)')
    for m in re.finditer(r'<p[^>]*>((?:(?!</p>).)*?(?:avalia|afirma|explica|diz|destaca|ressalta|defende|aposta|acredita)(?: que)?[:,]?\s*)</p>\s*(?=<(?:p|h4)[^>]*>\s*(?!<span[^>]*>\s*[“"]|[“"]))', texto, re.S):
        avisos.append(f'parágrafo anuncia fala que não vem (corte só essa frase): "...{limpa(m.group(1))[-60:]}"')
    if re.search(r'class="by[" ]', corpo):
        avisos.append('assinatura de repórter (p.by) no começo da matéria: retire (orientação da Kamila, 30/11/2026)')
    if 'vaga-aspa' in texto or 'vaga-aspa' in corpo:
        avisos.append('sobrou vaga de aspa a colher (p.vaga-aspa): retire só a vaga e reencaixe o texto')
    for m in re.findall(r'<p class="src[^"]*"[^>]*>\s*Fonte:\s*(.*?)</p>', corpo, re.S):
        t = re.sub(r'\([^)]*\)', '', limpa(m))
        primeira = re.split(r'\.\s+(?=[A-ZÀ-Ú*])', t, maxsplit=1)[0]
        partes = [x.strip(' .') for x in re.split(r';|,|\s+e\s+', primeira)]
        partes = [x for x in partes if x and not re.match(r'(via|com dados|a partir|segundo|por meio)\b', x, re.I)]
        if len(partes) > 1:
            avisos.append(f'"Fonte:" com mais de uma fonte, use "Fontes:": "{limpa(m)[:70]}"')
    return avisos


for _aviso in revisar_texto(corpo, texto):
    print('REVISAR:', _aviso)
Path('capitulo.html').write_text(html, encoding='utf8')
print('capitulo.html', len(html))
