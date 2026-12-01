"""CAMADA 8 — Cenas: foto com movimento + títulos, card de dados, fechamento da marca."""
from PIL import Image, ImageFilter
import numpy as np
from . import config as C, graphics as G, motion as M, parallax


def _a_in(t, t0, d=0.3):
    return min(1.0, max(0.0, (t - t0) / d))


def _a_out(t, dur, d=0.4):
    return min(1.0, max(0.0, (dur - t) / d))


def bloco_gancho(ctx, gancho, lay, y_topo=None):
    """Camadas do gancho (4 níveis, só Inter): gancho > convite > características > preço. Retorna [(Layer, efeito, t0, dur)]."""
    px = ctx.px
    al = lay["h"]; x0 = {"left": px(72), "right": ctx.W - px(72), "center": ctx.W // 2}[al]
    y = px(1050) if lay["hook"] == "baixo" else px(340); E = []   # embaixo (piso) ou no alto (abaixo da marca), conforme o layout
    linhas = gancho.get("linhas") or []
    hl = int(px(58) * 1.16)
    for k, ln in enumerate(linhas):
        E.append((G.texto(ctx, [ln], "xbold", 58, C.OFFWHITE, x0, y + k * hl, align=al, maxw=936), "fade", 0.35 + 0.25 * k, 0.9))
    y += hl * len(linhas) + px(30)
    if gancho.get("destaque"):
        E.append((G.texto(ctx, [gancho["destaque"]], "bold", 40, C.AMBER, x0, y, align=al, maxw=936), "fade", 1.1, 0.8)); y += px(40) * 1.25 + px(30)
    dets = gancho.get("detalhe") or []
    for k, det in enumerate([dets] if isinstance(dets, str) else dets):          # `detalhe` pode ser texto ou lista de linhas
        E.append((G.texto(ctx, [det], "semi", 36, C.OFFWHITE, x0, y, align=al, maxw=936), "fade", 1.65 + 0.2 * k, 0.8)); y += px(36) * 1.25 + px(26)
    if gancho.get("preco"):
        pr = G.texto(ctx, [gancho["preco"]], "xbold", 64, C.WHITE, x0, int(y), align=al, maxw=936)
        E.append((pr, "fade", 2.2, 0.9))
        xl, wl = (x0, pr.im.width) if al == "left" else (pr.x + 6, pr.im.width - 12)
        E.append((G.caixa(ctx, xl, int(y) + pr.im.height + px(8), wl, px(4), C.AMBER + (255,), raio=2), "linha", 2.85, 0.7))
    if lay["hook"] == "baixo":                          # gancho longo: sobe o bloco inteiro p/ nunca encostar na etiqueta (y≈1512)
        fim = max(l.y + l.im.height for l, *_ in E) if E else 0
        if fim > px(1470):
            for l, *_ in E:
                l.y -= fim - px(1470)
    return E


HOOK_FIM_PREMIUM = 5.1                                  # instante (s) em que o último elemento termina de entrar (sem preço)
HOOK_LEITURA_S = 3.2                                    # tempo com o gancho COMPLETO parado na tela (leitura sem correria)


def duracao_gancho_premium(gancho):
    return HOOK_FIM_PREMIUM + (0.6 if gancho.get("preco") else 0.0) + HOOK_LEITURA_S + 0.6


def bloco_gancho_premium(ctx, gancho, lay):
    """Gancho premium (mesma linguagem visual da capa): kicker âmbar > título grande > fio âmbar > destaque âmbar > dados (pílula + local) > preço.
    Sombra difusa em vez de véu pesado; entrada escalonada e lenta; tudo permanece na tela para leitura calma."""
    px = ctx.px
    al = lay["h"]; x0 = {"left": px(72), "right": ctx.W - px(72), "center": ctx.W // 2}[al]
    y = px(880) if lay["hook"] == "baixo" else px(330); E = []
    S = "suave"
    if gancho.get("dados_baixo"):
        y = px(440)
    if gancho.get("kicker"):
        E.append((G.texto(ctx, [gancho["kicker"].upper()], "bold", 34, C.AMBER, x0, y, align=al, maxw=936, sombra=S, trk=2.2), "fade", 0.4, 0.9)); y += px(34) + px(30)
    TS = 84 if gancho.get("dados_baixo") else 78      # título maior quando os dados saem do bloco
    hl = int(px(TS) * 1.08)
    for k, ln in enumerate(gancho.get("linhas") or []):
        E.append((G.texto(ctx, [ln], "black", TS, C.WHITE, x0, y + k * hl, align=al, maxw=936, sombra=S), "fade", 0.9 + 0.5 * k, 0.9))
    y += hl * len(gancho.get("linhas") or []) + px(26)
    xr = {"left": x0, "right": x0 - px(120), "center": x0 - px(60)}[al]
    E.append((G.caixa(ctx, xr, int(y), px(120), px(6), C.AMBER + (255,), raio=3), "linha", 3.0, 0.7)); y += px(6) + px(26)
    dest = gancho.get("destaque") or []
    for k, ln in enumerate([dest] if isinstance(dest, str) else dest):
        E.append((G.texto(ctx, [ln], "xbold", 46, C.AMBER, x0, y, align=al, maxw=936, sombra=S), "fade", 3.3 + 0.2 * k, 0.9)); y += int(px(46) * 1.2)
    y += px(22)
    baixo = bool(gancho.get("dados_baixo"))             # título/destaque no alto; metragem+local+preço juntos na parte inferior
    n_topo = len(E)
    if baixo:
        y = px(1000)
    dets = gancho.get("detalhe") or []
    for k, det in enumerate([dets] if isinstance(dets, str) else dets):
        t0 = 4.2 + 0.2 * k
        if "|" in det:                                        # "130 m² | Bairro": pílula âmbar + local
            area, local = [x.strip() for x in det.split("|", 1)]
            pill = G.tag(ctx, area, px(72), int(y), size=38)
            loc = G.texto(ctx, [local], "semi", 40, C.OFFWHITE, 0, int(y), maxw=936 - 200, sombra=S)
            gap = px(24); tot = pill.im.width + gap + loc.im.width
            left = {"left": x0, "right": x0 - tot, "center": x0 - tot // 2}[al]
            pill.x = left; loc.x = left + pill.im.width + gap; loc.y = pill.y + (pill.im.height - loc.im.height) // 2
            E.append((pill, "fade", t0, 0.9)); E.append((loc, "fade", t0, 0.9)); y += pill.im.height + px(22)
        else:
            E.append((G.texto(ctx, [det], "semi", 40, C.OFFWHITE, x0, y, align=al, maxw=936, sombra=S), "fade", t0, 0.9)); y += int(px(40) * 1.3) + px(14)
    if gancho.get("preco"):
        E.append((G.texto(ctx, [gancho["preco"]], "black", 88, C.WHITE, x0, int(y) + px(6), align=al, maxw=936, sombra=S), "fade", 4.8, 0.9))
    if baixo:                                           # bloco de dados ancorado embaixo (mesma base das legendas); título preenche o alto
        fim = max(l.y + l.im.height for l, *_ in E[n_topo:])
        for l, *_ in E[n_topo:]:
            l.y += px(gancho.get("dados_base", 1470)) - fim
        return E
    if lay["hook"] == "baixo":
        fim = max(l.y + l.im.height for l, *_ in E)
        if fim > px(1470):
            for l, *_ in E:
                l.y -= fim - px(1470)
    return E


def bloco(ctx, gancho, lay):
    return (bloco_gancho_premium if gancho.get("estilo") == "premium" else bloco_gancho)(ctx, gancho, lay)


class FotoCena:
    def __init__(self, ctx, img, preset, foco, dur, titulo=None, rotulo=None, modo="cobrir", depth=None, inverso=False, lateral=1.0, gancho=None, layout=None, descricao=None, integrada=False, marca=None):
        self.ctx, self.img, self.preset, self.foco, self.dur, self.modo = ctx, img, preset, foco, dur, modo
        self.inverso, self.lateral = inverso, lateral
        lay = layout or dict(h="left", hook="baixo", label="esq")
        if modo != "painel" and preset in M.PRESETS and M.PRESETS[preset].get("kind") in ("pan", "free"):
            self.preset = preset = M.normalizar(preset, img.width, img.height, foco, ctx.W / ctx.H, ctx.W, dur, alvo=(36.0 if gancho else 52.0))
        self.depth = depth
        # ressample estável: foto ampliada 2x (Lanczos) uma única vez → câmera sub-pixel sem cintilação nos pisos/azulejos
        self.img_hi = img.resize((img.width * 2, img.height * 2), Image.LANCZOS) if img.width < 2200 else img
        self.cam25 = parallax.Cam25(np.asarray(self.img_hi), depth) if (depth is not None and modo != "painel") else None
        self.img_np = None
        self.size = (ctx.W, ctx.H)
        px = ctx.px
        if modo == "painel":                   # foto INTEIRA (sem cortar) sobre fundo desfocado da própria foto
            bg = M.quadro(img, "zoom_in", 0, self.size, foco).filter(ImageFilter.GaussianBlur(px(46)))
            self.bg = bg.point(lambda v: int(v * 0.55))
            self.bh = int(ctx.W * img.height / img.width)
        self.topo = G.scrim(ctx, 0, px(300), 0.55, topo=True)
        self.marca = G.marca_dagua(ctx, estilo=marca)
        self.topo = G.scrim(ctx, 0, int(ctx.H * 0.17), 0.5, topo=True)   # véu discreto sob a marca (sem caixa)
        d = 0
        # TRAVA: etiqueta sempre no mesmo ponto (canto inferior esquerdo, y≈1512), em qualquer enquadramento
        self.fundo = G.scrim(ctx, int(ctx.H * 0.36), ctx.H, 0.78) if (titulo or gancho) else None
        if gancho and lay["hook"] == "topo":
            self.fundo = G.scrim(ctx, 0, int(ctx.H * 0.46), 0.66, topo=True)
        if modo == "painel":                    # texto fora da foto: título acima do painel, rótulo abaixo
            topo_b = (ctx.H - self.bh) // 2
            if titulo and topo_b >= px(420):
                d = topo_b - px(40) - px(1310)
            self.fundo = G.scrim(ctx, int(ctx.H * 0.44), ctx.H, 0.5) if ((titulo and d == 0) or gancho) else None
        self.titulo = None
        if titulo:
            tipo, bairro, cidade = titulo
            self.titulo = [
                G.tag(ctx, cidade.upper(), px(72), px(1000) + d, size=30),
                G.texto(ctx, [tipo], "black", 132, C.WHITE, px(72), px(1070) + d, maxw=800),
                G.texto(ctx, [bairro], "xbold", 64, C.AMBER, px(72), px(1230) + d, maxw=800) if bairro else None,
            ]
        self.gancho = None
        if gancho:                              # gancho de abertura: cada elemento entra com efeito próprio
            self.gancho = bloco(ctx, gancho, lay)
        self.rotulo = None
        if rotulo and not integrada:            # etiqueta compacta: carvão translúcido, texto off-white, indicador circular
            L = G.etiqueta(ctx, rotulo, 64, 1412 + 100)                      # posição TRAVADA no vídeo todo; o layout escolhe o lado
            if lay["label"] == "dir":
                L.x = ctx.W - px(64) - L.im.width + 2
            elif lay["label"] == "centro":
                L.x = (ctx.W - L.im.width) // 2
            self.rotulo = (L,)
        self.desc = None                        # legenda do ambiente, parte da cena
        if integrada and (descricao or rotulo) and not gancho:
            import textwrap
            tit, det = (list(descricao or []) + ["", ""])[:2]
            x0 = ctx.W // 2; al = "center"
            tl = [x for p_ in tit.split("\n") for x in textwrap.wrap(p_, 32)] if tit else []; dl_ = [x for p_ in det.split("\n") for x in textwrap.wrap(p_, 44)] if det else []   # "\n" = quebra manual
            hk, ht, hd = int(px(24) * 1.2), int(px(44) * 1.14), int(px(30) * 1.22)
            tot = (hk + px(12) if rotulo else 0) + len(tl) * ht + (px(12) + len(dl_) * hd if dl_ else 0)
            y = px(1500) - tot
            blocos = []
            if rotulo:
                blocos.append(G.texto(ctx, [str(rotulo).upper()], "bold", 24, C.OFFWHITE, x0, y, align=al, maxw=936, sombra="suave", trk=3.0)); y += hk + px(12)
            if tl:
                blocos.append(G.texto(ctx, tl, "xbold", 44, C.WHITE, x0, y, align=al, gap=1.14, maxw=936, sombra="suave")); y += len(tl) * ht + px(12)
            if dl_:
                blocos.append(G.texto(ctx, dl_, "bold", 30, C.WHITE, x0, y, align=al, gap=1.22, maxw=936, sombra="suave"))
            self.desc = blocos
            self.desc_fundo = G.scrim(ctx, int(ctx.H * 0.58), ctx.H, 0.78)
        elif descricao:
            import textwrap
            tit, det = (list(descricao) + [""])[:2]
            al = lay["h"]; x0 = {"left": px(72), "right": ctx.W - px(72), "center": ctx.W // 2}[al]
            tl = textwrap.wrap(tit, 30) or [""]; dl_ = textwrap.wrap(det, 40) if det else []
            h_tit, h_det = int(px(54) * 1.14), int(px(36) * 1.22)
            y = px(1440) - len(tl) * h_tit - (px(16) + len(dl_) * h_det if dl_ else 0)
            blocos = [G.texto(ctx, tl, "xbold", 54, C.WHITE, x0, y, align=al, gap=1.14, maxw=936, sombra="suave")]
            if dl_:
                blocos.append(G.texto(ctx, dl_, "bold", 35, C.WHITE, x0, y + len(tl) * h_tit + px(16), align=al, gap=1.22, maxw=936, sombra="suave"))
            self.desc = blocos
            self.desc_fundo = G.scrim(ctx, int(ctx.H * 0.54), ctx.H, 0.80)

    def base_frame(self, t):
        """Só a câmera (sem textos/scrims): usado também para escolher a posição do gancho."""
        ctx = self.ctx
        if self.modo == "painel":
            base = self.bg.copy()
            fg = M.quadro(self.img_hi, "painel_out" if self.inverso else "painel_in", t / self.dur, (ctx.W, self.bh),
                          aspect=self.img.width / self.img.height)
            base.paste(fg, (0, (ctx.H - self.bh) // 2))
        elif self.cam25 is not None:               # câmera 2.5D: mesmo preset + paralaxe mínima e suave
            base = Image.fromarray(self.cam25.frame(self.preset, t / self.dur, self.size, self.foco))
        else:
            base = M.quadro(self.img_hi, self.preset, t / self.dur, self.size, self.foco)
        return base

    def frame(self, t):
        ctx = self.ctx
        base = self.base_frame(t)
        if self.fundo:
            self.fundo.blit(base, min(_a_in(t, 0.0, 0.6), _a_out(t, self.dur, 0.6)) if self.gancho else 1.0)
        self.topo.blit(base, 1.0)
        self.marca.blit(base, 0.65)
        if self.gancho:
            out = _a_out(t, self.dur, 0.6)
            for L, kind, t0, d in self.gancho:
                p = G.out_cubic(_a_in(t, t0, d))
                if p <= 0:
                    continue
                if kind == "linha":                                   # fio âmbar sob o preço: desenha da esquerda p/ direita
                    L.reveal(base, p, "x", soft=0.04, alpha=out)
                else:                                                 # fade-in + subida mínima (10 px), easing suave
                    L.blit(base, p * out, int((1 - p) * ctx.px(10)))
        if self.titulo:
            a = _a_out(t, self.dur, 0.5)
            for L in self.titulo:
                if L:
                    L.blit(base, a)
        if self.desc:
            out = _a_out(t, self.dur, 0.5)
            self.desc_fundo.blit(base, min(_a_in(t, 0.5, 0.6), out) * 0.9)
            for k, L in enumerate(self.desc):
                p = G.out_cubic(_a_in(t, 0.7 + 0.25 * k, 0.6))
                if p > 0:
                    L.blit(base, p * out, int((1 - p) * ctx.px(12)))
        if self.rotulo:
            a = min(_a_in(t, 0.25), _a_out(t, self.dur, 0.35))
            dy = int((1 - _a_in(t, 0.25)) * ctx.px(24))
            for L in self.rotulo:
                L.blit(base, a, dy)
        return base


def _linhas_card(dados, difs):
    L = []
    pl = lambda n, s, p: (str(n), s if int(n) == 1 else p)
    if dados.get("quartos"): L.append(pl(dados["quartos"], "quarto", "quartos"))
    if dados.get("suites"): L.append(pl(dados["suites"], "suíte", "suítes"))
    if dados.get("banheiros"): L.append(pl(dados["banheiros"], "banheiro", "banheiros"))
    if dados.get("vagas"): L.append(pl(dados["vagas"], "vaga", "vagas"))
    if dados.get("area_m2"): L.append((str(dados["area_m2"]), "m² de área construída"))
    if dados.get("terreno_m2"): L.append((str(dados["terreno_m2"]), "m² de terreno"))
    for d in difs or []:
        L.append(("+", d))
    return L[:6]


class CardCena:
    """Card navy com os dados informados no job (nada além do informado)."""
    def __init__(self, ctx, dados, difs, dur, resumo=None):
        self.ctx, self.dur = ctx, dur
        self.bg = G.fundo_navy(ctx)
        px = ctx.px
        r = resumo or {}
        self.cab = [G.tag(ctx, r.get("tag", "A CASA"), px(100), px(520), size=30),
                    G.texto(ctx, r.get("titulo") or ["O que ela", "tem por dentro."], "black", 84, C.WHITE, px(100), px(600), sombra=False, maxw=820)]
        self.rodape = G.texto(ctx, [r["rodape"]], "bold", 40, C.AMBER, px(100), px(1530), sombra=False, maxw=880) if r.get("rodape") else None
        self.linhas = []
        y = px(900)
        itens = [tuple(i) for i in r["itens"]] if r.get("itens") else _linhas_card(dados, difs)
        vals = [G.texto(ctx, [v], "black", 76 if v != "+" else 70, C.AMBER, px(100), y + px(112) * k, sombra=False)
                for k, (v, _) in enumerate(itens)]
        lx = px(100) + max([L.im.width for L, (v, _) in zip(vals, itens) if v != "+"] or [px(40)]) + px(36)
        for k, ((v, lab), vl) in enumerate(zip(itens, vals)):
            yy = y + px(112) * k
            l = G.texto(ctx, [lab], "bold", 46, C.OFFWHITE, lx if v != "+" else px(170), yy + px(18), sombra=False, maxw=1080 - 100 - (lx / ctx.S if v != "+" else 170))
            self.linhas.append((vl, l))

    def frame(self, t):
        im = self.bg.copy()
        for k, L in enumerate(self.cab):
            L.blit(im, _a_in(t, 0.05 + 0.12 * k, 0.35), int((1 - _a_in(t, 0.05 + 0.12 * k, 0.35)) * self.ctx.px(28)))
        for k, (v, l) in enumerate(self.linhas):
            t0 = 0.5 + 0.22 * k; a = _a_in(t, t0, 0.35); dy = int((1 - a) * self.ctx.px(30))
            v.blit(im, a, dy); l.blit(im, a, dy)
        if self.rodape:
            a = _a_in(t, 0.5 + 0.22 * len(self.linhas) + 0.2, 0.4); self.rodape.blit(im, a, int((1 - a) * self.ctx.px(20)))
        return im


class FechamentoCena:
    """Fechamento: chamada + assinatura (Victor Borelli, captador imobiliário) + logo LOG + @.
    modo "comprador" (padrão p/ vídeo de casa): 'Gostou da casa? Me chama no direct que eu te direciono para um consultor.'
    modo "proprietario": 'Tem casa pra vender? Me manda VENDER no direct.'"""
    def __init__(self, ctx, cta="VENDER", handle=C.HANDLE, dur=C.FECHAMENTO_S, publico="comprador"):
        self.ctx, self.dur = ctx, dur
        px, cx = ctx.px, ctx.W // 2
        base = np.asarray(G.fundo_navy(ctx), np.float32)
        self.pad = px(120)
        big = np.pad(base, ((0, 0), (self.pad, self.pad), (0, 0)), mode="edge")
        yy, xx = np.mgrid[0:ctx.H, 0:big.shape[1]].astype(np.float32)
        g = np.exp(-(((xx - big.shape[1] * 0.72) / px(520)) ** 2 + ((yy - ctx.H * 0.30) / px(620)) ** 2))[..., None]
        big = big * (1 - 0.14 * g) + np.array(C.AMBER, np.float32) * 0.14 * g            # luz âmbar suave
        self.bg_big = Image.fromarray(np.clip(big, 0, 255).astype(np.uint8))
        logo = G.logo(ctx, 420)
        lay = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0)); lay.paste(logo, (cx - logo.width // 2, px(1250)), logo)
        if publico == "proprietario":
            titulo, chamada, apoio = ["Tem casa pra", "vender?"], f"Me manda {cta} no direct", None
        else:
            titulo, chamada, apoio = ["Gostou", "da casa?"], "Me chama no direct", ["Eu te direciono para", "um consultor da LOG."]
        T = lambda *a, **k: G.texto(ctx, *a, sombra=False, **k)
        self.tit = [(T([ln], "black", 104, C.WHITE, cx, px(400) + k * int(px(104) * 1.12), "center"), 0.1 + 0.25 * k, 0.7)
                    for k, ln in enumerate(titulo)]
        self.tag = G.tag(ctx, chamada, cx, px(700), size=38, align="center")
        self.apoio = (T(apoio, "reg", 36, C.OFFWHITE, cx, px(800), "center", maxw=900), 1.15, 0.7) if apoio else None
        self.linha = G.caixa(ctx, cx - px(90), px(920), px(180), px(5), C.AMBER + (255,), raio=3)
        self.nome = T(["Victor Borelli"], "black", 76, C.WHITE, cx, px(985), "center")
        self.cargo = T(["Captador imobiliário"], "semi", 40, C.AMBER, cx, px(1077), "center")
        self.regiao = T([C.REGIAO], "reg", 32, C.OFFWHITE, cx, px(1143), "center", maxw=900)
        self.logo = G._crop(lay)
        self.arroba = T([handle], "semi", 36, C.OFFWHITE, cx, px(1560), "center")

    def frame(self, t):
        ctx = self.ctx
        ox = int(self.pad + (min(t / self.dur, 1.0) - 0.5) * self.pad * 1.6)              # luz de fundo desliza devagar
        im = self.bg_big.crop((ox, 0, ox + ctx.W, ctx.H))
        ia = lambda t0, d: G.out_cubic(_a_in(t, t0, d))
        sobe = lambda L, t0, d, mv=10: L.blit(im, ia(t0, d), int((1 - ia(t0, d)) * ctx.px(mv)))   # fade + subida mínima
        for L, t0, d in self.tit:
            sobe(L, t0, d)
        sobe(self.tag, 0.8, 0.8)
        if self.apoio:
            sobe(self.apoio[0], 1.0, 0.8)
        self.linha.reveal(im, ia(1.4, 0.7), "x", soft=0.05)
        for L, t0, d in ((self.nome, 1.6, 0.8), (self.cargo, 1.8, 0.8), (self.regiao, 1.95, 0.8),
                         (self.logo, 2.2, 0.9), (self.arroba, 2.6, 0.8)):
            sobe(L, t0, d)
        return im
