"""CAMADA 4 — Gráficos: tipografia Inter, camadas RGBA pré-renderizadas, scrims."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from . import config as C

_fc = {}


def font(kind, size):
    k = (kind, size)
    if k not in _fc:
        for d in C.FONT_DIRS:
            p = Path(d) / C.FONT_FILES[kind]
            if p.exists():
                _fc[k] = ImageFont.truetype(str(p), size); break
        else:
            for d in C.FONT_DIRS:
                p = Path(d) / C.FONT_FALLBACK
                if p.exists():
                    _fc[k] = ImageFont.truetype(str(p), size); break
            else:
                _fc[k] = ImageFont.load_default()
    return _fc[k]


def fit(kind, text, size, maxw):
    """Reduz o tamanho até o texto caber em maxw."""
    while size > 14 and font(kind, size).getlength(text) > maxw:
        size -= 2
    return font(kind, size), size


def out_cubic(p):
    p = min(1.0, max(0.0, p)); return 1 - (1 - p) ** 3


def out_back(p, s=1.4):
    p = min(1.0, max(0.0, p)); q = p - 1
    return 1 + (s + 1) * q ** 3 + s * q ** 2


class Layer:
    def __init__(self, im, x, y):
        self.im, self.x, self.y = im, x, y
        self._a = im.getchannel("A")
        self._an = np.asarray(self._a, np.float32) / 255

    def _colar(self, base, im, x, y, alfa):
        base.paste(im, (x, y), Image.fromarray((np.clip(alfa, 0, 1) * 255).astype(np.uint8), "L"))

    def reveal(self, base, p, eixo="x", soft=0.22, alpha=1.0, dy=0):
        """Revela o elemento com uma máscara que avança (borda suave): 'wipe' de texto estilo cinema."""
        if p <= 0 or alpha <= 0.003:
            return
        h, w = self._an.shape
        n = w if eixo == "x" else h
        pos = (np.arange(n, dtype=np.float32) + 0.5) / n
        m = np.clip((p * (1 + soft) - pos) / soft, 0, 1)
        m = m[None, :] if eixo == "x" else m[:, None]
        self._colar(base, self.im, self.x, self.y + dy, self._an * m * alpha)

    def escala(self, base, s, alpha=1.0):
        """Desenha o elemento escalado em torno do próprio centro (pop / pulso)."""
        if alpha <= 0.003:
            return
        w, h = self.im.size
        nw, nh = max(1, int(w * s)), max(1, int(h * s))
        im = self.im.resize((nw, nh), Image.LANCZOS)
        a = np.asarray(im.getchannel("A"), np.float32) / 255 * alpha
        self._colar(base, im, self.x + (w - nw) // 2, self.y + (h - nh) // 2, a)

    def brilho(self, base, p, largura=0.35, forca=0.55, alpha=1.0, dy=0):
        """Faixa de luz diagonal passando sobre o elemento (p: 0→1)."""
        if p <= 0 or p >= 1 or alpha <= 0.003:
            return
        h, w = self._an.shape
        xs = (np.arange(w, dtype=np.float32) / w)[None, :]
        ys = (np.arange(h, dtype=np.float32) / h)[:, None] * 0.18
        c = -largura + p * (1 + 2 * largura)
        band = np.exp(-(((xs - ys) - c) / (largura / 2.6)) ** 2)
        self._colar(base, Image.new("RGB", self.im.size, (255, 255, 255)), self.x, self.y + dy, self._an * band * forca * alpha)

    def blit(self, base, alpha=1.0, dy=0):
        if alpha <= 0.003:
            return
        if alpha >= 0.997:
            base.paste(self.im, (self.x, self.y + dy), self.im); return
        a = self._a.point(lambda v: int(v * alpha))
        base.paste(self.im, (self.x, self.y + dy), a)


def _crop(full, pad=6):
    bb = full.getbbox()
    if not bb:
        return Layer(Image.new("RGBA", (1, 1)), 0, 0)
    l, t, r, b = bb
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(full.width, r + pad), min(full.height, b + pad)
    return Layer(full.crop((l, t, r, b)), l, t)


def texto(ctx, linhas, kind, size, fill, x, y, align="left", gap=1.12, sombra=True, maxw=None, trk=0.0):
    """Bloco de texto multilinha em supersampling 2x (serrilhado zero). x = âncora. Retorna Layer.
    sombra: True = deslocada (padrão aprovado) | "suave" = sombra difusa premium (profundidade sem escurecer a foto) | False.
    trk = espaçamento entre letras (px de design)."""
    from dataclasses import replace
    c2 = replace(ctx, W=ctx.W * 2, H=ctx.H * 2)
    full = Image.new("RGBA", (c2.W, c2.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(full)
    cy = y * 2
    for ln in linhas:
        f, s = fit(kind, ln, c2.px(size), c2.px(maxw) if maxw else c2.W)
        t2 = c2.px(trk) if trk else 0
        w = (sum(f.getlength(ch) for ch in ln) + t2 * (len(ln) - 1)) if trk else f.getlength(ln)
        x2 = x * 2
        px_ = x2 - w / 2 if align == "center" else (x2 - w if align == "right" else x2)
        if sombra is True:
            d.text((px_ + c2.px(2), cy + c2.px(3)), ln, font=f, fill=(0, 0, 0, 175))
        if trk:
            cx = px_
            for ch in ln:
                d.text((cx, cy), ch, font=f, fill=tuple(fill) + (255,)); cx += f.getlength(ch) + t2
        else:
            d.text((px_, cy), ln, font=f, fill=tuple(fill) + (255,))
        cy += int(s * gap)
    if sombra == "suave":                                  # sombra difusa: halo escuro suave atrás das letras
        from PIL import ImageFilter
        a = full.getchannel("A")
        sh = a.filter(ImageFilter.GaussianBlur(c2.px(9))).point(lambda v: int(v * 0.62))
        sh2 = a.filter(ImageFilter.GaussianBlur(c2.px(2.2))).point(lambda v: int(v * 0.40))
        base = Image.new("RGBA", full.size, (0, 0, 0, 0))
        for m, dy in ((sh, c2.px(5)), (sh2, c2.px(3))):
            lay = Image.new("RGBA", full.size, (8, 14, 26, 0)); lay.putalpha(m)
            lay = lay.transform(full.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy))
            base = Image.alpha_composite(base, lay)
        full = Image.alpha_composite(base, full)
    return _crop(full.resize((ctx.W, ctx.H), Image.LANCZOS), pad=(14 if sombra == "suave" else 6))


def etiqueta(ctx, texto, x, y, h=66, tam=28.6):
    """Etiqueta do cômodo: pílula carvão, indicador âmbar e texto (Inter Medium, só a 1ª maiúscula),
    tudo centralizado na vertical pela altura das maiúsculas. Supersampling 2x."""
    from dataclasses import replace
    c2 = replace(ctx, W=ctx.W * 2, H=ctx.H * 2)
    p2 = c2.px
    f = font("med", p2(tam))
    trk = p2(0.6)
    tw = sum(f.getlength(ch) for ch in texto) + trk * (len(texto) - 1)
    ph, dot = p2(h), p2(13)
    padl, gap, padr = p2(29), p2(14), p2(33)
    pw = int(padl + dot + gap + tw + padr)
    im = Image.new("RGBA", (pw + 8, ph + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, 4 + pw, 4 + ph), radius=ph // 2, fill=(34, 36, 40, 196))
    cy = 4 + ph / 2
    d.ellipse((4 + padl, cy - dot / 2, 4 + padl + dot, cy + dot / 2), fill=C.AMBER + (255,))
    bb = f.getbbox("H"); cap = bb[3] - bb[1]
    cx = 4 + padl + dot + gap
    for ch in texto:
        d.text((cx, cy + cap / 2), ch, font=f, fill=(244, 241, 235, 255), anchor="ls"); cx += f.getlength(ch) + trk
    im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
    return Layer(im, ctx.px(x) - 2, ctx.px(y) - 2)


def caixa(ctx, x, y, w, h, fill, raio=12, borda=None):
    full = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(full)
    d.rounded_rectangle((x, y, x + w, y + h), radius=ctx.px(raio), fill=fill, outline=borda)
    return _crop(full, 2)


def tag(ctx, texto_, x, y, kind="xbold", size=34, fundo=C.AMBER, cor=C.NAVY, align="left"):
    f = font(kind, ctx.px(size))
    w = f.getlength(texto_); padx, pady = ctx.px(22), ctx.px(12)
    bw, bh = int(w + 2 * padx), int(ctx.px(size) + 2 * pady)
    bx = x - bw // 2 if align == "center" else x
    full = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(full)
    d.rounded_rectangle((bx, y, bx + bw, y + bh), radius=ctx.px(10), fill=tuple(fundo) + (255,))
    d.text((bx + padx, y + pady - ctx.px(2)), texto_, font=f, fill=tuple(cor) + (255,))
    return _crop(full, 2)


def scrim(ctx, y0, y1, a_max, topo=False):
    """Degradê navy vertical (legibilidade do texto sobre foto)."""
    h = y1 - y0
    g = np.linspace(0, 1, h, dtype=np.float32)
    g = g[::-1] if topo else g
    alpha = (np.clip(g, 0, 1) ** 1.4 * a_max * 255).astype(np.uint8)
    arr = np.zeros((h, ctx.W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = C.NAVY
    arr[..., 3] = alpha[:, None]
    return Layer(Image.fromarray(arr, "RGBA"), 0, y0)


def logo(ctx, w):
    im = Image.open(C.LOGO).convert("RGBA")
    h = int(im.height * ctx.px(w) / im.width)
    return im.resize((ctx.px(w), h), Image.LANCZOS)


def marca_dagua(ctx, nome="Victor Borelli", sub="Captador Imobiliário", margem=64, topo=118, _ss=True, estilo=None):
    """Marca d'água pequena no canto superior direito: nome + subtítulo + logo LOG, tudo centralizado no mesmo eixo."""
    from PIL import ImageFilter
    if _ss:                                               # supersampling 2x → nitidez nos textos pequenos
        from dataclasses import replace
        L = marca_dagua(replace(ctx, W=ctx.W * 2, H=ctx.H * 2), nome, sub, margem, topo, _ss=False, estilo=estilo)
        w, h = max(1, L.im.width // 2), max(1, L.im.height // 2)
        return Layer(L.im.resize((w, h), Image.LANCZOS), L.x // 2, L.y // 2)
    px = ctx.px
    esp = estilo == "espacado"                           # mesma marca (cores/tamanho originais), um pouco mais alta e com mais ar entre nome e logo
    gap_logo = px(26) if esp else px(12)
    if esp:
        topo -= 30
    f1, f2 = font("semi", px(23)), font("med", px(15))
    lg = logo(ctx, 84)                                   # arquivo oficial, sem recolorir
    trk = px(1.5)                                           # espaçamento refinado no subtítulo
    t1 = f1.getlength(nome)
    t2 = sum(f2.getlength(c) for c in sub) + trk * (len(sub) - 1)
    pad = px(34)                                          # folga p/ sombra e tratamento local
    bw = int(max(t1, t2, lg.width) + 2 * pad)
    bh = int(pad + px(23) * 1.15 + px(5) + px(15) * 1.2 + gap_logo + lg.height + pad)
    txt = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)
    y = pad
    d.text(((bw - t1) / 2, y), nome, font=f1, fill=(245, 242, 236, 255)); y += int(px(23) * 1.15) + px(5)
    x = (bw - t2) / 2
    for c in sub:
        d.text((x, y), c, font=f2, fill=(236, 232, 224, 235)); x += f2.getlength(c) + trk
    y += int(px(15) * 1.2) + gap_logo
    lx = (bw - lg.width) // 2
    la = lg.getchannel("A")                                # contorno navy fino: a logo oficial (azul/branco) destaca em céu e parede clara
    cont = la.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(px(0.6)))
    navy = Image.new("RGBA", lg.size, (10, 22, 40, 0)); navy.putalpha(cont.point(lambda v: int(min(255, v * 1.15) * 0.78)))
    txt.alpha_composite(navy, (lx, y))
    txt.alpha_composite(lg, (lx, y))
    a = txt.getchannel("A")
    # tratamento local de legibilidade: sombra suave e muito discreta (sem caixa de fundo)
    sombra = Image.new("RGBA", (bw, bh), (8, 14, 24, 0))
    sombra.putalpha(a.filter(ImageFilter.GaussianBlur(px(7))).point(lambda v: int(v * 0.75)))
    halo = Image.new("RGBA", (bw, bh), (8, 14, 24, 0))
    halo.putalpha(a.filter(ImageFilter.GaussianBlur(px(26))).point(lambda v: min(110, int(v * 0.6))))
    im = Image.alpha_composite(Image.alpha_composite(halo, sombra), txt)
    return Layer(im, ctx.W - bw - px(margem - 20), px(topo - 24))


def fundo_navy(ctx):
    """Fundo navy com leve degradê vertical (cena de card/fechamento)."""
    g = np.linspace(0, 1, ctx.H, dtype=np.float32)[:, None, None]
    top = np.array(C.NAVY, np.float32); bot = np.array((10, 22, 40), np.float32)
    arr = (top * (1 - g) + bot * g) * np.ones((1, ctx.W, 1), np.float32)
    return Image.fromarray(arr.astype(np.uint8), "RGB")
