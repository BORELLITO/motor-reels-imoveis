"""Mede onde o tempo do render vai (sem alterar nada): python scripts/medir_render.py jobs/<slug>.json [pasta_fotos] [--previa]"""
import json, subprocess, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from motor import config as C, render, ingest, transitions as T
from motor.grade import Grade


def main(job_p, pasta=None, previa=False, n=120):
    job = json.loads(Path(job_p).read_text(encoding="utf-8"))
    ctx = C.ctx_previa() if previa else C.ctx_full()
    fotos, _ = ingest.listar(pasta or C.ROOT / "fotos" / job.get("slug", Path(job_p).stem))
    t0 = time.time(); cenas = render.montar_cenas(job, fotos, ctx, []); t_prep = time.time() - t0
    plano = render.plano_transicoes(job, len(cenas), ctx)
    starts, total = render.linha_do_tempo(cenas, [p[1] for p in plano])
    print(f"preparo (fotos+profundidade): {t_prep:.1f}s | {len(cenas)} cenas | {total:.1f}s de vídeo = {int(total*ctx.fps)} quadros")
    def cena_t(i, k):  # tempo de n quadros de uma cena
        t = time.time()
        for f in range(n): np.asarray(cenas[i].frame(min(f / ctx.fps + 0.5, cenas[i].dur - 0.01)))
        return (time.time() - t) / n
    amostra = [1, len(cenas) // 2, len(cenas) - 3]
    por_q = [cena_t(i, 0) for i in amostra]
    print("cena (ms/quadro):", [f"{x*1000:.0f}" for x in por_q])
    a = np.asarray(cenas[1].frame(1.0)); b = np.asarray(cenas[2].frame(1.0))
    for nome in sorted({p[0] for p in plano}):
        t = time.time()
        for f in range(20): T.aplicar(nome, a, b, f / 19)
        print(f"transição {nome}: {(time.time()-t)/20*1000:.0f} ms/quadro")
    ac = job.get("acabamento", "fiel"); g = Grade(ctx, grao=0.0, vinheta=0.0, contraste=0.03) if ac == "suave" else None
    if g:
        t = time.time()
        for _ in range(20): g(a)
        print(f"grade suave: {(time.time()-t)/20*1000:.0f} ms/quadro")
    t = time.time(); enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ctx.W}x{ctx.H}", "-r", str(ctx.fps), "-i", "-",
        "-c:v", "libx264", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-preset", ctx.preset, "-crf", str(ctx.crf), "-x264-params", "aq-mode=3:deblock=-1,-1", "/tmp/_enc.mp4"], stdin=subprocess.PIPE)
    for _ in range(n): enc.stdin.write(a.tobytes())
    enc.stdin.close(); enc.wait(); te = (time.time() - t) / n
    print(f"encode x264 ({ctx.preset} crf {ctx.crf}): {te*1000:.0f} ms/quadro")
    nq = int(total * ctx.fps)
    print(f"estimativa: geração {np.mean(por_q)*nq/60:.1f} min + encode {te*nq/60:.1f} min (serial) → ver real no render")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(args[0], args[1] if len(args) > 1 else None, "--previa" in sys.argv)
