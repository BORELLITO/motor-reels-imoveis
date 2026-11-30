"""Teste de fumaça: gera fotos sintéticas (sem dados reais), roda compliance + prévia."""
import json, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from motor import config as C, render

def foto(path, w, h, seed):
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, w)[None, :, None]; y = np.linspace(0, 1, h)[:, None, None]
    base = np.array([rng.integers(60, 200, 3)], np.float32)
    arr = (base * (0.5 + 0.5 * x) * (0.6 + 0.4 * y)).astype(np.uint8)
    im = Image.fromarray(np.broadcast_to(arr, (h, w, 3)).copy())
    d = ImageDraw.Draw(im)
    for k in range(6):
        cx, cy = rng.integers(0, w), rng.integers(0, h)
        d.ellipse((cx - w // 9, cy - w // 9, cx + w // 9, cy + w // 9), fill=tuple(int(v) for v in rng.integers(0, 255, 3)))
    im.save(path, quality=90)

if __name__ == "__main__":
    tmp = Path(tempfile.mkdtemp())
    tamanhos = [(4000, 3000), (3000, 4000), (4000, 3000), (4000, 3000), (3000, 4000), (4000, 3000)]
    for i, (w, h) in enumerate(tamanhos, 1):
        foto(tmp / f"{i}.jpg", w, h, i)
    job = json.loads((ROOT / "jobs" / "exemplo.json").read_text())
    out = sys.argv[1] if len(sys.argv) > 1 else str(tmp / "teste.mp4")
    r = render.produzir(job, tmp, out, C.ctx_previa())
    print(json.dumps(r, ensure_ascii=False, indent=1))
    bloq = render.produzir({**job, "autorizacao_proprietario": False, "tipo": "Casa na Rua Tal"}, tmp, out, C.ctx_previa(), dry=True)
    assert bloq["status"] == "BLOQUEADO" and len(bloq["bloqueios"]) == 2, bloq
    print("compliance OK:", bloq["bloqueios"])
