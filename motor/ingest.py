"""CAMADA 1 — Entrada: lê a pasta de fotos numeradas (1,2,3...) na ordem da edição."""
import re
from pathlib import Path
from PIL import Image, ImageOps

EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
try:                                   # fotos de iPhone (HEIC)
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    EXT -= {".heic", ".heif"}


def listar(pasta):
    """Retorna ([(n, Path)...], avisos). Ordem = número no início do nome do arquivo."""
    itens, sem_num, avisos = [], [], []
    for p in Path(pasta).iterdir():
        if p.suffix.lower() not in EXT:
            continue
        m = re.match(r"\s*(\d+)", p.stem)
        (itens if m else sem_num).append((int(m.group(1)) if m else None, p))
    itens.sort(key=lambda x: (x[0], x[1].name))
    if not itens:
        raise SystemExit(f"Nenhuma foto numerada em {pasta} (esperado 1.jpg, 2.jpg, ...)")
    nums = [n for n, _ in itens]
    if len(set(nums)) != len(nums):
        avisos.append("Números repetidos nas fotos: mantive a ordem por nome.")
    faltam = sorted(set(range(nums[0], nums[-1] + 1)) - set(nums))
    if faltam:
        avisos.append(f"Faltam números na sequência: {faltam}")
    if sem_num:
        avisos.append(f"{len(sem_num)} arquivo(s) sem número ignorado(s): {[p.name for _, p in sem_num][:5]}")
    return itens, avisos


def carregar(path, max_side):
    """Abre, corrige rotação EXIF, converte RGB e limita o lado maior (economiza RAM)."""
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    if max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    return im


def aviso_resolucao(path):
    with Image.open(path) as im:
        w, h = im.size
    return f"{Path(path).name} tem {w}x{h} (baixa resolução)" if min(w, h) < 1000 else None
