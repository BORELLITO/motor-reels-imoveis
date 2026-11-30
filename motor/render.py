"""CAMADA 9 — Orquestração: job + fotos -> linha do tempo -> frames -> mp4 com áudio."""
import subprocess, tempfile, time
from pathlib import Path
import numpy as np
from . import config as C, ingest, depth as profundidade, motion as M, transitions as T, audio, compliance, scenes
from .grade import Grade


def montar_cenas(job, fotos, ctx, avisos_cam=None):
    avisos_cam = [] if avisos_cam is None else avisos_cam
    n = len(fotos)
    if job.get("foto_s"):                           # duração fixa por foto (vídeo de casa completa, mais lento)
        dur_foto = float(job["foto_s"])
    else:
        dur_foto = C.FOTO_S if n * C.FOTO_S <= C.TETO_FOTOS_S else max(C.FOTO_MIN_S, C.TETO_FOTOS_S / n)
    rot = {str(k): v for k, v in (job.get("rotulos") or {}).items()}
    foco = {str(k): v for k, v in (job.get("foco") or {}).items()}
    mov = {str(k): v for k, v in (job.get("movimentos") or {}).items()}
    cam = {str(k): v for k, v in (job.get("cameras") or {}).items()}
    cam_pad = job.get("camera", "normal")
    enq = {str(k): v for k, v in (job.get("enquadramentos") or {}).items()}
    enq_pad = job.get("enquadramento", "cobrir")
    titulo = job.get("titulo")
    tipo = (job.get("tipo") or "Casa"); bairro = job.get("bairro") or ""; cidade = job.get("cidade") or "Americana"
    lista = []
    for i, (num, path) in enumerate(fotos):
        img = ingest.carregar(path, ctx.max_side)
        preset = M.escolher(i, *img.size, mov.get(str(num)))
        t = ((titulo or tipo), bairro and (f"em {bairro}" if not titulo else bairro), cidade) if i == 0 else None
        d = dur_foto + (0.6 if i == 0 else 0)
        modo = enq.get(str(num), enq_pad)
        if modo == "auto":
            modo = "painel" if img.width / img.height >= 1.2 else "cobrir"
        dep = None
        if cam.get(str(num), cam_pad) == "2.5d":
            dep, origem = profundidade.estimar(img, f"{path.name}{path.stat().st_size}{ctx.max_side}")
            avisos_cam.append(origem)
        lista.append(scenes.FotoCena(ctx, img, preset, tuple(foco.get(str(num), (0.5, 0.5))), d, t, rot.get(str(num)), modo, dep,
                                    inverso=bool(i % 2), lateral=1.0 if (i // 2) % 2 == 0 else -1.0))
    if job.get("dados") or job.get("diferenciais"):
        lista.append(scenes.CardCena(ctx, job.get("dados") or {}, job.get("diferenciais"), C.CARD_S))
    lista.append(scenes.FechamentoCena(ctx, job.get("cta", "VENDER"), job.get("arroba", C.HANDLE), publico=job.get("publico", "comprador")))
    return lista


def linha_do_tempo(cenas):
    starts, t = [], 0.0
    for c in cenas:
        starts.append(t); t += c.dur - C.TRANSICAO_S
    return starts, starts[-1] + cenas[-1].dur


def produzir(job, pasta_fotos, saida, ctx, musica=None, dry=False):
    C.TRANSICAO_S = float(job.get("transicao_s", 0.5))   # transição mais longa = mais cinematográfica
    status, bloqueios, avisos = compliance.checar(job)
    fotos, av2 = ingest.listar(pasta_fotos)
    avisos += av2 + [a for a in (ingest.aviso_resolucao(p) for _, p in fotos) if a]
    if bloqueios:
        return dict(status=status, bloqueios=bloqueios, avisos=avisos)
    origens = []
    cenas = montar_cenas(job, fotos, ctx, origens)
    if "heuristica" in origens:
        avisos.append("Câmera 2.5D SEM modelo de profundidade (heurística, qualidade menor). Coloque models/depth_anything_v2_small.onnx para o modo real.")
    starts, total = linha_do_tempo(cenas)
    if total > 90:
        avisos.append(f"Vídeo com {total:.0f}s: acima de 90s não cabe como Reel. Reduza foto_s ou o número de fotos.")
    modo = C.TRANSICOES.get(job.get("transicoes", "dinamico"), C.TRANSICOES["dinamico"])
    trans = [modo[k % len(modo)] for k in range(len(cenas) - 1)]
    if len(cenas) > 1:
        trans[-1] = "fade" if job.get("transicoes") == "cinema" else "wipe"   # entrada limpa no fechamento
    info = dict(status=status, avisos=avisos, fotos=len(fotos), cenas=len(cenas),
                duracao_s=round(total, 1), transicoes=trans)
    if dry:
        return info
    saida = Path(saida); saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    mudo, wav = tmp / "mudo.mp4", tmp / "audio.m4a"
    grade = (lambda a: a) if job.get("acabamento", "fiel") == "fiel" else Grade(ctx)   # "fiel" = sem contraste/vinheta/grão (cores originais)
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{ctx.W}x{ctx.H}", "-r", str(ctx.fps), "-i", "-", "-c:v", "libx264",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                            "-preset", ctx.preset, "-crf", str(ctx.crf), "-profile:v", "high",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(mudo)],
                           stdin=subprocess.PIPE)
    t0 = time.time(); nf = int(round(total * ctx.fps))
    for f in range(nf):
        t = f / ctx.fps
        ativos = [i for i, c in enumerate(cenas) if starts[i] <= t < starts[i] + c.dur] or [len(cenas) - 1]
        a = np.asarray(cenas[ativos[0]].frame(t - starts[ativos[0]]))
        if len(ativos) > 1:
            j = ativos[1]
            b = np.asarray(cenas[j].frame(t - starts[j]))
            a = T.aplicar(trans[ativos[0]], a, b, (t - starts[j]) / C.TRANSICAO_S)
        enc.stdin.write(grade(a).tobytes())
    enc.stdin.close(); enc.wait()
    if musica:                                   # padrão: SEM música (Victor coloca no Instagram)
        audio.preparar(total, wav, musica)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(wav), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                        str(saida)], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-c", "copy", "-an",
                        "-movflags", "+faststart", str(saida)], check=True)
    from . import legenda
    saida.with_name(saida.stem + "_legenda.md").write_text(legenda.gerar(job), encoding="utf-8")
    info.update(saida=str(saida), frames=nf, render_s=round(time.time() - t0))
    return info
