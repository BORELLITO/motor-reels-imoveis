"""CAMADA 3 — Transições entre cenas (numpy puro; sem recompilar ffmpeg)."""
import numpy as np
from PIL import Image
from .motion import ease

_grid = {}


def _xy(h, w):
    k = (h, w)
    if k not in _grid:
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        _grid[k] = (xs / w, ys / h)
    return _grid[k]


def _zoom(a, s):
    """Zoom central em array uint8 (s>=1)."""
    s = max(float(s), 1.0)
    h, w = a.shape[:2]
    cw, ch = w / s, h / s
    l, t = (w - cw) / 2, (h - ch) / 2
    im = Image.fromarray(a).resize((w, h), Image.BILINEAR, box=(l, t, l + cw, t + ch))
    return np.asarray(im)


def _mix(a, b, m):
    m = m[..., None] if m.ndim == 2 else m
    return (a.astype(np.float32) * (1 - m) + b.astype(np.float32) * m).astype(np.uint8)


def fade(a, b, p):
    return _mix(a, b, np.float32(p) * np.ones(a.shape[:2], np.float32))


def wipe(a, b, p):
    xn, _ = _xy(*a.shape[:2]); w = 0.22
    return _mix(a, b, np.clip((p * (1 + w) - xn) / w, 0, 1))


def push(a, b, p):
    h, w = a.shape[:2]; off = int(p * w)
    out = np.empty_like(a)
    out[:, :w - off] = a[:, off:]
    out[:, w - off:] = b[:, :off]
    return out


def whip(a, b, p):
    """Push horizontal com desfoque direcional (pico no meio) — movimento de câmera rápido."""
    out = push(a, b, p)
    k = int(56 * np.sin(np.pi * min(max(p, 0), 1)))
    if k >= 3:
        try:
            import cv2
            out = cv2.blur(out, (k, 1))
        except ImportError:
            pass
    return out


def slideup(a, b, p):
    h, w = a.shape[:2]; off = int(p * h)
    out = np.empty_like(a)
    out[:h - off] = a[off:]
    out[h - off:] = b[:off]
    return out


def zoomthru(a, b, p):
    return fade(_zoom(a, 1 + 0.30 * p), _zoom(b, 1.15 - 0.15 * p), p)


def iris(a, b, p):
    xn, yn = _xy(*a.shape[:2]); h, w = a.shape[:2]
    d = np.sqrt(((xn - .5) * w) ** 2 + ((yn - .5) * h) ** 2)
    r = p * np.hypot(w, h) / 2 * 1.1; soft = 0.12 * w
    return _mix(a, b, np.clip((r - d) / soft + 0.5, 0, 1))


def dipwhite(a, b, p):
    w = np.full_like(a, 255)
    return fade(a, w, p * 2) if p < .5 else fade(w, b, (p - .5) * 2)


def corte(a, b, p):
    return b if p >= 0.5 else a


def dolly(a, b, p):
    """Cross-zoom suave: a cena que sai avança e a que entra assenta (sensação de câmera atravessando o ambiente)."""
    return fade(_zoom(a, 1 + 0.07 * p), _zoom(b, 1.07 - 0.07 * p), p)


def luz(a, b, p):
    """Dissolvência com brilho quente suave no meio (vazamento de luz / bloom cinematográfico)."""
    o = fade(a, b, p).astype(np.float32)
    k = 0.20 * np.sin(np.pi * min(max(p, 0), 1)) ** 2
    quente = np.array([255, 242, 222], np.float32)
    return np.clip(o + (quente - o) * k, 0, 255).astype(np.uint8)


def dipblack(a, b, p):
    """Mergulho no escuro (navy profundo) — troca de pavimento/ambiente."""
    n = np.empty_like(a); n[...] = (10, 16, 28)
    return fade(a, n, p * 2) if p < .5 else fade(n, b, (p - .5) * 2)


def _shift(a, dx):
    import cv2
    h, w = a.shape[:2]
    return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, 0]]), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def deslize(a, b, p):
    """Deslize-dissolvência: as duas cenas derivam ~10% da largura em sub-pixel enquanto se fundem (continuidade de panorâmica)."""
    w = a.shape[1]
    return fade(_shift(a, -0.10 * w * p), _shift(b, 0.10 * w * (1 - p)), p)


TRANSICOES = dict(dolly=dolly, luz=luz, dipblack=dipblack, deslize=deslize, corte=corte, fade=fade, wipe=wipe, push=push, whip=whip, slideup=slideup,
                  zoomthru=zoomthru, iris=iris, dipwhite=dipwhite)


def aplicar(nome, a, b, p01):
    return TRANSICOES[nome](a, b, ease(p01))
