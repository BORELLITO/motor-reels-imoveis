"""CAMADA 2 — Movimento de câmera (Ken Burns) sobre foto estática, sub-pixel e com easing."""
import math

PRESETS = {
    # z0,z1 = zoom; px = posição da janela no espaço livre (0..1) para pans
    "zoom_in":  dict(z=(1.00, 1.20), kind="zoom"),
    "zoom_out": dict(z=(1.20, 1.00), kind="zoom"),
    "zoom_leve": dict(z=(1.00, 1.07), kind="zoom"),
    "painel_in":  dict(z=(1.00, 1.04), kind="zoom"),
    "painel_out": dict(z=(1.04, 1.00), kind="zoom"),
    "pan_lr":   dict(z=(1.10, 1.10), kind="pan", px=(0.10, 0.90)),
    "pan_rl":   dict(z=(1.10, 1.10), kind="pan", px=(0.90, 0.10)),
    "pan_lr_amplo": dict(z=(1.00, 1.00), kind="pan", px=(0.15, 0.85)),
    # ---- câmera de cinema (apenas recorte com sub-pixel: zero distorção, zero pixel inventado) ----
    "pan_rl_amplo": dict(z=(1.00, 1.00), kind="free", px=(0.85, 0.15), py=(0.5, 0.5)),
    "pan_lr_push":  dict(z=(1.00, 1.05), kind="free", px=(0.15, 0.85), py=(0.5, 0.5)),     # travelling + aproximação
    "pan_rl_push":  dict(z=(1.00, 1.05), kind="free", px=(0.85, 0.15), py=(0.5, 0.5)),
    "varre_lr":     dict(z=(1.00, 1.00), kind="free", px=(0.0, 1.0), py=(0.5, 0.5)),       # varredura A→B: da borda esquerda à direita (mostra a foto inteira)
    "varre_rl":     dict(z=(1.00, 1.00), kind="free", px=(1.0, 0.0), py=(0.5, 0.5)),
    # ---- varredura de cinema: A→B com push/pull de câmera e easing longo (arranque e parada suaves, como gimbal) ----
    "cine_lr":      dict(z=(1.00, 1.07), kind="free", px=(0.0, 1.0), py=(0.5, 0.5), ease="cine"),
    "cine_rl":      dict(z=(1.07, 1.00), kind="free", px=(1.0, 0.0), py=(0.5, 0.5), ease="cine"),
    "push_in":      dict(z=(1.00, 1.07), kind="free", px=(0.35, 0.65), py=(0.5, 0.5)),     # avanço pelo ambiente
    "pull_out":     dict(z=(1.07, 1.00), kind="free", px=(0.65, 0.35), py=(0.5, 0.5)),
    "diag_dir_esq": dict(z=(1.08, 1.08), kind="free", px=(0.85, 0.15), py=(0.1, 0.6)),    # canto sup. direito → esquerdo, descendo
    "diag_esq_dir": dict(z=(1.08, 1.08), kind="free", px=(0.15, 0.85), py=(0.1, 0.6)),
    "revela_baixo": dict(z=(1.10, 1.10), kind="free", px=(0.5, 0.5), py=(0.15, 0.85)),     # tilt: do teto ao piso
    "revela_cima":  dict(z=(1.10, 1.10), kind="free", px=(0.5, 0.5), py=(0.85, 0.15)),
    "tilt_up":  dict(z=(1.10, 1.10), kind="tilt", py=(0.85, 0.15)),
    "tilt_down": dict(z=(1.10, 1.10), kind="tilt", py=(0.15, 0.85)),
}


def ease(t):
    t = min(1.0, max(0.0, t))
    suave = t * t * t * (t * (6 * t - 15) + 10)    # smootherstep: sem arranque seco nem parada brusca
    return 0.30 * suave + 0.70 * t                   # mistura com linear: fluido, sem efeito 'robótico'


def ease_cine(t):
    """Easing de gimbal: parte e chega devagar, velocidade máxima no meio (quase smootherstep puro, 10% linear p/ não 'parar')."""
    t = min(1.0, max(0.0, t))
    return 0.9 * (t * t * t * (t * (6 * t - 15) + 10)) + 0.1 * t


def lerp(a, b, t):
    return a + (b - a) * t


def janela_base(W, H, aspect=9 / 16):
    """Maior janela com a proporção `aspect` dentro da foto."""
    if W / H >= aspect:
        return H * aspect, H
    return W, W / aspect


def escolher(i, W, H, forcado=None):
    if forcado in PRESETS:
        return forcado
    if W / H >= 9 / 16 * 1.6:      # bem paisagem: pan mostra mais da cena
        return ["pan_lr", "zoom_in", "pan_rl", "zoom_out"][i % 4]
    return ["zoom_in", "tilt_up", "zoom_out", "tilt_down"][i % 4]


def janela(preset, t01, W, H, foco=(0.5, 0.5), aspect=9 / 16):
    """Janela de câmera (left, top, ww, wh) do preset no instante t01, em coordenadas da foto."""
    p = PRESETS[preset]
    e = ease_cine(t01) if p.get("ease") == "cine" else ease(t01)
    ww0, wh0 = janela_base(W, H, aspect)
    z = lerp(p["z"][0], p["z"][1], e)
    ww, wh = ww0 / z, wh0 / z
    cx, cy = foco[0] * W, foco[1] * H
    left = cx - ww / 2
    top = cy - wh / 2
    if p["kind"] == "pan":
        left = lerp(p["px"][0], p["px"][1], e) * (W - ww)
    elif p["kind"] == "free":
        left = lerp(p["px"][0], p["px"][1], e) * (W - ww) if p["px"][0] != p["px"][1] else cx - ww / 2
        top = lerp(p["py"][0], p["py"][1], e) * (H - wh) if p["py"][0] != p["py"][1] else cy - wh / 2
    elif p["kind"] == "tilt":
        top = lerp(p["py"][0], p["py"][1], e) * (H - wh)
    left = min(max(left, 0), W - ww)
    top = min(max(top, 0), H - wh)
    return left, top, ww, wh, z


def quadro(img, preset, t01, size, foco=(0.5, 0.5), aspect=9 / 16):
    """Recorta (com caixa fracionária) a janela animada e redimensiona para `size`."""
    from PIL import Image
    W, H = img.size
    left, top, ww, wh, _ = janela(preset, t01, W, H, foco, aspect)
    return img.resize(size, Image.LANCZOS, box=(left, top, left + ww, top + wh))


_POOL = ["pan_lr_amplo", "pan_rl_amplo", "pan_lr_push", "pan_rl_push", "diag_dir_esq", "diag_esq_dir",
         "push_in", "pull_out", "pan_lr_amplo", "pan_rl_amplo"]
_DIR = {"cine_lr": 1, "cine_rl": -1, "varre_lr": 1, "varre_rl": -1, "pan_lr_amplo": 1, "pan_lr_push": 1, "diag_esq_dir": 1, "pan_rl_amplo": -1, "pan_rl_push": -1, "diag_dir_esq": -1}


def sortear(nums, seed, fixos=None, laterais=None):
    """Sorteia (seed fixa → resultado reproduzível) o movimento de cada foto, lento e variado:
    nunca repete o mesmo preset em seguida, nunca >2 panorâmicas seguidas na mesma direção.
    `fixos`: foto→preset travado; `laterais`: foto→'lr'|'rl' (força varredura horizontal naquele sentido)."""
    import random
    rnd = random.Random(seed); fixos = fixos or {}; laterais = laterais or {}
    out, ult, dirs = {}, None, []
    for n in nums:
        k = str(n)
        if k in fixos:
            out[k] = fixos[k]
        elif k in laterais:
            out[k] = "pan_lr_amplo" if laterais[k] == "lr" else "pan_rl_amplo"
        else:
            cand = [p for p in _POOL if p != ult and not (len(dirs) >= 2 and dirs[-1] == dirs[-2] == _DIR.get(p, 0) != 0)]
            out[k] = rnd.choice(cand)
        ult = out[k]; dirs.append(_DIR.get(ult, 0))
    return out


def velocidade(preset, W, H, foco, aspect, out_w, dur):
    """Velocidade aparente média (px de saída por segundo) de 5 pontos da imagem entre t=0 e t=1."""
    l0, t0, w0, h0, _ = janela(preset, 0.0, W, H, foco, aspect)
    l1, t1, w1, h1, _ = janela(preset, 1.0, W, H, foco, aspect)
    k0, k1 = out_w / w0, out_w / w1
    pts = [(l0, t0), (l0 + w0, t0), (l0, t0 + h0), (l0 + w0, t0 + h0), (l0 + w0 / 2, t0 + h0 / 2)]
    d = [np_hypot((x - l0) * k0 - (x - l1) * k1, (y - t0) * k0 - (y - t1) * k1) for x, y in pts]
    return sum(d) / len(d) / dur


def np_hypot(a, b):
    return math.hypot(a, b)


def normalizar(preset, W, H, foco, aspect, out_w, dur, alvo=52.0, kmin=0.55, kmax=1.6):
    """Cria uma variante do preset com amplitude escalada para que TODAS as cenas tenham a mesma velocidade aparente
    (fluidez uniforme). Retorna o nome do preset registrado."""
    v = velocidade(preset, W, H, foco, aspect, out_w, dur)
    k = min(max(alvo / max(v, 1e-6), kmin), kmax)
    p = PRESETS[preset]
    q = dict(p)
    q["z"] = tuple(1.0 + min((z - 1.0) * k, 0.16) for z in p["z"])
    for c in ("px", "py"):
        if c in p:
            q[c] = tuple(min(max(0.5 + (x - 0.5) * k, 0.0), 1.0) for x in p[c])
    nome = f"{preset}@{k:.2f}"
    PRESETS[nome] = q
    return nome
