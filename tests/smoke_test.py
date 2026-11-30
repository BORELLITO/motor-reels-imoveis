"""Teste de fumaça: gera fotos sintéticas (sem dados reais), roda compliance + prévia."""
import json, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from motor import config as C, render

def foto(path, w, h, seed):
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, w)[None, :, None]; y = np.linspace(0, 1, h)[:, None, None]
    base = np.array([rng.integers(60, 200, 3)], np.float32)
    arr = (base * (0.5 + 0.5 * x) * (0.6 + 0.4 * y)).astype(np.uint8)
    im = Image.fromarray(np.broadcast_to(arr, (h, w, 3)).copy())
    d = ImageDraw.Draw(im)
    for k in range(6):
        cx, cy = rng.integers(0, w), rng.integers(0, h)
        d.ellipse((cx - w // 9, cy - w // 9, cx + w // 9, cy + w // 9), fill=tuple(int(v) for v in rng.integers(0, 255, 3)))
    im.save(path, quality=90)

def teste_unitarios():
    """Rápidos, sem vídeo: transições, sorteio determinístico, compliance, durações."""
    from motor import transitions as T, motion as M
    a = np.full((64, 36, 3), 200, np.uint8); b = np.full((64, 36, 3), 40, np.uint8)
    for n in ("dolly", "luz", "dipblack", "deslize", "fade", "wipe", "push", "whip", "slideup", "zoomthru", "iris", "dipwhite"):
        for p in (0.0, 0.5, 1.0):
            r = np.asarray(T.aplicar(n, a, b, p))
            assert r.shape == a.shape and r.dtype == np.uint8, (n, p, r.shape)
    s1 = M.sortear(list(range(1, 21)), 11, {"17": "pan_lr_amplo"}, {"14": "lr"})
    s2 = M.sortear(list(range(1, 21)), 11, {"17": "pan_lr_amplo"}, {"14": "lr"})
    assert s1 == s2, "sorteio precisa ser reproduzível (seed fixa)"
    from motor import compliance
    base = {"tipo": "Sobrado", "bairro": "Jardim X", "autorizacao_proprietario": True, "identificacao_log_confirmada": True}
    for extra in ({"legenda_gancho": "Ligue (19) 99999-8888"}, {"gancho": {"destaque": "Rua das Flores, 123"}},
                  {"gancho": {"linhas": ["CRECI 12345"]}}):
        st, bl, _ = compliance.checar({**base, **extra})
        assert st == "BLOQUEADO" and bl, (extra, st, bl)
    assert compliance.checar({**base, "gancho": {"linhas": ["SOBRADO EM AMERICANA"], "preco": "R$ 1.100.000,00"}})[0] == "LIBERADO"
    print("unitários OK")


if __name__ == "__main__":
    teste_unitarios()
    tmp = Path(tempfile.mkdtemp())
    tamanhos = [(4000, 3000), (3000, 4000), (4000, 3000), (4000, 3000), (3000, 4000), (4000, 3000)]
    for i, (w, h) in enumerate(tamanhos, 1):
        foto(tmp / f"{i}.jpg", w, h, i)
    job = json.loads((ROOT / "jobs" / "exemplo.json").read_text())
    out = sys.argv[1] if len(sys.argv) > 1 else str(tmp / "teste.mp4")
    r = render.produzir(job, tmp, out, C.ctx_previa())
    print(json.dumps(r, ensure_ascii=False, indent=1))
    bloq = render.produzir({**job, "autorizacao_proprietario": False, "tipo": "Casa na Rua Tal"}, tmp, out, C.ctx_previa(), dry=True)
    assert bloq["status"] == "BLOQUEADO" and len(bloq["bloqueios"]) == 2, bloq
    print("compliance OK:", bloq["bloqueios"])

    # job com recursos novos: 2.5D (heurística no CI), gancho, durações uniformes, transições cinema, dipblack, auditoria
    job2 = {**job, "slug": "novo", "camera": "2.5d", "transicoes": "cinematografico", "transicoes_fixas": {"2": ["dipblack", 0.9]},
            "duracoes": {str(i): 2.0 for i in range(1, 7)}, "foto_s": 2.0, "acabamento": "suave",
            "movimentos_auto": {"seed": 3, "fixos": {}, "laterais": {"3": "lr"}},
            "gancho": {"linhas": ["SOBRADO", "EM AMERICANA"], "destaque": "VEM CONFERIR!", "detalhe": "180 m²"}, "legenda_gancho": "Procurando sobrado em Americana?"}
    dry = render.produzir(job2, tmp, out, C.ctx_previa(), dry=True)
    assert dry["status"].startswith("LIBERADO") and dry["cenas"] >= 7, dry
    assert "dipblack" in dry["transicoes"], dry["transicoes"]
    r2 = render.produzir(job2, tmp, str(tmp / "novo.mp4"), C.ctx_previa())
    assert Path(r2["saida"]).stat().st_size > 10_000, r2
    assert r2["capa"]["ok"] and Path(r2["capa"]["capa"]).exists(), r2["capa"]
    from motor import auditoria
    okk, rel = auditoria.auditar(r2["saida"], (720, 1280), 60, mudo=True)
    falhas = [x for x in rel if x.startswith("FALHA") and "bitrate" not in x and "saltos" not in x and "regularidade" not in x]
    assert not falhas, falhas
    bloq2 = render.produzir({**job2, "gancho": {"linhas": ["Rua das Flores, 123"]}}, tmp, out, C.ctx_previa(), dry=True)
    print("job novo OK:", dry["duracao_s"], "s;", "gancho com endereço ->", bloq2["status"])
