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


class Layer:
    def __init__(self, im, x, y):
        self.im, self.x, self.y = im, x, y
        self._a = im.getchannel("A")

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


def texto(ctx, linhas, kind, size, fill, x, y, align="left", gap=1.12, sombra=True, maxw=None):
    """Bloco de texto multilinha. x = âncora (esq/centro/dir conforme align). Retorna Layer."""
    full = Image.new("RGBA", (ctx.W, ctx.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(full)
    cy = y
    for ln in linhas:
        f, s = fit(kind, ln, ctx.px(size), ctx.px(maxw) if maxw else ctx.W)
        w = f.getlength(ln)
        px_ = x - w / 2 if align == "center" else (x - w if align == "right" else x)
        if sombra:
            d.text((px_ + ctx.px(2), cy + ctx.px(3)), ln, font=f, fill=(0, 0, 0, 120))
        d.text((px_, cy), ln, font=f, fill=tuple(fill) + (255,))
        cy += int(s * gap)
    return _crop(full)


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


def fundo_navy(ctx):
    """Fundo navy com leve degradê vertical (cena de card/fechamento)."""
    g = np.linspace(0, 1, ctx.H, dtype=np.float32)[:, None, None]
    top = np.array(C.NAVY, np.float32); bot = np.array((10, 22, 40), np.float32)
    arr = (top * (1 - g) + bot * g) * np.ones((1, ctx.W, 1), np.float32)
    return Image.fromarray(arr.astype(np.uint8), "RGB")
