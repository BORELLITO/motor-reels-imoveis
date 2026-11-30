"""CAMADA 2b — Profundidade (para câmera 2.5D). Modelo ONNX real (preferido) ou heurística."""
import hashlib
from pathlib import Path
import numpy as np
from . import config as C

MODELO = C.ROOT / "models" / "depth_anything_v2_small.onnx"
CACHE = C.ROOT / "cache"


def _norm(d):
    d = d.astype(np.float32); lo, hi = np.percentile(d, 2), np.percentile(d, 98)
    return np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1)


_SESS = None


def _onnx(img):
    global _SESS
    import onnxruntime as ort, cv2
    if _SESS is None:
        _SESS = ort.InferenceSession(str(MODELO), providers=["CPUExecutionProvider"])
    sess = _SESS
    inp = sess.get_inputs()[0]
    a = np.asarray(img.convert("RGB"), np.float32) / 255
    h, w = a.shape[:2]; s = 518 / max(h, w)
    nh, nw = max(14, int(h * s) // 14 * 14), max(14, int(w * s) // 14 * 14)
    a = cv2.resize(a, (nw, nh), interpolation=cv2.INTER_CUBIC)
    a = (a - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    x = a.transpose(2, 0, 1)[None].astype(np.float16 if "float16" in inp.type else np.float32)
    d = np.squeeze(sess.run(None, {inp.name: x})[0]).astype(np.float32)   # maior = mais perto
    return _norm(cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC))


def _heuristica(img):
    """Plano de baixa qualidade: chão perto (embaixo) e bordas mais perto que o centro. Sem modelo."""
    import cv2
    w, h = 256, 456
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ramp = yy / h
    r = np.clip(np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)), 0, 1)
    d = cv2.GaussianBlur(0.55 * ramp + 0.45 * r, (0, 0), 14)
    return _norm(cv2.resize(d, img.size, interpolation=cv2.INTER_LINEAR))


SHA256 = "2df6223f206b5164e21f664ace61dabeb9bb6a49b8b5a3e00510b4807d0f5b04"
_ok_sha = {}


def checksum_ok():
    """True se o modelo presente é exatamente o Depth Anything V2 Small esperado (verificado 1x por execução)."""
    if "v" not in _ok_sha:
        h = hashlib.sha256()
        with open(MODELO, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
        _ok_sha["v"] = h.hexdigest() == SHA256
    return _ok_sha["v"]


def disponivel():
    return MODELO.exists()


def estimar(img, chave=None):
    """Retorna (mapa 0..1 com 1 = perto, origem). Cache em disco por foto."""
    modo = "onnx" if disponivel() else "heuristica"
    key = hashlib.md5(f"{chave}{img.size}{modo}".encode()).hexdigest()[:16]
    f = CACHE / f"{key}.npy"
    if chave and f.exists():
        return np.load(f), modo
    d = _onnx(img) if modo == "onnx" else _heuristica(img)
    if chave:
        CACHE.mkdir(exist_ok=True); np.save(f, d.astype(np.float16))
    return d, modo
