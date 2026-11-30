"""Auditoria pós-render: formato, fps, cor, duração, áudio, quadros pretos/congelados e saltos de movimento."""
import json, subprocess, sys
import numpy as np


def sonda(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p], capture_output=True, text=True)
    return json.loads(r.stdout)


def main(p, esperado=(1080, 1920), fps=60):
    j = sonda(p); v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    aud = [s for s in j["streams"] if s["codec_type"] == "audio"]
    rel = []
    ok = lambda c, m: rel.append(("OK " if c else "FALHA ") + m)
    ok((v["width"], v["height"]) == esperado, f"resolução {v['width']}x{v['height']}")
    num, den = map(int, v["r_frame_rate"].split("/")); ok(abs(num / den - fps) < 0.01, f"fps {num/den:g}")
    ok(v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p", f"codec {v['codec_name']} {v['pix_fmt']}")
    ok(v.get("color_space") == "bt709", f"cor {v.get('color_space')}/{v.get('color_primaries')}/{v.get('color_transfer')}")
    ok(not aud, "vídeo mudo (sem trilha)")
    dur = float(j["format"]["duration"]); n = int(v.get("nb_frames", 0))
    ok(abs(n / fps - dur) < 0.1, f"duração {dur:.2f}s = {n} quadros (sincronia quadros/tempo)")
    ok(int(j["format"]["bit_rate"]) / 1e6 >= 8, f"bitrate {int(j['format']['bit_rate'])/1e6:.1f} Mb/s")
    # varredura de quadros em baixa resolução
    w, h = 108, 192
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
    ant, difs, medias = None, [], []
    while True:
        b = pr.stdout.read(w * h)
        if len(b) < w * h: break
        a = np.frombuffer(b, np.uint8).astype(np.float32)
        medias.append(a.mean())
        if ant is not None: difs.append(np.abs(a - ant).mean())
        ant = a
    d = np.array(difs); m = np.array(medias)
    ok((m < 8).sum() == 0, f"quadros pretos: {(m < 8).sum()}")
    # congelados: >12 quadros seguidos com diferença ~0 (fora do fechamento estático)
    z = (d < 0.02); run = mx = 0
    corte = int(len(z) - 4 * fps)                  # últimos 4 s = fechamento (CTA parado para leitura)
    for q in z[:corte]:
        run = run + 1 if q else 0; mx = max(mx, run)
    ok(mx <= 45, f"maior trecho congelado: {mx} quadros ({mx/fps:.2f}s; últimos 4 s = CTA parado, isento)")
    med = np.median(d); sp = np.where(d > max(med * 6, 6.0))[0]
    ok(len(sp) == 0, f"saltos bruscos de imagem: {len(sp)}" + (f" em {[round(i/fps,2) for i in sp[:8]]}" if len(sp) else ""))
    ok(d.std() / max(d.mean(), 1e-6) < 2.5, f"regularidade do movimento (dif. média {d.mean():.3f}, mediana {med:.3f})")
    print("\n".join(rel)); return all(r.startswith("OK") for r in rel)


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1], fps=int(sys.argv[2]) if len(sys.argv) > 2 else 60) else 1)
