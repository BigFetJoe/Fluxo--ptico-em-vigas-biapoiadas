"""
Monta o .docx da versão de entrega a partir do Markdown, com os estilos do template Springer
(paper-template-5.doc) herdados do .docx do artigo-irmão, que foi feito sobre esse template
(mesmos estilos, página A4 e margens). Não há Word/LibreOffice na máquina para editar o .doc
diretamente; para entregar em .doc, abrir o .docx no Word e "Salvar como" .doc.

Uso:
    python montar_docx.py ARTIGO.md BASE_ESTILOS.docx SAIDA.docx

Só biblioteca padrão. Do pacote-base aproveita estilos, numeração, tema, fontes, configurações e
a seção (página/margens); descarta corpo, figuras e comentários.
"""
import datetime
import html
import os
import re
import struct
import sys
import zipfile

LARGURA_TWIPS = 11906 - 2665 - 2608          # largura útil da página (pgSz − margens)
EMU_POR_TWIP = 635
LARGURA_EMU = LARGURA_TWIPS * EMU_POR_TWIP
FRACAO_FIG = {'Fig3': 0.55, 'Fig4': 0.55}     # demais figuras: largura total


def esc(t):
    return html.escape(t, quote=False)


def run(texto, b=False, i=False, sup=False, sub=False):
    rpr = ''.join(['<w:b/>' if b else '', '<w:i/>' if i else '',
                   '<w:vertAlign w:val="superscript"/>' if sup else '',
                   '<w:vertAlign w:val="subscript"/>' if sub else ''])
    rpr = f'<w:rPr>{rpr}</w:rPr>' if rpr else ''
    return f'<w:r>{rpr}<w:t xml:space="preserve">{esc(texto)}</w:t></w:r>'


def runs_inline(texto):
    """**negrito**, *itálico* e G_y (índice de uma letra) → runs."""
    out = []
    for parte in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|[A-Za-z]_[a-z0-9])', texto):
        if not parte:
            continue
        if parte.startswith('**'):
            out.append(run(parte[2:-2], b=True))
        elif parte.startswith('*') and len(parte) > 2:
            out.append(run(parte[1:-1], i=True))
        elif re.fullmatch(r'[A-Za-z]_[a-z0-9]', parte):
            out.append(run(parte[0], i=True) + run(parte[2], i=True, sub=True))
        else:
            out.append(run(parte))
    return ''.join(out)


def par(estilo, conteudo, extra_ppr=''):
    ps = f'<w:pStyle w:val="{estilo}"/>' if estilo else ''
    return f'<w:p><w:pPr>{ps}{extra_ppr}</w:pPr>{conteudo}</w:p>'


def autores(linha):
    """'**Nome**² [orcid], **Nome**¹ [orcid] and ...' → runs com sobrescritos."""
    out = []
    pedacos = re.findall(r'\*\*([^*]+)\*\*([¹²³⁴]+)\s*\[([0-9X-]+)\]([^*]*)', linha)
    sup = {'¹': '1', '²': '2', '³': '3', '⁴': '4'}
    for nome, marca, orcid, sep in pedacos:
        out.append(run(nome))
        out.append(run(''.join(sup[c] for c in marca) + '[' + orcid + ']', sup=True))
        if sep.strip():
            out.append(run(sep.rstrip() + ' ' if sep.strip() == ',' else ' ' + sep.strip() + ' '))
    return ''.join(out)


def png_tamanho(caminho):
    with open(caminho, 'rb') as f:
        cab = f.read(24)
    return struct.unpack('>II', cab[16:24])


def figura(rid, n, caminho, nome, rid_svg=None):
    w, h = png_tamanho(caminho)
    chave = os.path.basename(caminho).split('_')[0]
    cx = int(LARGURA_EMU * FRACAO_FIG.get(chave, 1.0))
    cy = int(cx * h / w)
    return (f'<w:p><w:pPr><w:pStyle w:val="figure"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:effectExtent l="0" t="0" r="0" b="0"/><wp:docPr id="{n}" name="Picture {n}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="0" name="{esc(nome)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}">{svg_ext(rid_svg)}</a:blip><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr bwMode="auto"><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')


def svg_ext(rid_svg):
    """Versão vetorial (SVG) com o PNG como alternativa, como o Word 2016+ grava."""
    if not rid_svg:
        return ''
    return ('<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}">'
            f'<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{rid_svg}"/>'
            '</a:ext></a:extLst>')


def tabela(linhas):
    celulas = [[c.strip() for c in l.strip().strip('|').split('|')] for l in linhas
               if not re.fullmatch(r'\|?[\s:|-]+\|?', l.strip())]
    ncol = len(celulas[0])
    # largura ∝ maior célula do corpo (que não deve quebrar) ou maior PALAVRA do cabeçalho
    # (o cabeçalho pode quebrar entre palavras), + folga das margens da célula
    peso = [max(max(len(r[j]) for r in celulas[1:]), max(len(w) for w in celulas[0][j].split())) + 5
            for j in range(ncol)]
    larg = [int(LARGURA_TWIPS * p / sum(peso)) for p in peso]
    xml = ['<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/><w:tblBorders>'
           '<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
           '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders>'
           '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr><w:tblGrid>']
    xml += [f'<w:gridCol w:w="{w}"/>' for w in larg]
    xml.append('</w:tblGrid>')
    for k, r in enumerate(celulas):
        xml.append('<w:tr><w:trPr><w:jc w:val="center"/></w:trPr>')
        for j, c in enumerate(r):
            borda = ('<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tcBorders>'
                     if k == 0 else '')
            conteudo = run(c, b=True) if k == 0 else runs_inline(c)
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{larg[j]}" w:type="dxa"/>{borda}</w:tcPr>'
                       f'{par("tablecell", conteudo, "<w:keepNext/>" if k < len(celulas) - 1 else "")}</w:tc>')
        xml.append('</w:tr>')
    xml.append('</w:tbl>')
    return ''.join(xml)


def m_r(t, italico=True):
    sty = '' if italico else '<m:rPr><m:sty m:val="p"/></m:rPr>'
    return (f'<m:r>{sty}<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
            f'<m:t xml:space="preserve">{esc(t)}</m:t></m:r>')


def m_sub(base, indice):
    return f'<m:sSub><m:e>{m_r(base)}</m:e><m:sub>{m_r(indice, False)}</m:sub></m:sSub>'


def equacao_1():
    """y = m + (g_{−1} − g_{+1}) / (2(g_{−1} − 2g_0 + g_{+1}))   (1)"""
    num = m_sub('g', '−1') + m_r('−', False) + m_sub('g', '+1')
    den = (m_r('2(', False) + m_sub('g', '−1') + m_r('−2', False) + m_sub('g', '0') + m_r('+', False)
           + m_sub('g', '+1') + m_r(')', False))
    omath = (f'<m:oMath>{m_r("y")}{m_r("=", False)}{m_r("m")}{m_r("+", False)}'
             f'<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f></m:oMath>')
    tabs = (f'<w:tabs><w:tab w:val="center" w:pos="{LARGURA_TWIPS // 2}"/>'
            f'<w:tab w:val="right" w:pos="{LARGURA_TWIPS}"/></w:tabs>')
    return f'<w:p><w:pPr><w:pStyle w:val="equation"/>{tabs}</w:pPr><w:r><w:tab/></w:r>{omath}<w:r><w:tab/><w:t>(1)</w:t></w:r></w:p>'


def corpo_de(md, pasta_md):
    linhas = md.splitlines()
    out, imagens = [], []
    prox_p1a = True
    i = 0
    while i < len(linhas):
        l = linhas[i].rstrip()
        if not l:
            i += 1
            continue
        if l.startswith('# '):
            out.append(par('papertitle', run(l[2:])))
        elif l.startswith('**') and '[' in l and re.search(r'\d{4}-\d{4}', l):
            out.append(par('author', autores(l)))
        elif l[0] in '¹²³' or l.startswith('Corresponding author'):
            if l[0] in '¹²³':
                out.append(par('address', run({'¹': '1', '²': '2', '³': '3'}[l[0]], sup=True) + run(l[1:])))
            else:
                out.append(par('address', run(l)))
        elif l.startswith('**Abstract.**'):
            out.append(par('abstract', run('Abstract.', b=True) + run(l[len('**Abstract.**'):])))
        elif l.startswith('**Keywords:**'):
            out.append(par('keywords', run('Keywords:', b=True) + run(l[len('**Keywords:**'):])))
        elif l.startswith('### '):
            out.append(par('heading2', run(l[4:])))
            prox_p1a = True
        elif l.startswith('## '):
            out.append(par('heading1', run(l[3:])))
            prox_p1a = True
        elif l.startswith('$$'):
            out.append(equacao_1())
            prox_p1a = True
        elif l.startswith('!['):
            caminho = os.path.join(pasta_md, re.search(r'\((.*?)\)', l).group(1))
            imagens.append(caminho)
            k = len(imagens)
            tem_svg = os.path.exists(os.path.splitext(caminho)[0] + '.svg')
            out.append(figura(f'rId{100 + k}', k, caminho, os.path.basename(caminho), f'rId{200 + k}' if tem_svg else None))
        elif re.match(r'\*\*Fig\. \d+\.\*\*', l):
            rot = re.match(r'\*\*(Fig\. \d+\.)\*\*', l).group(1)
            out.append(par('figurecaption', run(rot, b=True) + runs_inline(l[len(rot) + 4:]),
                           '<w:jc w:val="center"/>' if len(l) < 110 else ''))
            prox_p1a = True
        elif re.match(r'\*\*Table \d+\.\*\*', l):
            rot = re.match(r'\*\*(Table \d+\.)\*\*', l).group(1)
            out.append(par('tablecaption', run(rot, b=True) + runs_inline(l[len(rot) + 4:])))
        elif l.startswith('|'):
            bloco = []
            while i < len(linhas) and linhas[i].startswith('|'):
                bloco.append(linhas[i])
                i += 1
            out.append(tabela(bloco))
            prox_p1a = True
            continue
        elif re.match(r'\d+\. ', l) and out and ('References' in out[-1] or 'referenceitem' in out[-1]):
            num, txt = l.split(' ', 1)
            out.append(f'<w:p><w:pPr><w:pStyle w:val="referenceitem"/><w:tabs><w:tab w:val="left" w:pos="357"/></w:tabs></w:pPr>'
                       f'<w:r><w:t>{esc(num)}</w:t></w:r><w:r><w:tab/></w:r>{runs_inline(txt)}</w:p>')
        else:
            out.append(par('p1a' if prox_p1a else None, runs_inline(l)))
            prox_p1a = False
        i += 1
    return ''.join(out), imagens


def main(md_path, base_docx, saida):
    md = open(md_path, encoding='utf-8').read()
    corpo, imagens = corpo_de(md, os.path.dirname(os.path.abspath(md_path)))
    zin = zipfile.ZipFile(base_docx)
    doc = zin.read('word/document.xml').decode('utf-8')
    cabeca = doc[:doc.index('<w:body>') + len('<w:body>')]
    sect = doc[doc.rindex('<w:sectPr'):doc.rindex('</w:body>')]
    novo_doc = cabeca + corpo + sect + '</w:body></w:document>'

    descartar = {'word/comments.xml', 'word/commentsExtended.xml', 'word/commentsIds.xml',
                 'word/commentsExtensible.xml', 'word/people.xml'}
    tipos_desc = ('comments', 'commentsExtended', 'commentsIds', 'commentsExtensible', 'people', '/image')
    rels = zin.read('word/_rels/document.xml.rels').decode('utf-8')
    rels = re.sub(r'<Relationship [^>]*Type="[^"]*(?:%s)"[^>]*/>' % '|'.join(re.escape(t) for t in tipos_desc), '', rels)
    novas = ''.join(f'<Relationship Id="rId{100 + k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                    f'Target="media/fig{k}.png"/>' for k in range(1, len(imagens) + 1))
    novas += ''.join(f'<Relationship Id="rId{200 + k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                     f'Target="media/fig{k}.svg"/>' for k, c in enumerate(imagens, 1)
                     if os.path.exists(os.path.splitext(c)[0] + '.svg'))
    rels = rels.replace('</Relationships>', novas + '</Relationships>')
    tipos = zin.read('[Content_Types].xml').decode('utf-8')
    tipos = re.sub(r'<Override PartName="/word/(?:comments|commentsExtended|commentsIds|commentsExtensible|people)\.xml"[^>]*/>', '', tipos)
    if 'Extension="svg"' not in tipos:
        tipos = tipos.replace('<Default Extension="png"', '<Default Extension="svg" ContentType="image/svg+xml"/><Default Extension="png"')
    core = zin.read('docProps/core.xml').decode('utf-8')
    titulo = re.search(r'^# (.+)$', md, re.M).group(1)
    core = re.sub(r'<dc:title>.*?</dc:title>', f'<dc:title>{esc(titulo)}</dc:title>', core)
    autor = 'João Manoel Borges de Souza'
    agora = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    core = re.sub(r'<dc:creator>.*?</dc:creator>', f'<dc:creator>{autor}</dc:creator>', core)
    core = re.sub(r'<dc:description>.*?</dc:description>', '<dc:description></dc:description>', core)
    core = re.sub(r'<cp:lastModifiedBy>.*?</cp:lastModifiedBy>', f'<cp:lastModifiedBy>{autor}</cp:lastModifiedBy>', core)
    core = re.sub(r'<cp:revision>.*?</cp:revision>', '<cp:revision>1</cp:revision>', core)
    core = re.sub(r'(<dcterms:(?:created|modified)[^>]*>).*?(</dcterms:)', lambda m: m.group(1) + agora + m.group(2), core)
    # app.xml próprio: sem título nem estatísticas herdados do arquivo-base (o Word recalcula ao salvar)
    app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
           'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
           '<Template>Normal</Template><Application>Microsoft Office Word</Application><DocSecurity>0</DocSecurity>'
           '<ScaleCrop>false</ScaleCrop><LinksUpToDate>false</LinksUpToDate><SharedDoc>false</SharedDoc>'
           '<HyperlinksChanged>false</HyperlinksChanged><AppVersion>16.0000</AppVersion></Properties>')
    # controle de alterações desligado (vinha ligado no arquivo-base)
    settings = re.sub(r'<w:trackRevisions[^>]*/>', '', zin.read('word/settings.xml').decode('utf-8'))

    with zipfile.ZipFile(saida, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            n = item.filename
            if n in descartar or n.startswith('word/media/'):
                continue
            if n == 'word/document.xml':
                dados = novo_doc.encode('utf-8')
            elif n == 'word/_rels/document.xml.rels':
                dados = rels.encode('utf-8')
            elif n == '[Content_Types].xml':
                dados = tipos.encode('utf-8')
            elif n == 'docProps/core.xml':
                dados = core.encode('utf-8')
            elif n == 'docProps/app.xml':
                dados = app.encode('utf-8')
            elif n == 'word/settings.xml':
                dados = settings.encode('utf-8')
            else:
                dados = zin.read(n)
            zout.writestr(item, dados)
        for k, caminho in enumerate(imagens, 1):
            zout.write(caminho, f'word/media/fig{k}.png')
            svg = os.path.splitext(caminho)[0] + '.svg'
            if os.path.exists(svg):
                zout.write(svg, f'word/media/fig{k}.svg')
    print(f'{saida}: {len(imagens)} figuras, {corpo.count("<w:tbl>")} tabelas, {corpo.count("<w:p>")} parágrafos')


if __name__ == '__main__':
    main(*sys.argv[1:4])
