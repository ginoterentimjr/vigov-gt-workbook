# -*- coding: utf-8 -*-
"""Páginas da aula inaugural (LIDERA 6.0 e GT): aula.html, resultado.html e trilha.html (Mentor da trilha)."""
import os, json, html

RAIZ = os.path.dirname(os.path.abspath(__file__))
e = html.escape
MIRO = "https://miro.com/app/board/uXjVEBTTe2M=/"
SLIDES = None   # PDF dos slides da aula: entra depois da aula (o repositório é público)
RODAPE = "Liderar na Complexidade · Aula inaugural · LIDERA 6.0 e GT · CAIXA · VIGOV"


def md(t):
    import re
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", e(t))


def gerar(B, D, F):
    P = json.load(open(os.path.join(RAIZ, "aula.json"), encoding="utf-8"))
    A, MAC, MODS, REG, AT = P["aula"], {m["k"]: m for m in P["macro"]}, P["modulos"], P["regras"], P["atividade"]
    MD = {m["id"]: m for m in MODS}
    ic = B.icone
    nav = ('<nav class="nav"><a href="aula.html">Aula inaugural</a><a href="resultado.html">Resultado ao vivo</a>'
           '<a href="trilha.html">Mentor da trilha</a></nav><span class="conta" data-conta></span>')

    def pag(titulo, corpo, pg, js="", enc=0):
        h = B.pagina(titulo, corpo, pg, F, js, nav=nav, rodape=RODAPE, enc=enc)
        return h.replace('class="marca" href="index.html"', 'class="marca" href="aula.html"')

    def tom(m): return "#" + MAC[m["macro"]]["tom"]
    mods_js = "window.AULA_MODS=" + json.dumps({m["id"]: {"n": m["curto"], "c": tom(m)} for m in MODS}, ensure_ascii=False) + ";" \
              "window.AULA_ORDEM=" + json.dumps({"lidera": REG["lidera"]["opcoes"], "gt": REG["gt"]["opcoes"]}) + ";"

    # ---------------- aula.html ----------------
    o = (f'<section class="capa capa--foto" style="--tom:#4A3F37;--foto:url(img/aula.jpg)"><p class="capa__k">AULA INAUGURAL · 21 DE DEZEMBRO DE 2026 · 10H30 ÀS 12H</p>'
         '<h1>Liderar na <em>Complexidade</em></h1><p class="capa__l">LIDERA 6.0 e Grupo de Trabalho da VIGOV. Os seis módulos do curso e a escolha da trilha de cada turma para os encontros de 2027.</p></section>')
    o += ('<section class="entrada" id="entrar" data-entrada hidden><div class="entrada__f"><div class="eyebrow" style="--tom:#E5662C"><span>ACESSO · A SUA PÁGINA DA AULA</span><i></i></div>'
          '<h2>Entre com o seu <em>e-mail</em></h2>'
          '<form novalidate><label for="f-email"><b>E-mail corporativo</b></label><input id="f-email" name="email" type="email" autocomplete="email" required placeholder="nome@caixa.gov.br">'
          '<label for="f-codigo"><b>Código de quatro números</b></label><input id="f-codigo" name="codigo" type="password" inputmode="numeric" pattern="[0-9]{4}" maxlength="4" autocomplete="current-password" required placeholder="••••">'
          '<label for="f-nome"><b>Nome, no primeiro acesso</b></label><input id="f-nome" name="nome" type="text" autocomplete="name" placeholder="Nome e sobrenome">'
          '<button class="btn btn--grande" type="submit">Abrir a minha página</button><p class="entrada__aviso" data-aviso aria-live="polite"></p></form></div>'
          '<ol class="entrada__passos">'
          f'<li><span class="disco" style="--tom:#4D4E8A">{ic("mail")}</span><div><b>O seu e-mail</b><p>O mesmo endereço em todos os acessos: é ele que guarda a sua página.</p></div></li>'
          f'<li><span class="disco" style="--tom:#2F6B6F">{ic("key-round")}</span><div><b>Um código seu</b><p>No primeiro acesso, você escolhe quatro números. Nos acessos seguintes, o mesmo código abre a sua página, em qualquer aparelho.</p></div></li>'
          f'<li><span class="disco" style="--tom:#B5781E">{ic("map-pin")}</span><div><b>A sua trilha</b><p>O desafio, os módulos e o que você quer aprender ficam gravados e seguem com você para os encontros de 2027.</p></div></li></ol></section>')
    # materiais
    sl = (f'<a class="mat" href="materiais/{SLIDES}" download><span class="disco" style="--tom:#4A3F37">{ic("presentation")}</span><span><span class="mat__k">SLIDES DA AULA · PDF</span><b>Baixar os slides</b><i>O arquivo completo da aula inaugural</i></span></a>'
          if SLIDES else
          f'<div class="mat mat--espera"><span class="disco" style="--tom:#9A8F86">{ic("presentation")}</span><span><span class="mat__k">SLIDES DA AULA · PDF</span><b>Disponíveis ao fim da aula</b><i>O arquivo entra aqui no mesmo dia, depois das 12h</i></span></div>')
    o += ('<section class="bloco bloco--abre"><h3>Materiais da aula</h3><div class="mats">'
          f'<a class="mat" href="{MIRO}" target="_blank" rel="noopener"><span class="disco" style="--tom:#B04A1C">{ic("layout-grid")}</span><span><span class="mat__k">QUADRO DO MIRO</span><b>Abrir o quadro do Miro</b><i>As seis estações, uma por módulo, com as instruções da atividade</i></span></a>'
          + sl +
          f'<a class="mat" href="trilha.html"><span class="disco" style="--tom:#2A211C">{ic("bot")}</span><span><span class="mat__k">MENTOR DE IA</span><b>Mentor da trilha</b><i>Uma conversa para escolher os módulos a partir do seu desafio</i></span></a></div>'
          f'<div class="capaz"><b>Ao término, os participantes serão capazes de:</b><ol>' + "".join(f"<li>{e(x)}</li>" for x in A["capaz"]) + "</ol></div>"
          f'<p class="pergunta">{e(A["pergunta"])}</p>'
          '<div class="cards3 cards3--claro">'
          f'<div><b>{e(REG["lidera"]["nome"])}</b><p>{e(REG["lidera"]["regra"])} {e(REG["lidera"]["nota"])}</p></div>'
          f'<div><b>{e(REG["gt"]["nome"])}</b><p>{e(REG["gt"]["regra"])} {e(REG["gt"]["nota"])}</p></div>'
          '<div><b>O programa</b><p>Seis horas por turma, em dois encontros on-line de três horas, em dias separados, em 2027, com workbook, quadro do Miro, mentor de IA e role-plays.</p></div></div></section>')
    # catálogo
    o += ('<section class="bloco" id="modulos" style="--tom:#35608F"><div class="eyebrow"><span>01 · OS SEIS MÓDULOS</span><i></i></div>'
          f'<div class="bloco__t"><span class="disco">{ic("layers")}</span><h2>Quatro macrotemas, <em>seis módulos</em></h2></div>'
          '<p class="pergunta">Que módulos respondem ao desafio da sua equipe para 2027?</p><div class="mods">')
    for m in MODS:
        t = tom(m); mc = MAC[m["macro"]]
        pl = []
        pl.append(("LIDERA 6.0 · à escolha", "#B5781E") if m["lidera"] == "opcao" else ("LIDERA 6.0 · trabalhado em 16/12", "#8D8377"))
        pl.append(("GT · definido", "#2A211C") if m["gt"] == "fixo" else ("GT · à escolha", "#5E7D52"))
        o += (f'<article class="mod" style="--tom:{t}"><div class="mod__foto" style="background-image:url(img/am_{m["id"]}.jpg)"><span class="disco" style="--tom:{t}">{ic(m["ic"], tam=24)}</span></div>'
              f'<div class="mod__c"><span class="mod__k">MÓDULO {m["n"]} · {e(mc["nome"].upper())}</span><h3>{e(m["nome"])}</h3>'
              '<div class="mod__p">' + "".join(f'<span style="color:{c};border-color:{c}">{e(x)}</span>' for x, c in pl) + '</div>'
              f'<p class="mod__obj">Ao término, os participantes serão capazes de {e(m["objetivo"][0].lower() + m["objetivo"][1:])}</p>'
              '<b style="font-size:12px;letter-spacing:2px;color:var(--tom)">ESTE MÓDULO É PARA VOCÊ SE</b><ul>' + "".join(f"<li>{e(s)}</li>" for s in m["sinais"]) + '</ul>'
              f'<div class="mod__ct"><b>O QUE A TURMA CONSTRÓI</b>{e(m["constroi"])}</div><p class="mod__f">Fonte: {e(m["ref"])}</p></div></article>')
    o += '</div></section>'
    # atividade
    nomes = {k: MD[k]["nome"] for k in MD}
    op_l = [nomes[k] for k in REG["lidera"]["opcoes"]]
    op_g = [nomes[k] for k in REG["gt"]["opcoes"]]
    C = B.campo
    def apr(k, de=None):
        h = C({"k": k, "rotulo": "O Que Eu Quero Aprender", "ph": "Uma frase concreta, ligada ao seu desafio", "linhas": 2})
        return f'<div data-depende="{de}">{h}</div>' if de else h
    reg = (C({"k": "a.turma", "tipo": "escolha", "rotulo": "A minha turma", "opcoes": ["LIDERA 6.0", "Grupo de Trabalho (GT)"]})
           + C({"k": "a.desafio", "rotulo": "Meu Desafio para 2027", "dica": "Em uma ou duas frases: o desafio que mais vai pedir da sua liderança no ano que vem.", "ph": "O desafio da minha equipe em 2027 é…", "linhas": 3})
           + '<div class="turma turma--lidera" data-turma="LIDERA" hidden><h4>Minha Trilha · LIDERA 6.0</h4><p class="dica">Até três módulos entre cinco. O framework Cynefin fica fora desta lista: a turma trabalhou com ele no encontro de 16 de dezembro.</p>'
           + "".join(C({"k": f"a.l{i}", "tipo": "escolha", "rotulo": f"{i}ª escolha", "opcoes": op_l}) + apr(f"a.l{i}q", f"a.l{i}") for i in (1, 2, 3)) + '</div>'
           + '<div class="turma turma--gt" data-turma="Grupo" hidden><h4>Minha Trilha · GT</h4><p class="dica">Proposta de valor e PMRL já estão definidos. Escolha o terceiro módulo entre quatro e registre o que quer aprender em cada um.</p>'
           + f'<div class="fixo">{ic("lock", "#2A211C", 20)} Proposta de valor · definido</div>' + apr("a.gpv")
           + f'<div class="fixo">{ic("lock", "#2A211C", 20)} Níveis de maturidade PMRL · definido</div>' + apr("a.gpmrl")
           + C({"k": "a.g1", "tipo": "escolha", "rotulo": "O meu terceiro módulo", "opcoes": op_g}) + apr("a.g1q", "a.g1") + '</div>')
    passos = "".join(f"<li><b>{e(v)}</b> {md(r)} <i>{mins} min</i></li>" for mins, v, r in AT["passos"])
    ex = AT["exemplo"]
    exh = (f'<p><b>{e(ex["papel"])}.</b> desafio: {e(ex["desafio"][0].lower() + ex["desafio"][1:])}</p><p>' + "<br>".join(f'<b>{e(MD[k]["curto"])}:</b> {e(v)}' for k, v in ex["aprender"].items()) + "</p>")
    meta = [("Com quem", "Individualmente"), ("Entrega", "A trilha registrada aqui e um post-it em cada módulo escolhido, no Miro"), ("Tempo", "20 minutos")]
    o += ('<section class="bloco" id="trilha" style="--tom:#B04A1C"><div class="eyebrow"><span>02 · MONTE A SUA TRILHA</span><i></i></div>'
          f'<div class="bloco__t"><span class="disco">{ic("route")}</span><h2>Monte a sua <em>trilha</em></h2></div>'
          f'<article class="atividade" id="a-trilha"><div class="atividade__cab"><span class="selo">ATIVIDADE · 20 MIN</span><a class="selo selo--miro" href="{MIRO}" target="_blank" rel="noopener">Miro · as seis estações</a></div>'
          f'<h3>Individualmente: monte a sua trilha</h3><p class="pergunta pergunta--at">{e(AT["pedido"])}</p><ol class="passos">{passos}</ol>'
          '<div class="meta">' + "".join(f"<div><span>{e(a)}</span><b>{e(b)}</b></div>" for a, b in meta) + '</div>'
          f'<div class="exemplo"><span>EXEMPLO, APENAS ILUSTRATIVO</span>{exh}</div>'
          '<details class="pontos"><summary>Os critérios de uma boa escolha</summary><ul>' + "".join(f"<li><b>{e(t)}.</b> {e(x)}</li>" for _, t, x in AT["criterios"]) + '</ul></details>'
          '<div class="aviso-conta" data-aviso-conta hidden><b>Entre com o seu e-mail para gravar a sua trilha.</b> Sem entrar, ela fica só neste navegador. <a class="btn" href="#entrar">Entrar</a></div>'
          f'<div class="registro"><span class="registro__t">O SEU REGISTRO</span>{reg}</div>'
          f'<p class="mentor"><a class="btn btn--mentor" href="trilha.html">Dúvida na escolha? Conversar com o Mentor da trilha</a></p>'
          + B.caixa_duvida("Monte a sua trilha", "Perguntar ao Gino Terentim sobre a aula") +
          '<div class="barra"><span class="barra__s" data-salvo>As respostas ficam gravadas na sua página.</span>'
          '<button type="button" class="btn btn--sec" data-exportar>Exportar a minha trilha</button><button type="button" class="btn btn--sec" data-imprimir>Imprimir ou salvar em PDF</button></div>'
          '</article></section>')
    # resultado embutido
    def bloco_res(grande=False):
        r = f'<div class="res{" res--grande" if grande else ""}">'
        for k in ("lidera", "gt"):
            r += f'<div class="res__t" data-res="{k}"><h3>{e(REG[k]["nome"])}</h3><p class="res__n" data-res-n>Aguardando os primeiros registros</p><div data-res-l></div><p class="res__h" data-res-h></p></div>'
        return r + "</div>"
    o += ('<section class="bloco" id="resultado" style="--tom:#2F6B6F"><div class="eyebrow"><span>03 · RESULTADO AO VIVO</span><i></i></div>'
          f'<div class="bloco__t"><span class="disco">{ic("chart-column")}</span><h2>A trilha <em>de cada turma</em></h2></div>'
          '<p>A contagem de cada módulo, atualizada a cada 10 segundos, sem nomes. A trilha oficial de cada turma é consolidada depois da aula, a partir de todos os registros.</p>'
          + bloco_res() + '</section>')
    open(os.path.join(D, "aula.html"), "w", encoding="utf-8").write(
        pag("Liderar na Complexidade · Aula inaugural", o, "aula", "\n" + mods_js + "\n" + open(os.path.join(RAIZ, "src", "aula.js"), encoding="utf-8").read()
            + "\n" + open(os.path.join(RAIZ, "src", "resultado.js"), encoding="utf-8").read(), enc=3))

    # ---------------- resultado.html (para projetar) ----------------
    r = ('<section class="capa" style="--tom:#2F6B6F"><p class="capa__k">AULA INAUGURAL · RESULTADO AO VIVO</p><h1>A trilha <em>de cada turma</em></h1>'
         '<p class="capa__l">Quantas pessoas escolheram cada módulo, sem nomes. LIDERA 6.0: até três módulos por pessoa. GT: um módulo por pessoa, além de Proposta de valor e PMRL.</p></section>'
         '<section class="bloco bloco--abre">' + bloco_res(True) + '</section>')
    open(os.path.join(D, "resultado.html"), "w", encoding="utf-8").write(
        pag("Liderar na Complexidade · Resultado ao vivo", r, "resultado", "\n" + mods_js + "\n" + open(os.path.join(RAIZ, "src", "resultado.js"), encoding="utf-8").read()))

    # ---------------- trilha.html (Mentor da trilha) ----------------
    chips = ["Me ajude a escolher os módulos", "Qual módulo responde ao meu desafio?", "Compare dois módulos para mim", "Me ajude a escrever o que quero aprender", "Monte a ficha da minha trilha"]
    passos_m = [("crosshair", "#B04A1C", "O seu desafio", "O mentor parte do que você registrou no workbook e pergunta pelo desafio da equipe para 2027."),
                ("layers", "#35608F", "Os sinais", "Que sinais de cada módulo você reconhece hoje na sua equipe."),
                ("route", "#2F6B6F", "A escolha", "Os módulos da sua trilha, dentro da regra da sua turma."),
                ("pencil", "#B5781E", "O que aprender", "Uma frase concreta para cada módulo escolhido.")]
    mt = ('<section class="capa" style="--tom:#B04A1C"><p class="capa__k">AULA INAUGURAL · MONTE A SUA TRILHA</p><h1>Mentor da <em>trilha</em></h1>'
          '<p class="capa__l">Uma conversa para escolher, com critério, os módulos da sua trilha, a partir do desafio da sua equipe para 2027.</p></section>'
          '<div class="mentorx"><div class="zap" data-mentor data-mentor-on="on-line · VIGOV">'
          f'<header class="zap__topo"><span class="zap__av">{ic("route", "#FFFFFF", 24)}</span><div><b>Mentor da trilha</b><i data-mentor-status>on-line · VIGOV</i></div><button type="button" class="zap__modo" data-mentor-modo aria-label="Voz e velocidade das respostas" title="Voz e velocidade" hidden>{ic("sliders-horizontal", "#FBEEE5", 19)}</button><button type="button" class="zap__limpar" data-mentor-limpar>Limpar conversa</button></header>'
          '<div class="zap__fundo" data-mentor-lista aria-live="polite"></div>'
          '<div class="zap__chips" data-mentor-chips>' + "".join(f'<button type="button" data-chip="{e(c)}">{e(c)}</button>' for c in chips) + '</div>'
          f'<form class="zap__barra" data-mentor-form><div class="zap__grava" data-mentor-grava hidden><button type="button" class="zap__grava-x" data-grava-cancelar aria-label="Cancelar o áudio">{ic("trash-2", "#6E6259", 22)}</button>'
          '<span class="zap__ponto" aria-hidden="true"></span><span class="zap__grava-t" data-grava-tempo>0:00</span><span class="zap__grava-dica" data-grava-dica>Solte para enviar</span>'
          f'<button type="button" class="zap__grava-ok" data-grava-enviar aria-label="Enviar o áudio" hidden>{ic("send-horizontal", "#FFFFFF", 20)}</button></div>'
          '<textarea rows="1" placeholder="Escreva uma mensagem" aria-label="A sua mensagem"></textarea>'
          f'<button type="button" class="zap__falar" data-mentor-ouvir aria-pressed="false" aria-label="Ouvir as respostas em voz: desligado" title="Ouvir as respostas em voz" hidden><span data-o-off>{ic("volume-x", "currentColor", 22)}</span><span data-o-on hidden>{ic("volume-2", "currentColor", 22)}</span></button>'
          f'<button type="button" class="zap__mic" data-mentor-mic aria-label="Segure para falar com o mentor" hidden>{ic("mic", "#FFFFFF", 22)}</button>'
          f'<button type="submit" aria-label="Enviar">{ic("send-horizontal", "#FFFFFF", 22)}</button></form></div>'
          '<aside class="mentorx__lado"><div class="mentorx__card"><h3>Como o mentor ajuda</h3><ul class="mentorx__passos">'
          + "".join(f'<li><span class="disco" style="--tom:{t}">{ic(i_, "#FFFFFF", 20)}</span><span><b>{e(ti)}</b>{e(tx)}</span></li>' for i_, t, ti, tx in passos_m) +
          '</ul></div><div class="mentorx__card"><h3>Reserva</h3><p>As mensagens são processadas pela API da Anthropic e ficam registradas na planilha privada do curso, aberta apenas ao Gino Terentim. Nas mensagens de voz, o próprio navegador transcreve a fala (o Chrome usa o serviço de voz do Google, e o Safari, o da Apple): o mentor recebe só o texto, e o áudio não é guardado. A resposta em voz é lida pelo navegador, com a voz do aparelho. Use o papel das pessoas, e não o nome, e mantenha fora da conversa os dados reservados da CAIXA.</p></div>'
          '<div class="mentorx__card"><h3>A escolha é sua</h3><p>O mentor ajuda a pensar; a trilha é registrada por você, em <a href="aula.html#trilha">Minha Trilha</a>, e no quadro do Miro.</p></div></aside></div>')
    open(os.path.join(D, "trilha.html"), "w", encoding="utf-8").write(
        pag("Liderar na Complexidade · Mentor da trilha", mt, "trilha", "\n" + open(os.path.join(RAIZ, "src", "mentor.js"), encoding="utf-8").read()))
    print("aula ok")
