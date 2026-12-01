#!/usr/bin/env python3
"""Folha de contato = 1 imagem para revisar TUDO (economiza token e tempo).
  python scripts/folha_contato.py fotos/<slug>            → miniaturas numeradas das fotos (conferir ordem/duplicadas)
  python scripts/folha_contato.py saida/<slug>_previa.mp4 → quadros do vídeo a cada N s (conferir legendas/cortes/distorção)
Saída: saida/<nome>_folha.png (ignorada pelo Git)."""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def _tile(im, w, h, rot):
    im = im.convert("RGB"); im.thumbnail((w, h)); t = Image.new("RGB", (w, h), (16, 22, 34)); t.paste(im, ((w - im.width) // 2, (h - im.height) // 2))
    ImageDraw.Draw(t).text((6, 4), rot, fill=(255, 220, 0)); return t


def main(alvo, n=18, cols=9, w=216, h=384):
    p = Path(alvo)
    if p.is_dir():
        fs = sorted([f for f in p.iterdir() if f.suffix.lower() in (".jpg", ".jpeg", ".png")], key=lambda f: (len(f.stem), f.stem))
        tiles = [_tile(Image.open(f), w, h, f.stem) for f in fs]
    else:
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
        tiles = []
        for i in range(n):
            t = 1 + i * (d - 3) / max(n - 1, 1); tmp = ROOT / "saida" / "_q.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(p), "-frames:v", "1", str(tmp)], check=True)
            tiles.append(_tile(Image.open(tmp), w, h, f"{t:.0f}s")); tmp.unlink()
    rows = -(-len(tiles) // cols); S = Image.new("RGB", (cols * w, rows * h))
    for i, t in enumerate(tiles):
        S.paste(t, ((i % cols) * w, (i // cols) * h))
    out = ROOT / "saida" / f"{p.stem}{'_fotos' if p.is_dir() else ''}_folha.png"; out.parent.mkdir(exist_ok=True); S.save(out); print(out, f"{len(tiles)} quadros")


if __name__ == "__main__":
    main(sys.argv[1])
