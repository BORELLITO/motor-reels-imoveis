"""CAMADA 2c — Câmera 2.5D cinematográfica: o MESMO movimento de câmera do preset (recorte sub-pixel) +
paralaxe por profundidade de amplitude mínima. O campo de deslocamento é suave e limitado (sem rasgos,
sem duplicação em vidro/espelho, sem esticar bordas). Sem IA generativa: só reamostra pixels da foto."""
import numpy as np
from . import motion as M

PARALAXE = 0.16        # fração do deslocamento lateral da câmera aplicada como paralaxe (perto desloca mais)
DOLLY = 0.020          # escala radial extra por profundidade durante aproximação/afastamento
MAX_PX = 0.011         # teto do deslocamento extra, em fração da largura da janela (≈ 9 px a 815 px)


def preparar_profundidade(depth, img_gray):
    """Profundidade suavizada 'ciente da imagem': guided filter (bordas alinhadas à foto) + gaussiana larga."""
    import cv2
    d = np.ascontiguousarray(depth, dtype=np.float32)
    h, w = d.shape
    g = np.ascontiguousarray(cv2.resize(img_gray, (w, h), interpolation=cv2.INTER_AREA), dtype=np.float32) / 255.0
    try:
        f = cv2.ximgproc.guidedFilter(g, d, max(4, w // 90), 1e-3)
        if np.isfinite(f).all():                 # filtro numericamente instável → mantém só a gaussiana
            d = f
    except Exception:
        pass
    d = cv2.GaussianBlur(d, (0, 0), w * 0.018)
    lo, hi = np.percentile(d, (2, 98))
    return np.nan_to_num(np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1), nan=0.5).astype(np.float32)


class Cam25:
    def __init__(self, img_hi_np, depth):
        import cv2
        self.img = np.ascontiguousarray(img_hi_np)
        h, w = self.img.shape[:2]
        gray = cv2.cvtColor(self.img, cv2.COLOR_RGB2GRAY)
        self.D = cv2.resize(preparar_profundidade(depth, gray), (w, h), interpolation=cv2.INTER_LINEAR)
        self.W, self.H = w, h

    def frame(self, preset, t01, size, foco=(0.5, 0.5)):
        import cv2
        ow, oh = size
        left, top, ww, wh, z = M.janela(preset, t01, self.W, self.H, foco, ow / oh)
        X, Y = np.meshgrid((np.arange(ow, dtype=np.float32) + .5) / ow * ww + left,
                           (np.arange(oh, dtype=np.float32) + .5) / oh * wh + top)
        D = cv2.remap(self.D, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) - 0.5      # + = perto
        # deslocamento lateral da câmera relativo ao centro do percurso → paralaxe proporcional
        p = M.PRESETS[preset]
        e = M.ease(t01)
        if p.get("kind") in ("pan", "free") and p["px"][0] != p["px"][1]:
            mid = 0.5 * (self.W - ww)
            tx = left - mid
        else:
            tx = 0.0
        cx, cy = left + ww / 2, top + wh / 2
        dx = np.clip(PARALAXE * D * tx, -MAX_PX * ww, MAX_PX * ww)
        k = DOLLY * D * (z - 1.0) / max(p["z"][1] - 1.0, 1e-6) if abs(p["z"][1] - p["z"][0]) > 1e-6 else 0.0
        k = np.clip(k, -0.02, 0.02) if not isinstance(k, float) else k
        Xs = X + dx
        Xs = cx + (Xs - cx) * (1 - k)
        Ys = cy + (Y - cy) * (1 - k)
        return cv2.remap(self.img, Xs, Ys, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
