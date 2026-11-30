"""Capa profissional (1080x1920): foto cheia + degradê navy + título forte (tipo/cidade) + faixa de dados + assinatura.
Tudo dentro da zona segura da grade 3:4 do perfil (y 240–1680). Só usa dados do job; nada inventado."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
from . import config as C, graphics as G, motion as M

SS = 2                                                   # supersampling (textos nítidos)
Y_MIN, Y_MAX = 240, 1680                                 # zona segura (1080x1920)


def _foto(cena, W, H):
    return M.quadro(cena.img_hi, "zoom_in", 0.0, (W, H), cena.foco).convert("RGB")


def _gradiente(W, H, y0, y1, a_max):
    g = np.clip((np.arange(H) - y0) / max(1, y1 - y0), 0, 1) ** 1.1
    arr = np.zeros((H, W, 4), np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = C.NAVY
    arr[..., 3] = (g * a_max * 255).astype(np.uint8)[:, None]
    return Image.fromarray(arr, "RGBA")


def gerar(cena, ctx, saida_png, job=None):
    """Salva <slug>_capa.png (9:16) e _capa_grade.png (recorte central 3:4 = grade do perfil).
    Retorna dict com a conferência da zona segura."""
    job = job or {}
    k = ctx.H / 1920.0                                   # escala do design (1080x1920) p/ o contexto
    W, H = ctx.W * SS, ctx.H * SS
    s = lambda v: int(round(v * k * SS))                 # px de design -> px do canvas 2x
    base = _foto(cena, W, H).convert("RGBA")
    base.alpha_composite(_gradiente(W, H, s(760), s(1560), 0.95))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ext = []                                             # (y0, y1) de cada elemento, em px de design (conferência)
    mx = 72; larg = 1080 - 2 * mx

    def fonte(kind, size, txt, maxw=larg):
        f, sz = G.fit(kind, txt, s(size), s(maxw)); return f, sz

    def texto(txt, kind, size, cor, x, y, maxw=larg, trk=0.0):
        f, sz = fonte(kind, size, txt, maxw)
        if trk:
            cx = s(x)
            for ch in txt:
                d.text((cx, s(y)), ch, font=f, fill=tuple(cor) + (255,)); cx += f.getlength(ch) + s(trk)
        else:
            d.text((s(x), s(y)), txt, font=f, fill=tuple(cor) + (255,))
        ext.append((y, y + sz / (k * SS)))
        return sz / (k * SS)

    tipo = (job.get("titulo") or job.get("tipo") or "Casa").upper()
    cidade = (job.get("cidade") or "Americana")
    g = job.get("gancho") or {}
    detalhe = g.get("detalhe") or ""; preco = g.get("preco") or ""
    area, local = (detalhe.split("|", 1) + [""])[:2] if "|" in detalhe else ("", detalhe)
    area, local = area.strip(), local.strip()

    # --- assinatura (rodapé da zona segura) ---
    y = 1636
    lg = G.logo(ctx, 1) if False else Image.open(C.LOGO).convert("RGBA")
    lw = s(132); lh = int(lg.height * lw / lg.width); lg = lg.resize((lw, lh), Image.LANCZOS)
    chip_h = s(74); chip_w = lw + s(40); cy0 = s(y) - chip_h
    d.rounded_rectangle((W - s(mx) - chip_w, cy0, W - s(mx), cy0 + chip_h), radius=s(18), fill=(245, 241, 234, 255))
    ov.alpha_composite(lg, (W - s(mx) - chip_w + (chip_w - lw) // 2, cy0 + (chip_h - lh) // 2))
    f1, f2 = G.font("semi", s(36)), G.font("med", s(25))
    d.text((s(mx), cy0 + s(2)), "Victor Borelli", font=f1, fill=(255, 255, 255, 255))
    d.text((s(mx), cy0 + s(46)), "Captador · LOG Consultoria Imobiliária", font=f2, fill=(245, 241, 234, 215))
    ext.append((y - 74 / k / 1.0 * k, y))
    d.rectangle((s(mx), s(y - 74 - 28), s(1080 - mx), s(y - 74 - 26)), fill=(255, 255, 255, 60))     # fio fino
    y = y - 74 - 28 - 38                                 # topo do bloco de dados (base)

    # --- preço ---
    if preco:
        sz = 92; y -= sz * 1.05
        texto(preco, "black", sz, C.WHITE, mx, y)
        y -= 26
    # --- linha de dados: pílula âmbar (área) + local ---
    if area or local:
        sz = 34; hh = 66; y -= hh
        xx = mx
        if area:
            f, szp = fonte("xbold", sz, area)
            tw = f.getlength(area) / SS
            d.rounded_rectangle((s(xx), s(y), s(xx + tw / k + 44), s(y + hh)), radius=s(14), fill=tuple(C.AMBER) + (255,))
            d.text((s(xx + 22), s(y + (hh - sz) / 2 - 2)), area, font=f, fill=tuple(C.NAVY) + (255,))
            xx += tw / k + 44 + 22
        if local:
            texto(local, "semi", sz, C.OFFWHITE, xx, y + (hh - sz) / 2 - 2, maxw=1080 - mx - xx)
        ext.append((y, y + hh)); y -= 34
    # --- fio âmbar + título ---
    d.rectangle((s(mx), s(y - 8), s(mx + 120), s(y - 2)), fill=tuple(C.AMBER) + (255,)); y -= 8 + 32
    h2 = texto(f"EM {cidade.upper()}", "xbold", 66, C.AMBER, mx, y - 66 * 1.0, trk=3.0); y -= 66 * 1.0 + 14
    h1 = 176; y -= h1
    texto(tipo, "black", h1, C.WHITE, mx, y)
    base.alpha_composite(ov)
    saida_png = Path(saida_png)
    out = base.convert("RGB").resize((ctx.W, ctx.H), Image.LANCZOS)
    out.save(saida_png, optimize=True)
    h3 = int(ctx.W * 4 / 3); y0 = (ctx.H - h3) // 2
    out.crop((0, y0, ctx.W, y0 + h3)).save(saida_png.with_name(saida_png.stem + "_grade.png"), optimize=True)
    seg = (int(Y_MIN * k), int(Y_MAX * k))
    fora = [(round(a), round(b)) for a, b in ext if a < Y_MIN or b > Y_MAX]
    topo_texto = min(a for a, _ in ext)
    return dict(capa=str(saida_png), zona_segura_y=(Y_MIN, Y_MAX), texto_topo_y=round(topo_texto), texto_fora_da_grade=fora, ok=not fora)
