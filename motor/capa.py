"""Capa automática (1080x1920): quadro da abertura com o gancho completo + conferência da zona segura da grade 3:4 do perfil."""
from pathlib import Path
from PIL import Image


def _camadas(cena):
    L = [e[0] for e in (cena.gancho or [])] + [l for l in (cena.titulo or []) if l] + list(cena.rotulo or [])
    return [l for l in L if hasattr(l, "im")]


def gerar(cena, ctx, saida_png):
    """Salva <slug>_capa.png (9:16) e <slug>_capa_grade.png (recorte central 3:4 = como aparece na grade do perfil).
    Retorna dict com a conferência: todo texto da capa dentro de y∈[12,5%..87,5%] da altura (240–1680 em 1920)."""
    saida_png = Path(saida_png)
    t = min(3.7, cena.dur - 0.7)                       # gancho completo visível, antes do fade de saída
    frame = cena.frame(t).convert("RGB")
    frame.save(saida_png, optimize=True)
    h3 = int(ctx.W * 4 / 3); y0 = (ctx.H - h3) // 2
    frame.crop((0, y0, ctx.W, y0 + h3)).save(saida_png.with_name(saida_png.stem + "_grade.png"), optimize=True)
    seg = (y0, y0 + h3)
    fora = [(l.y, l.y + l.im.height) for l in _camadas(cena) if l.y < seg[0] or l.y + l.im.height > seg[1]]
    ok_x = all(l.x >= 0 and l.x + l.im.width <= ctx.W for l in _camadas(cena))
    return dict(capa=str(saida_png), zona_segura_y=seg, texto_fora_da_grade=fora, ok=(not fora and ok_x))
