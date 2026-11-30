#!/usr/bin/env python3
"""BOTÃO START:  python run.py jobs/minha-casa.json            (vídeo final 1080x1920)
                 python run.py jobs/minha-casa.json --previa   (540x960, rápido)
                 python run.py jobs/minha-casa.json --dry      (só plano + compliance)"""
import argparse, json, sys
from pathlib import Path
from motor import config as C, render

ap = argparse.ArgumentParser()
ap.add_argument("job"); ap.add_argument("--fotos"); ap.add_argument("--saida")
ap.add_argument("--musica", nargs="?", const="padrao", help="sem a flag = vídeo mudo; --musica = trilha bossa; --musica arq.mp3"); ap.add_argument("--previa", action="store_true"); ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
job = json.loads(Path(a.job).read_text(encoding="utf-8"))
slug = job.get("slug", Path(a.job).stem)
fotos = a.fotos or str(C.ROOT / "fotos" / slug)
saida = a.saida or str(C.ROOT / "saida" / f"{slug}{'_previa' if a.previa else ''}.mp4")
ctx = C.ctx_previa() if a.previa else C.ctx_full()
r = render.produzir(job, fotos, saida, ctx, a.musica, a.dry)
print(json.dumps(r, ensure_ascii=False, indent=1))
sys.exit(2 if r["status"] == "BLOQUEADO" else 0)
