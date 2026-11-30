"""Auditoria pós-render: formato, fps, cor, duração, áudio, quadros pretos/congelados e saltos de movimento."""
import json, subprocess
import numpy as np


def sonda(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)], capture_output=True, text=True)
    return json.loads(r.stdout)


def auditar(p, esperado=(1080, 1920), fps=60, janelas=(), mudo=True):
    """janelas: [(ini_s, fim_s)] de transições com salto esperado (ex.: dipblack), isentas do teste de saltos/pretos."""
    j = sonda(p); v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    aud = [s for s in j["streams"] if s["codec_type"] == "audio"]
    rel = []
    ok = lambda c, m: rel.append(("OK " if c else "FALHA ") + m)
    ok((v["width"], v["height"]) == esperado, f"resolução {v['width']}x{v['height']}")
    num, den = map(int, v["r_frame_rate"].split("/")); ok(abs(num / den - fps) < 0.01, f"fps {num/den:g}")
    ok(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p", f"codec {v['codec_name']} {v['pix_fmt']}")
    ok(v.get("color_space") == "bt709", f"cor {v.get('color_space')}/{v.get('color_primaries')}/{v.get('color_transfer')}")
    if mudo: ok(not aud, "vídeo mudo (sem trilha)")
    dur = float(j["format"]["duration"]); n = int(v.get("nb_frames", 0))
    ok(abs(n / fps - dur) < 0.1, f"duração {dur:.2f}s = {n} quadros (sincronia quadros/tempo)")
    br = int(j["format"].get("bit_rate", 0)) / 1e6
    ok(br >= (8 if esperado[0] >= 1080 else 2), f"bitrate {br:.1f} Mb/s")
    w, h = 108, 192
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(p), "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    ant, difs, medias = None, [], []
    while True:
        b = pr.stdout.read(w * h)
        if len(b) < w * h: break
        a = np.frombuffer(b, np.uint8).astype(np.float32)
        medias.append(a.mean())
        if ant is not None: difs.append(np.abs(a - ant).mean())
        ant = a
    d = np.array(difs); m = np.array(medias)
    isento = np.zeros(len(d), bool)
    for ini, fim in janelas:
        isento[max(int(ini * fps) - 2, 0):int(fim * fps) + 3] = True
    ok((m < 8).sum() == 0, f"quadros pretos: {(m < 8).sum()}")
    z = (d < 0.02); run = mx = 0
    corte = int(len(z) - 4 * fps)
    for q in z[:corte]:
        run = run + 1 if q else 0; mx = max(mx, run)
    ok(mx <= 45, f"maior trecho congelado: {mx} quadros ({mx/fps:.2f}s; últimos 4 s = CTA parado, isento)")
    med = np.median(d); sp = np.where((d > max(med * 6, 6.0)) & ~isento)[0]
    ok(len(sp) == 0, f"saltos bruscos de imagem: {len(sp)}" + (f" em {[round(i/fps,2) for i in sp[:8]]}" if len(sp) else "")
       + (f" (isentas {len(janelas)} transições dipblack)" if janelas else ""))
    dd = d[~isento] if (~isento).any() else d
    ok(dd.std() / max(dd.mean(), 1e-6) < 2.5, f"regularidade do movimento (dif. média {dd.mean():.3f}, mediana {med:.3f})")
    return all(r.startswith("OK") for r in rel), rel
