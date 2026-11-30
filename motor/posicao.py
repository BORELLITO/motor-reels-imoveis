"""Posição ESTRATÉGICA do gancho: analisa a 1ª foto (nos quadros em que o gancho aparece) e escolhe o layout cujo bloco de texto
cobre a região MENOS importante (saliência + detalhe/bordas + peso do centro). Só decide posição: nenhum pixel da foto é alterado."""
import hashlib
import numpy as np
import cv2

AW, AH = 180, 320                                      # resolução da análise (9:16)


def _saliencia(gray):
    """Resíduo espectral (Hou & Zhang 2007): regiões 'diferentes do resto' = prováveis pontos de interesse."""
    f = np.fft.fft2(gray.astype(np.float32) / 255.0)
    mag, fase = np.abs(f), np.angle(f)
    log = np.log(mag + 1e-6)
    res = log - cv2.blur(log, (3, 3))
    s = np.abs(np.fft.ifft2(np.exp(res + 1j * fase))) ** 2
    s = cv2.GaussianBlur(s.astype(np.float32), (0, 0), 3)
    return (s - s.min()) / max(float(np.ptp(s)), 1e-9)


def mapa_importancia(frames):
    """frames: lista de imagens PIL/np do enquadramento SEM texto. Retorna mapa 0..1 (1 = importante, não cobrir)."""
    acc = np.zeros((AH, AW), np.float32)
    yy, xx = np.mgrid[0:AH, 0:AW].astype(np.float32)
    centro = np.exp(-(((xx - AW * 0.5) / (AW * 0.45)) ** 2 + ((yy - AH * 0.42) / (AH * 0.40)) ** 2))
    for fr in frames:
        a = np.asarray(fr.convert("RGB") if hasattr(fr, "convert") else fr)
        g = cv2.cvtColor(cv2.resize(a, (AW, AH), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2GRAY)
        sal = _saliencia(g)
        gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1)
        ed = cv2.GaussianBlur(np.hypot(gx, gy), (0, 0), 2)
        ed = np.clip(ed / max(float(np.percentile(ed, 95)), 1e-6), 0, 1)
        acc += 0.50 * sal + 0.35 * ed + 0.15 * centro
    return acc / max(len(frames), 1)


def _bbox(E, ctx):
    xs0 = [l.x for l, *_ in E]; ys0 = [l.y for l, *_ in E]
    xs1 = [l.x + l.im.width for l, *_ in E]; ys1 = [l.y + l.im.height for l, *_ in E]
    return min(xs0), min(ys0), max(xs1), max(ys1)


def escolher_layout(ctx, frames, gancho, slug="", candidatos=None):
    """Retorna (nome_do_layout, {layout: custo}). Empates (≤ 8 % do melhor) desempatam pelo slug → variedade entre vídeos."""
    from . import layouts
    from .scenes import bloco_gancho
    imp = mapa_importancia(frames)
    custos = {}
    for nome in (candidatos or layouts.ORDEM):
        x0, y0, x1, y1 = _bbox(bloco_gancho(ctx, gancho, layouts.LAYOUTS[nome]), ctx)
        k = AW / ctx.W
        r = imp[max(int(y0 * k) - 2, 0):int(y1 * k) + 2, max(int(x0 * k) - 2, 0):int(x1 * k) + 2]
        custos[nome] = float(r.mean()) + (0.0 if layouts.LAYOUTS[nome]["hook"] == "baixo" else 0.03)   # leve preferência por baixo (piso, preserva a fachada)
    melhor = min(custos.values())
    perto = sorted(n for n, c in custos.items() if c <= melhor * 1.08)
    nome = perto[int(hashlib.md5(str(slug).encode()).hexdigest(), 16) % len(perto)]
    return nome, {n: round(c, 3) for n, c in custos.items()}
