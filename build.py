# -*- coding: utf-8 -*-
"""Gera o workbook digital da Turma dos Grupos de Trabalho da VIGOV (Liderar na Complexidade).
   python3 build.py            -> site do participante em docs/
   python3 build.py professor  -> arquivo único da versão do professor em professor/
"""
import sys, os, base64, html, json, shutil, re

RAIZ = os.path.dirname(os.path.abspath(__file__))
_c = json.load(open(os.path.join(RAIZ, "conteudo.json"), encoding="utf-8"))
ENCONTROS, CAMINHO = _c["encontros"], _c["caminho"]
_n = os.path.join(RAIZ, "professor_notas.json")
if os.path.exists(_n):
    _notas = json.load(open(_n, encoding="utf-8"))
    for _e in ENCONTROS:
        for _b in _e["blocos"]:
            for _i in _b["itens"]:
                _i.update(_notas.get(_i.get("id"), {}))

PROF = len(sys.argv) > 1 and sys.argv[1] == "professor"
VERSAO_PROF = 2
CURSO = "Liderar na Complexidade"
TURMA = "CAIXA · VIGOV · Turma dos Grupos de Trabalho"
CSS = open(os.path.join(RAIZ, "src", "estilo.css"), encoding="utf-8").read()
JS = "\n".join(open(os.path.join(RAIZ, "src", f), encoding="utf-8").read() for f in ("app.js", "conta.js", "duvidas.js"))
PAINEL_JS = open(os.path.join(RAIZ, "src", "painel.js"), encoding="utf-8").read()
API = open(os.path.join(RAIZ, "api.txt"), encoding="utf-8").read().strip() if os.path.exists(os.path.join(RAIZ, "api.txt")) else ""
ICON_DIR = os.path.join(RAIZ, "src", "icons")
e = html.escape

# Slides em PDF de cada encontro: entram só depois do encontro (o repositório é público e os slides trazem as respostas).
SLIDES = {1: None, 2: None}
FOTO_ENC = {1: "e1.jpg", 2: "e2.jpg"}
IC_ENC = {1: "rocket", 2: "flask-conical"}
IC_BLOCO = {"Abertura": "door-open", "Retomada": "refresh-cw", "Prontidão da solução": "rocket", "Proposta de valor": "target",
            "Escolha do módulo": "vote", "Quadro do Experimento": "flask-conical", "Módulo escolhido": "compass", "Plano de aplicação": "footprints"}
# Estações do caminho em cada encontro (a estação 2 atravessa os dois).
ESTACOES = {1: (1, 2), 2: (2, 3, 4, 5)}


def img_url(nome):
    if PROF:
        return "data:image/jpeg;base64," + base64.b64encode(open(os.path.join(RAIZ, "src", "img", nome), "rb").read()).decode()
    return f"img/{nome}"


def icone(nome, cor="#FFFFFF", tam=28, sw=1.8):
    t = open(os.path.join(ICON_DIR, nome + ".svg"), encoding="utf-8").read()
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = t.replace('width="24"', f'width="{tam}"', 1).replace('height="24"', f'height="{tam}"', 1)
    return t.replace('stroke="currentColor"', f'stroke="{cor}"').replace('stroke-width="2"', f'stroke-width="{sw}"').replace("\n", "")


def materiais_html(enc):
    n = enc["n"]
    if enc.get("miro"):
        miro = (f'<a class="mat" href="{enc["miro"]}" target="_blank" rel="noopener">'
                f'<span class="disco" style="--tom:{enc["tom"]}">{icone("layout-grid")}</span>'
                f'<span><span class="mat__k">QUADRO {n} DO MIRO</span><b>Abrir o quadro do Miro</b><i>Todas as áreas do encontro, com as instruções de cada atividade</i></span></a>')
    else:
        miro = (f'<div class="mat mat--espera"><span class="disco" style="--tom:#9A8F86">{icone("layout-grid")}</span>'
                f'<span><span class="mat__k">QUADRO {n} DO MIRO</span><b>Disponível antes do encontro</b><i>O link também chega no chat, no início do encontro</i></span></div>')
    if PROF:
        return f'<h3>Materiais do encontro</h3><div class="mats">{miro}</div>'
    arq = SLIDES.get(n)
    if arq:
        sl = (f'<a class="mat" href="materiais/{arq}" download>'
              f'<span class="disco" style="--tom:{enc["tom"]}">{icone("presentation")}</span>'
              f'<span><span class="mat__k">SLIDES DO ENCONTRO {n} · PDF</span><b>Baixar os slides</b><i>O arquivo completo do encontro, para consulta e estudo</i></span></a>')
    else:
        sl = (f'<div class="mat mat--espera"><span class="disco" style="--tom:#9A8F86">{icone("presentation")}</span>'
              f'<span><span class="mat__k">SLIDES DO ENCONTRO {n} · PDF</span><b>Disponíveis ao fim do encontro</b><i>O arquivo entra aqui no mesmo dia, depois das 17h</i></span></div>')
    return f'<h3>Materiais do encontro</h3><div class="mats">{miro}{sl}</div>'


def campo(c):
    k, tipo = c["k"], c.get("tipo", "area")
    rot = f'<label for="{k}"><b>{e(c["rotulo"])}</b></label>' if c.get("rotulo") else ""
    dica = f'<p class="dica">{e(c["dica"])}</p>' if c.get("dica") else ""
    if tipo == "area":
        corpo = f'<textarea id="{k}" data-k="{k}" rows="{c.get("linhas", 3)}" placeholder="{e(c.get("ph", ""))}"></textarea>'
    elif tipo == "texto":
        corpo = f'<input type="text" id="{k}" data-k="{k}" placeholder="{e(c.get("ph", ""))}">'
    elif tipo == "escolha":
        ops = "".join(f"<option>{e(o)}</option>" for o in [""] + c["opcoes"])
        corpo = f'<select id="{k}" data-k="{k}">{ops}</select>'
    elif tipo == "espelho":
        vz = c.get("vazio", "Ainda sem registro.")
        return (f'<div class="campo espelho"><label><b>{e(c["rotulo"])}</b></label>{dica}'
                f'<div class="espelho__v" data-espelho="{c["de"]}" data-vazio="{e(vz)}">{e(vz)}</div></div>')
    elif tipo == "escolhas":  # várias afirmações com a mesma escala
        linhas = "".join(
            f'<li><span>{e(s)}</span><select data-k="{k}.{i}" aria-label="{e(s)}">'
            + "".join(f"<option>{e(o)}</option>" for o in [""] + c["opcoes"]) + "</select></li>"
            for i, s in enumerate(c["itens"]))
        corpo = f'<ol class="associar escolhas">{linhas}</ol>'
    elif tipo == "associar":
        linhas = "".join(
            f'<li><span>{e(s)}</span><select data-k="{k}.{i}" data-gab="{e(g)}" aria-label="{e(s)}">'
            + "".join(f"<option>{e(o)}</option>" for o in [""] + c["opcoes"]) + "</select></li>"
            for i, (s, g) in enumerate(c["pares"]))
        corpo = f'<ol class="associar">{linhas}</ol><button type="button" class="btn btn--sec" data-conferir>Conferir as respostas</button>'
    return f'<div class="campo">{rot}{dica}{corpo}</div>'


def caixa_duvida(atividade, rotulo="Perguntar ao Gino Terentim sobre esta atividade"):
    return (f'<div class="duvidas" data-duvida="{e(atividade)}"><p class="mentor"><button type="button" class="btn btn--mentor" data-duvida-abrir>{rotulo}</button></p>'
            '<div class="duvidas__form" hidden><label class="duvidas__l">A sua dúvida para o Gino Terentim<textarea rows="4" placeholder="Escreva a dúvida com o contexto do seu GT. Use o papel das pessoas, e não o nome."></textarea></label>'
            '<div class="duvidas__acoes"><button type="button" class="btn" data-duvida-enviar>Enviar a dúvida</button><button type="button" class="btn btn--sec" data-duvida-cancelar>Cancelar</button></div></div>'
            '<p class="duvidas__msg" aria-live="polite"></p><div class="duvidas__lista"></div></div>')


def bloco_html(b, enc):
    o = f'<section class="bloco" id="{b["id"]}" style="--tom:{b["tom"]}">'
    o += f'<div class="eyebrow"><span>{e(b["num"])} · {e(b["nome"].upper())}</span><i></i></div>'
    ic = IC_BLOCO.get(b["nome"])
    o += (f'<div class="bloco__t"><span class="disco">{icone(ic)}</span><h2>{b["titulo"]}</h2></div>' if ic else f'<h2>{b["titulo"]}</h2>')
    if b.get("pergunta"):
        o += f'<p class="pergunta">{e(b["pergunta"])}</p>'
    if b.get("capaz"):
        o += '<div class="capaz"><b>Ao término deste bloco, você será capaz de:</b><ol>' + "".join(f"<li>{e(x)}</li>" for x in b["capaz"]) + "</ol></div>"
    for it in b["itens"]:
        t = it["t"]
        if t == "conceito":
            o += f'<article class="conceito"><h3>{e(it["titulo"])}</h3>{it["html"]}'
            if it.get("fonte"):
                o += f'<p class="fonte">Fonte: {e(it["fonte"])}</p>'
            o += "</article>"
        elif t == "regua":
            o += f'<article class="regua"><h3>{e(it["titulo"])}</h3>{it["html"]}</article>'
        elif t == "atividade":
            meta = "".join(f"<div><span>{e(a)}</span><b>{e(v)}</b></div>" for a, v in it["meta"])
            passos = "".join(f"<li>{p}</li>" for p in it["passos"])
            o += f'<article class="atividade" id="{it["id"]}"><div class="atividade__cab"><span class="selo">ATIVIDADE · {e(it["tempo"])}</span>'
            if it.get("area"):
                if enc.get("miro"):
                    o += f'<a class="selo selo--miro" href="{enc["miro"]}" target="_blank" rel="noopener">Miro · {e(it["area"])}</a>'
                else:
                    o += f'<span class="selo selo--miro">Miro · {e(it["area"])}</span>'
            o += f'</div><h3>{e(it["titulo"])}</h3>'
            if it.get("perg"):
                o += f'<p class="pergunta pergunta--at">{e(it["perg"])}</p>'
            o += f'<ol class="passos">{passos}</ol><div class="meta">{meta}</div>'
            if it.get("exemplo"):
                o += f'<div class="exemplo"><span>EXEMPLO, APENAS ILUSTRATIVO</span>{it["exemplo"]}</div>'
            o += '<div class="registro"><span class="registro__t">O SEU REGISTRO</span>' + "".join(campo(c) for c in it["campos"]) + "</div>"
            if it.get("pontos"):
                o += '<details class="pontos"><summary>Os pontos que não podem faltar</summary><ul>' + "".join(f"<li>{p}</li>" for p in it["pontos"]) + "</ul></details>"
            if PROF:
                o += '<div class="prof"><span>VERSÃO DO PROFESSOR · CONDUÇÃO</span><ul>' + "".join(f"<li>{p}</li>" for p in it.get("conducao", [])) + "</ul>"
                if it.get("resposta"):
                    o += f'<div class="prof__resp"><b>Possível resposta</b>{it["resposta"]}</div>'
                if it.get("debrief"):
                    o += '<div class="prof__resp"><b>Perguntas de fechamento da atividade</b><ul>' + "".join(f"<li>{p}</li>" for p in it["debrief"]) + "</ul></div>"
                o += "</div>"
            else:
                o += caixa_duvida(it["titulo"].replace('"', ""))
            o += "</article>"
    return o + "</section>"


def _rota_path(xs, ys):
    d = f"M{xs[0]:.0f},{ys[0]}"
    for i in range(1, len(xs)):
        dx = xs[i] - xs[i - 1]
        d += (f" C{xs[0] + 0.35 * dx:.0f},{ys[0]} {xs[1] - 0.4 * dx:.0f},{ys[1]} {xs[1]:.0f},{ys[1]}" if i == 1 else f" S{xs[i] - 0.35 * dx:.0f},{ys[i]} {xs[i]:.0f},{ys[i]}")
    return d


def caminho_html(enc_atual, grande=False):
    """As cinco estações dos dois encontros, ligadas por uma rota; cada estação abre o bloco no workbook do encontro."""
    xs = [(i + 0.5) * 1000 / 5 for i in range(5)]
    ys = [62 if i % 2 == 0 else 138 for i in range(5)]
    aqui = ESTACOES.get(enc_atual, ())
    feitas = tuple(n for n in range(1, 6) if aqui and n < min(aqui))
    o = f'<div class="rota{" rota--grande" if grande else ""}">'
    o += f'<svg class="rota__linha" viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true"><path d="{_rota_path(xs, ys)}"/></svg>'
    for n, nome, quando, tom, prod, link, ic in CAMINHO:
        cls = "aqui" if n in aqui else ("feito" if n in feitas else "")
        tag = "span" if PROF else "a"
        href = "" if PROF else f' href="{link}"'
        o += (f'<{tag} class="parada {cls}" style="--tom:{tom}"{href}>'
              f'<span class="parada__foto" style="background-image:url({img_url(f"p{n}.jpg")})"><span class="parada__n">{n}</span><span class="parada__ic">{icone(ic, tam=22)}</span></span>'
              f'<span class="parada__k">{e(quando.upper())}</span><b>{e(nome)}</b><em>{e(prod)}</em>'
              f'<small class="parada__c">{"Você está aqui" if n in aqui and len(aqui) == 1 else ""}</small></{tag}>')
    o += ('<div class="rota__fases"><span style="grid-column:span 2" data-parada="1">Encontro 1 <small data-cont></small></span>'
          '<span style="grid-column:span 3" data-parada="2">Encontro 2 <small data-cont></small></span></div>')
    return o + "</div>"


def menu_encontros():
    o = '<details class="nav-enc" data-nav-enc><summary>Encontros</summary><div class="nav-enc__lista">'
    for enc in ENCONTROS:
        n = enc["n"]
        nome = re.sub(r"<[^>]+>", "", enc["titulo"])
        o += f'<a href="e{n}.html"><span class="nav-enc__n" style="--tom:{enc["tom"]}">{n}</span><span><b>Encontro {n}</b><i>{e(nome)}</i></span></a>'
    return o + "</div></details>"


def pagina(titulo, corpo, pg, fontes_css, extra_js="", nav=None, rodape=None, enc=None):
    if nav is None:
        nav = "" if PROF else ('<nav class="nav"><a href="index.html">Meu mapa</a>' + menu_encontros() +
                               '<a href="mentoria.html">Mentoria</a></nav><span class="conta" data-conta></span>')
    n_enc = enc if enc is not None else (int(pg[1:]) if pg.startswith("e") and pg[1:].isdigit() else 0)
    cfg = "" if PROF else f'<script>window.WB={{api:{json.dumps(API)},encontro:{n_enc}}};</script>'
    selo = '<span class="selo-prof">VERSÃO DO PROFESSOR</span>' if PROF else ""
    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)}</title><meta name="robots" content="noindex">
<style>{fontes_css}{CSS}</style></head>
<body data-pg="{pg}">
<header class="topo"><a class="marca" href="{'#' if PROF else 'index.html'}"><img src="{MARCA}" alt=""><span><b>GINO TERENTIM</b><i>RETHINKING LEARNING</i></span></a>{selo}{nav}</header>
<main>{corpo}</main>
<footer class="rodape"><span>{rodape or (CURSO + " · Turma dos Grupos de Trabalho da VIGOV · CAIXA")}</span><span>Rethinking Learning</span></footer>
{cfg}<script>{JS}{extra_js}</script></body></html>"""


def barra():
    return ('<div class="aviso-conta" data-aviso-conta hidden><b>Entre com o seu e-mail para gravar as respostas na sua página do curso.</b> Sem entrar, elas ficam só neste navegador. <a class="btn" href="index.html">Entrar</a></div>'
            '<div class="barra"><span class="barra__s" data-salvo>As respostas ficam gravadas na sua página do curso.</span>'
            '<button type="button" class="btn btn--sec" data-exportar>Exportar as minhas respostas</button>'
            '<button type="button" class="btn btn--sec" data-imprimir>Imprimir ou salvar em PDF</button></div>')


def encontro_html(enc):
    n = enc["n"]
    o = (f'<section class="capa capa--foto" style="--tom:{enc["tom"]};--foto:url({img_url(FOTO_ENC[n])})"><p class="capa__k">ENCONTRO {n} DE 2 · {e(enc["data"].upper())}</p>'
         f'<h1>{enc["titulo"]}</h1><p class="capa__l">{e(enc["lede"])}</p></section>')
    o += '<section class="bloco bloco--abre">' + materiais_html(enc)
    o += '<div class="capaz"><b>Ao término deste encontro, os participantes serão capazes de:</b><ol>' + "".join(f"<li>{e(x)}</li>" for x in enc["capaz"]) + "</ol></div>"
    o += "<h3>Onde estamos no caminho</h3>" + caminho_html(n)
    o += '<h3>Neste encontro</h3><ol class="indice">' + "".join(
        f'<li style="--tom:{b["tom"]}"><a href="#{b["id"]}"><b>{e(b["num"])}</b> {e(b["nome"])}</a><span>{e(b.get("constroi", ""))}</span></li>' for b in enc["blocos"]) + "</ol>"
    if not PROF:
        o += barra()
    o += "</section>"
    for b in enc["blocos"]:
        o += bloco_html(b, enc)
    if not PROF:
        o += '<section class="bloco">' + barra() + "</section>"
    return o


def fontes(inline):
    o = ""
    for peso, arq in ((400, "Poppins-Regular.ttf"), (500, "Poppins-Medium.ttf"), (700, "Poppins-Bold.ttf")):
        src = (f"url(data:font/ttf;base64,{base64.b64encode(open(os.path.join(RAIZ, 'src', 'fonts', arq), 'rb').read()).decode()})" if inline else f"url(fonts/{arq})")
        o += f"@font-face{{font-family:Poppins;font-weight:{peso};src:{src} format('truetype');font-display:swap}}"
    return o


if PROF:
    MARCA = "data:image/png;base64," + base64.b64encode(open(os.path.join(RAIZ, "src", "logo-gt-mark.png"), "rb").read()).decode()
    corpo = (f'<section class="capa" style="--tom:#E5662C"><p class="capa__k">VERSÃO DO PROFESSOR · ENCONTROS 1 E 2 · {e(TURMA.upper())}</p>'
             f'<h1>Liderar na <em>Complexidade</em></h1><p class="capa__l">O mesmo workbook da turma, com a condução, as possíveis respostas e as perguntas de fechamento de cada atividade. '
             'Arquivo único, para uso fora da internet. Não publicar.</p></section>')
    for enc in ENCONTROS:
        corpo += encontro_html(enc)
    os.makedirs(os.path.join(RAIZ, "professor"), exist_ok=True)
    arq = os.path.join(RAIZ, "professor", f"LiderarComplexidade_GT-VIGOV_Workbook-Professor_v{VERSAO_PROF}.html")
    open(arq, "w", encoding="utf-8").write(pagina(f"{CURSO} · Workbook · Versão do professor", corpo, "prof", fontes(True)))
    print("professor ok:", arq)
else:
    MARCA = "logo-gt-mark.png"
    D = os.path.join(RAIZ, "docs")
    shutil.rmtree(D, ignore_errors=True); os.makedirs(os.path.join(D, "fonts"))
    for f in os.listdir(os.path.join(RAIZ, "src", "fonts")):
        shutil.copy(os.path.join(RAIZ, "src", "fonts", f), os.path.join(D, "fonts", f))
    shutil.copy(os.path.join(RAIZ, "src", "logo-gt-mark.png"), D)
    shutil.copytree(os.path.join(RAIZ, "src", "img"), os.path.join(D, "img"))
    if os.path.isdir(os.path.join(RAIZ, "src", "miro")):
        shutil.copytree(os.path.join(RAIZ, "src", "miro"), os.path.join(D, "miro"))
    if os.listdir(os.path.join(RAIZ, "src", "materiais")):
        shutil.copytree(os.path.join(RAIZ, "src", "materiais"), os.path.join(D, "materiais"), ignore=shutil.ignore_patterns(".gitkeep"))
    open(os.path.join(D, ".nojekyll"), "w").close()
    F = fontes(False)
    for enc in ENCONTROS:
        open(os.path.join(D, f"e{enc['n']}.html"), "w", encoding="utf-8").write(pagina(f"{CURSO} · Workbook · Encontro {enc['n']}", encontro_html(enc), f"e{enc['n']}", F))
    idx = (f'<section class="capa capa--foto" style="--tom:#E5662C;--foto:url(img/capa.jpg)"><p class="capa__k">{e(TURMA.upper())}</p>'
           '<h1>Liderar na <em>Complexidade</em></h1><p class="capa__l">A página de cada participante no curso. Aqui ficam as instruções de cada atividade, '
           'com o mesmo texto dos slides e do quadro do Miro, e o registro das suas respostas nos dois encontros.</p></section>')
    idx += ('<section class="entrada" data-entrada hidden><div class="entrada__f"><div class="eyebrow" style="--tom:#E5662C"><span>ACESSO · A SUA PÁGINA DO CURSO</span><i></i></div>'
            '<h2>Entre com o seu <em>e-mail</em></h2>'
            '<form novalidate><label for="f-email"><b>E-mail corporativo</b></label><input id="f-email" name="email" type="email" autocomplete="email" required placeholder="nome@caixa.gov.br">'
            '<label for="f-codigo"><b>Código de quatro números</b></label><input id="f-codigo" name="codigo" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="current-password" required placeholder="••••">'
            '<label for="f-nome"><b>Nome, no primeiro acesso</b></label><input id="f-nome" name="nome" type="text" autocomplete="name" placeholder="Nome e sobrenome">'
            '<button class="btn btn--grande" type="submit">Abrir a minha página</button><p class="entrada__aviso" data-aviso aria-live="polite"></p></form></div>'
            '<ol class="entrada__passos">'
            f'<li><span class="disco" style="--tom:#4D4E8A">{icone("mail")}</span><div><b>O seu e-mail</b><p>O mesmo endereço em todos os acessos: é ele que guarda a sua página.</p></div></li>'
            f'<li><span class="disco" style="--tom:#2F6B6F">{icone("key-round")}</span><div><b>Um código seu</b><p>No primeiro acesso, você escolhe quatro números. Nos acessos seguintes, o mesmo código abre a sua página, em qualquer aparelho.</p></div></li>'
            f'<li><span class="disco" style="--tom:#B5781E">{icone("map-pin")}</span><div><b>O seu registro, encontro a encontro</b><p>Cada resposta é gravada na sua página assim que você escreve, e volta inteira no Encontro 2.</p></div></li></ol></section>')
    idx += ('<section class="mapa-curso" data-mapa-curso><div class="mapa-curso__cab"><div><div class="eyebrow" style="--tom:#E5662C"><span>O CAMINHO DOS DOIS ENCONTROS</span><i></i></div>'
            '<h2><span data-ola-bloco hidden>Olá, <span data-ola></span>. </span>O seu <em>caminho</em></h2>'
            '<p>Dois encontros ao vivo de três horas, das 14h às 17h, horário de Brasília. Cinco estações, cada uma com um produto aplicado à entrega do seu GT; cada estação do mapa abre o bloco correspondente no workbook.</p></div>'
            f'<span class="rosa" aria-hidden="true">{icone("compass", "#C9A24D", 120, 1.1)}</span></div>' + caminho_html(0, True) +
            '<div class="cards3 cards3--claro"><div><b>Como usar</b><p>Abra o encontro do dia e registre as suas respostas à medida que cada atividade acontece. Sem conexão, o registro fica neste navegador e segue para a sua página na alteração seguinte.</p></div>'
            '<div><b>O fio entre os encontros</b><p>A entrega do seu GT acompanha o curso inteiro. O Encontro 2 parte da ficha, do perfil do cliente e das lacunas que você registrou no Encontro 1.</p></div>'
            '<div><b>Reserva dos seus dados</b><p>As respostas ficam na planilha privada da turma, aberta apenas ao Gino Terentim, e na sua página, protegida pelo seu código. Use o papel das pessoas, e não o nome.</p></div></div>'
            f'<a class="cartao cartao--mentor" href="mentoria.html" style="--tom:#2A211C"><span class="disco" style="--tom:#E5662C">{icone("messages-square")}</span><span><span class="cartao__k">DURANTE E DEPOIS DOS ENCONTROS</span><b>Dúvidas para o Gino Terentim</b><i>Pergunte sobre o método e as atividades; a resposta volta para a sua página e para o seu e-mail</i></span></a></section>')
    open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(pagina(f"{CURSO} · Workbook digital", idx, "index", F))
    m = ('<section class="capa" style="--tom:#E5662C"><p class="capa__k">DURANTE E DEPOIS DOS ENCONTROS</p><h1>Dúvidas para o <em>Gino Terentim</em></h1>'
         '<p class="capa__l">Pergunte sobre o método e sobre as atividades do curso. A dúvida chega ao Gino Terentim, e a resposta volta para a sua página do workbook e para o seu e-mail.</p></section>'
         '<section class="bloco bloco--abre"><div class="abas" role="tablist" aria-label="Dúvidas para o Gino Terentim">'
         f'<button type="button" class="aba" role="tab" id="aba-nova" aria-controls="painel-nova" aria-selected="true" data-aba="nova">{icone("message-square-plus", "currentColor", 22, 2)}Nova dúvida</button>'
         f'<button type="button" class="aba" role="tab" id="aba-enviadas" aria-controls="painel-enviadas" aria-selected="false" tabindex="-1" data-aba="enviadas">{icone("inbox", "currentColor", 22, 2)}Dúvidas enviadas<span class="selo-n" data-naolidas-aba hidden></span></button></div>'
         '<div class="aba__painel" role="tabpanel" id="painel-nova" aria-labelledby="aba-nova" data-painel-aba="nova">'
         '<h2>Como <em>perguntar</em></h2><ol class="passos">'
         '<li>Entre no workbook com o seu e-mail e o seu código de quatro números.</li>'
         '<li>Em cada atividade, use o botão <b>Perguntar ao Gino Terentim sobre esta atividade</b>. Para uma dúvida geral, use o botão abaixo.</li>'
         '<li>A resposta aparece na aba <b>Dúvidas enviadas</b> e junto da atividade, e chega no seu e-mail. No menu, o item Mentoria mostra quantas respostas você ainda não leu.</li></ol>'
         + caixa_duvida("Dúvida geral", "Escrever uma dúvida geral") +
         '<div class="cards3"><div><b>Reserva</b><p>As dúvidas ficam na planilha privada da turma, aberta apenas ao Gino Terentim. Use o papel das pessoas, e não o nome, e mantenha fora do texto os dados reservados da CAIXA.</p></div>'
         '<div><b>Uma boa pergunta</b><p>Traz o contexto da entrega do seu GT, o que você já tentou e o ponto exato da dúvida.</p></div>'
         '<div><b>Prazo</b><p>As dúvidas ficam abertas até 31 de dezembro de 2026, data de encerramento dos GTs.</p></div></div>'
         '<article class="regua"><h3>Exemplo de pergunta, apenas ilustrativo</h3><p>“A entrega do meu GT passou nas provas 1 e 2, mas a prova 3 depende de um piloto que só começa em janeiro. '
         'Posso registrar o nível 3 e desenhar o experimento para o primeiro mês de 2027?”</p></article></div>'
         '<div class="aba__painel" role="tabpanel" id="painel-enviadas" aria-labelledby="aba-enviadas" data-painel-aba="enviadas" hidden>'
         '<h2>As suas <em>dúvidas</em></h2><p class="aba__nota">Cada resposta nova chega com o selo <b>Nova</b> e passa a constar como lida quando você abre esta aba.</p>'
         '<div class="duvidas__todas" data-duvidas-todas></div></div></section>')
    open(os.path.join(D, "mentoria.html"), "w", encoding="utf-8").write(pagina(f"{CURSO} · Mentoria", m, "mentoria", F))
    pn = ('<section class="capa" style="--tom:#2A211C"><p class="capa__k">ÁREA DO PROFESSOR</p><h1>Painel de <em>dúvidas</em></h1>'
          '<p class="capa__l">As dúvidas da turma chegam aqui em tempo real. A resposta aparece no workbook do participante e vai para o e-mail dele.</p></section>'
          '<section class="bloco bloco--abre painel">'
          '<div class="painel__entrada" data-p-entrada><label class="duvidas__l">Chave do painel<input type="password" autocomplete="current-password" data-p-chave></label>'
          '<div class="duvidas__acoes"><button type="button" class="btn" data-p-entrar>Abrir o painel</button><button type="button" class="btn btn--sec" data-p-enviar-chave>Receber a chave no e-mail</button></div></div>'
          '<p class="duvidas__msg" data-p-msg aria-live="polite"></p>'
          '<div data-p-quadro hidden><div class="painel__topo"><div class="painel__n"><b data-p-ag>0</b><span>aguardando</span></div><div class="painel__n painel__n--ok"><b data-p-rp>0</b><span>respondidas</span></div>'
          '<div class="painel__f"><button type="button" class="chip-f" data-p-filtro="aguardando">Aguardando</button><button type="button" class="chip-f" data-p-filtro="respondidas">Respondidas</button><button type="button" class="chip-f" data-p-filtro="todas">Todas</button>'
          '<select data-p-enc><option value="0">Todos os encontros</option>' + "".join(f'<option value="{k}">Encontro {k}</option>' for k in (1, 2)) + '<option value="3">Aula inaugural</option></select></div>'
          '<div class="painel__h"><span data-p-hora></span><button type="button" class="btn btn--sec" data-p-sair>Sair</button></div></div>'
          '<div data-p-lista></div></div></section>')
    open(os.path.join(D, "painel.html"), "w", encoding="utf-8").write(pagina(f"Painel de dúvidas · {CURSO}", pn, "painel", F, PAINEL_JS))
    import aula_build
    aula_build.gerar(sys.modules[__name__], D, F)
    print("site ok")
