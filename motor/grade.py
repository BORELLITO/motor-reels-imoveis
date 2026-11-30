"""CAMADA 5 — Acabamento: curva de contraste leve, vinheta e grão de filme."""
import numpy as np


class Grade:
    def __init__(self, ctx, grao=1.4, vinheta=0.22, contraste=0.07, seed=7):
        W, H = ctx.W, ctx.H
        x = np.linspace(0, 255, 256, dtype=np.float32) / 255
        s = x + contraste * (x - 0.5) * (1 - np.abs(2 * x - 1)) * 2     # S-curve suave
        self.lut = (np.clip(s, 0, 1) * 255).astype(np.uint8)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        self.vig = (1 - vinheta * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
        rng = np.random.default_rng(seed)
        self.noise = [(rng.normal(0, grao, (H, W, 1))).astype(np.float32) for _ in range(4)]
        self.i = 0

    def __call__(self, arr):
        out = self.lut[arr].astype(np.float32) * self.vig + self.noise[self.i % 4]
        self.i += 1
        return np.clip(out, 0, 255).astype(np.uint8)
