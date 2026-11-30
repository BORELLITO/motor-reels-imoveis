"""CAMADA 2c — Câmera 2.5D: dolly-in + deriva lateral com paralaxe por profundidade (sem inventar pixels)."""
import numpy as np
from .motion import ease, lerp, janela_base

AMP_LATERAL = 0.013     # fração da largura da janela (limite seguro p/ não distorcer)
AMP_DOLLY = 0.028


def quadro25(img_np, depth, t01, size, foco=(0.5, 0.5), lateral=1.0, zoom=0.12, inverso=False):
    import cv2
    H, W = img_np.shape[:2]
    e = ease(t01)
    if inverso:
        e = 1 - e
    ww0, wh0 = janela_base(W, H, size[0] / size[1])
    z = 1 + zoom * e
    ww, wh = ww0 / z, wh0 / z
    left = min(max(foco[0] * W - ww / 2, 0), W - ww)
    top = min(max(foco[1] * H - wh / 2, 0), H - wh)
    ow, oh = size
    X, Y = np.meshgrid((np.arange(ow, dtype=np.float32) + .5) / ow * ww + left,
                       (np.arange(oh, dtype=np.float32) + .5) / oh * wh + top)
    D = cv2.remap(depth.astype(np.float32), X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    D = cv2.GaussianBlur(D, (0, 0), ow * 0.025)          # profundidade suave: sem rasgos/duplicação em vidro e espelho
    near = D - 0.45
    cx, cy = left + ww / 2, top + wh / 2
    Xs = X + lerp(-1, 1, e) * lateral * AMP_LATERAL * ww * near
    Xs = cx + (Xs - cx) * (1 - AMP_DOLLY * e * near)
    Ys = cy + (Y - cy) * (1 - AMP_DOLLY * e * near)
    return cv2.remap(img_np, Xs, Ys, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
