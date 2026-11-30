"""CAMADA 8 — Cenas: foto com movimento + títulos, card de dados, fechamento da marca."""
from PIL import Image, ImageFilter
import numpy as np
from . import config as C, graphics as G, motion as M, parallax


def _a_in(t, t0, d=0.3):
    return min(1.0, max(0.0, (t - t0) / d))


def _a_out(t, dur, d=0.4):
    return min(1.0, max(0.0, (dur - t) / d))


class FotoCena:
    def __init__(self, ctx, img, preset, foco, dur, titulo=None, rotulo=None, modo="cobrir", depth=None, inverso=False, lateral=1.0):
        self.ctx, self.img, self.preset, self.foco, self.dur, self.modo = ctx, img, preset, foco, dur, modo
        self.inverso, self.lateral = inverso, lateral
        self.depth = depth
        self.img_np = np.asarray(img) if depth is not None else None
        self.size = (ctx.W, ctx.H)
        px = ctx.px
        if modo == "painel":                   # foto INTEIRA (sem cortar) sobre fundo desfocado da própria foto
            bg = M.quadro(img, "zoom_in", 0, self.size, foco).filter(ImageFilter.GaussianBlur(px(46)))
            self.bg = bg.point(lambda v: int(v * 0.55))
            self.bh = int(ctx.W * img.height / img.width)
        self.topo = G.scrim(ctx, 0, px(300), 0.55, topo=True)
        self.marca = G.texto(ctx, [C.MARCA_TOPO], "bold", 30, C.OFFWHITE, px(64), px(78), sombra=True)
        d = dl = 0                              # deslocamentos de título/rótulo (modo painel)
        self.fundo = G.scrim(ctx, int(ctx.H * 0.42), ctx.H, 0.82) if (titulo or rotulo) else None
        if modo == "painel":                    # texto fora da foto: título acima do painel, rótulo abaixo
            topo_b = (ctx.H - self.bh) // 2
            if titulo and topo_b >= px(420):
                d = topo_b - px(40) - px(1310)
            base_b = topo_b + self.bh
            if rotulo and topo_b >= px(200):          # rótulo na faixa de cima, colado na foto (rodapé fica livre p/ legenda do Instagram)
                dl = topo_b - px(84) - px(18) - px(1400)
            elif rotulo and base_b + px(30) + px(84) <= px(1460):
                dl = base_b + px(30) - px(1400)
            self.fundo = G.scrim(ctx, int(ctx.H * 0.42), ctx.H, 0.82) if (titulo and d == 0) else None
        self.titulo = None
        if titulo:
            tipo, bairro, cidade = titulo
            self.titulo = [
                G.tag(ctx, cidade.upper(), px(72), px(1000) + d, size=30),
                G.texto(ctx, [tipo], "black", 132, C.WHITE, px(72), px(1070) + d, maxw=800),
                G.texto(ctx, [bairro], "xbold", 64, C.AMBER, px(72), px(1230) + d, maxw=800) if bairro else None,
            ]
        self.rotulo = None
        if rotulo:
            lab = G.texto(ctx, [rotulo.upper()], "xbold", 40, C.WHITE, px(110), px(1420) + dl, maxw=760)
            self.rotulo = (G.caixa(ctx, px(64), px(1400) + dl, lab.im.width + px(80), px(84), (16, 34, 58, 205)), lab,
                           G.caixa(ctx, px(80), px(1430) + dl, px(18), px(24), C.AMBER + (255,), raio=9))

    def frame(self, t):
        ctx = self.ctx
        if self.modo == "painel":
            base = self.bg.copy()
            if self.depth is not None:            # painel + 2.5D: foto inteira com paralaxe sutil
                fg = Image.fromarray(parallax.quadro25(self.img_np, self.depth, t / self.dur, (ctx.W, self.bh),
                                                       lateral=self.lateral, zoom=0.06, inverso=self.inverso))
            else:
                fg = M.quadro(self.img, "painel_out" if self.inverso else "painel_in", t / self.dur, (ctx.W, self.bh),
                              aspect=self.img.width / self.img.height)
            base.paste(fg, (0, (ctx.H - self.bh) // 2))
        elif self.depth is not None:               # câmera 2.5D (paralaxe por profundidade)
            base = Image.fromarray(parallax.quadro25(self.img_np, self.depth, t / self.dur, self.size, self.foco,
                                                     lateral=self.lateral, zoom=0.09, inverso=self.inverso))
        else:
            base = M.quadro(self.img, self.preset, t / self.dur, self.size, self.foco)
        if self.fundo:
            self.fundo.blit(base)
        self.topo.blit(base)
        self.marca.blit(base, 0.95)
        if self.titulo:
            a = _a_out(t, self.dur, 0.5)
            for L in self.titulo:
                if L:
                    L.blit(base, a)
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
    def __init__(self, ctx, dados, difs, dur):
        self.ctx, self.dur = ctx, dur
        self.bg = G.fundo_navy(ctx)
        px = ctx.px
        self.cab = [G.tag(ctx, "A CASA", px(100), px(520), size=30),
                    G.texto(ctx, ["O que ela", "tem por dentro."], "black", 84, C.WHITE, px(100), px(600), sombra=False, maxw=820)]
        self.linhas = []
        y = px(900)
        itens = _linhas_card(dados, difs)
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
        return im


class FechamentoCena:
    """Fechamento: chamada + assinatura (Victor Borelli, captador imobiliário) + logo LOG + @.
    modo "comprador" (padrão p/ vídeo de casa): 'Gostou da casa? Me chama no direct que eu te direciono para um consultor.'
    modo "proprietario": 'Tem casa pra vender? Me manda VENDER no direct.'"""
    def __init__(self, ctx, cta="VENDER", handle=C.HANDLE, dur=C.FECHAMENTO_S, publico="comprador"):
        self.ctx, self.dur = ctx, dur
        self.bg = G.fundo_navy(ctx)
        px, cx = ctx.px, ctx.W // 2
        logo = G.logo(ctx, 420)
        lay = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0)); lay.paste(logo, (cx - logo.width // 2, px(1250)), logo)
        if publico == "proprietario":
            titulo, chamada, apoio = ["Tem casa pra", "vender?"], f"Me manda {cta} no direct", None
        else:
            titulo, chamada, apoio = ["Gostou", "da casa?"], "Me chama no direct", ["Eu te direciono para", "um consultor da LOG."]
        self.el = [
            (G.texto(ctx, titulo, "black", 104, C.WHITE, cx, px(400), "center", sombra=False), 0.05),
            (G.tag(ctx, chamada, cx, px(700), size=38, align="center"), 0.45),
        ]
        if apoio:
            self.el.append((G.texto(ctx, apoio, "reg", 36, C.OFFWHITE, cx, px(800), "center", sombra=False, maxw=900), 0.7))
        self.el += [
            (G.texto(ctx, ["Victor Borelli"], "black", 76, C.WHITE, cx, px(985), "center", sombra=False), 0.95),
            (G.texto(ctx, ["Captador imobiliário"], "semi", 40, C.AMBER, cx, px(1077), "center", sombra=False), 1.1),
            (G.texto(ctx, [C.REGIAO], "reg", 32, C.OFFWHITE, cx, px(1143), "center", sombra=False, maxw=900), 1.25),
            (G._crop(lay), 1.4),
            (G.texto(ctx, [handle], "semi", 36, C.OFFWHITE, cx, px(1560), "center", sombra=False), 1.6),
        ]

    def frame(self, t):
        im = self.bg.copy()
        for L, t0 in self.el:
            a = _a_in(t, t0, 0.4)
            L.blit(im, a, int((1 - a) * self.ctx.px(26)))
        return im
