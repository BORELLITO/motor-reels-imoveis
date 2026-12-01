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
    from motor import gancho, layouts
    g = gancho.completar({**base, "slug": "x1", "dados": {"area_m2": 180}, "preco": "R$ 500.000,00"})
    assert g["gancho"]["linhas"] and g["gancho"]["detalhe"].startswith("180 m²") and g["gancho"]["preco"] == "R$ 500.000,00", g["gancho"]
    assert compliance.checar(g)[0] != "BLOQUEADO", "gancho automático nunca pode violar o compliance"
    assert gancho.completar({**base, "gancho": False}).get("gancho") is False
    assert gancho.completar({**base, "tipo": "Casa", "slug": "q"})["gancho"]["linhas"], "gênero conhecido"
    assert "preco" not in gancho.completar({**base, "slug": "y"})["gancho"], "preço só se informado"
    assert layouts.escolher({"layout": "auto", "slug": "abc"})[0] == layouts.escolher({"layout": "auto", "slug": "abc"})[0]
    assert layouts.escolher({})[0] == "classico" and layouts.escolher({"layout": "xyz"})[0] == "classico"
    print("unitários OK")


from motor.gancho import completar as gancho_mod_completar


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
    assert bloq["status"] == "BLOQUEADO" and len(bloq["bloqueios"]) >= 2, bloq   # o endereço em `tipo` também contamina o gancho automático: bloqueado nos dois
    print("compliance OK:", bloq["bloqueios"])

    # job com recursos novos: 2.5D (heurística no CI), gancho, durações uniformes, transições cinema, dipblack, auditoria
    job2 = {**job, "slug": "novo", "camera": "2.5d", "transicoes": "cinematografico", "transicoes_fixas": {"2": ["dipblack", 0.9]},
            "duracoes": {str(i): 2.0 for i in range(1, 7)}, "foto_s": 2.0, "layout": "espelho", "preco": "R$ 400.000,00", "acabamento": "suave",
            "movimentos_auto": {"seed": 3, "fixos": {}, "laterais": {"3": "lr"}},
            "gancho": {"linhas": ["SOBRADO", "EM AMERICANA"], "destaque": "VEM CONFERIR!", "detalhe": "180 m²"}, "legenda_gancho": "Procurando sobrado em Americana?"}
    job3 = {k: v for k, v in job2.items() if k not in ("gancho", "legenda_gancho")}; job3.update(slug="auto1", layout="auto", foto_s="auto")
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
    dry3 = render.produzir(job3, tmp, out, C.ctx_previa(), dry=True)      # gancho automático + layout auto + duração auto
    assert dry3["status"].startswith("LIBERADO") and dry3["layout"] in __import__("motor.layouts", fromlist=["x"]).LAYOUTS, dry3
    from motor import ingest, capa as capa_mod
    fts, _ = ingest.listar(tmp)
    for nome in ("classico", "direita", "centro", "editorial", "espelho"):   # cada layout: cena de abertura + capa na zona segura (sem render de vídeo: rápido)
        jj = gancho_mod_completar({**job3, "layout": nome, "camera": "normal"})
        cs = render.montar_cenas(jj, fts[:3], C.ctx_previa(), [])
        assert cs[0].frame(3.7).size == (720, 1280) and cs[1].frame(1.5).size == (720, 1280)
        rc = capa_mod.gerar(cs[0], C.ctx_previa(), str(tmp / f"capa_{nome}.png"), jj)
        assert rc["ok"], (nome, rc)
    assert dry3.get("layout_custos") and set(dry3["layout_custos"]) == set(__import__("motor.layouts", fromlist=["x"]).ORDEM), dry3.get("layout_custos")   # análise da 1ª foto rodou
    print("layouts OK")

    # ---- trava do estilo "cinema" (câmera de cinema, legendas integradas, resumo, exclusão, acabamento) ----
    from motor import motion as MOT, grade as GR, compliance as CMP
    for nome in ("cine_lr", "cine_rl"):                         # varredura A→B: de uma borda da foto à outra, sem distorção (só recorte)
        a, b = MOT.janela(nome, 0.0, 1536, 2048), MOT.janela(nome, 1.0, 1536, 2048)
        assert min(a[0], b[0]) == 0 and max(a[0] + a[2], b[0] + b[2]) >= 1536 - 1e-6, (nome, a, b)
        assert abs((a[2] / a[3]) - 9 / 16) < 1e-6 and abs((b[2] / b[3]) - 9 / 16) < 1e-6   # proporção 9:16 preservada (zero esticada)
    xs = [MOT.ease_cine(i / 20) for i in range(21)]
    assert all(y >= x for x, y in zip(xs, xs[1:])) and xs[0] == 0 and abs(xs[-1] - 1) < 1e-9
    jc = {**job3, "slug": "cine1", "camera": "normal", "movimento_estilo": "cine", "legendas_integradas": True, "mostrar_rotulo": False,
          "descricoes": {"2": ["Título curto", "Detalhe curto."]}, "excluir": [3],
          "resumo": {"tag": "A CASA", "titulo": ["Tudo isso", "em 100 m²."], "itens": [["3", "quartos"]], "rodape": "Condomínio fechado"}}
    rj = render.produzir(jc, tmp, out, C.ctx_previa(), dry=True)
    assert rj["status"].startswith("LIBERADO") and rj["fotos"] == len(fts) - 1, rj                 # foto excluída fica fora
    cs = render.montar_cenas(gancho_mod_completar(jc), [f for f in fts if f[0] != 3], C.ctx_previa(), [])
    assert cs[0].preset.startswith("cine_lr") and cs[1].preset.startswith("cine_rl"), (cs[0].preset, cs[1].preset)   # alternância esq→dir / dir→esq
    c1 = cs[1]; assert c1.desc and c1.rotulo is None                                                 # legenda integrada, sem etiqueta
    assert np.abs(np.asarray(c1.frame(2.0), np.int16) - np.asarray(c1.base_frame(2.0), np.int16)).max() > 20   # o texto realmente aparece
    assert cs[-2].frame(3.0).size == (720, 1280)                                                        # cena de resumo renderiza
    assert not CMP.checar({**jc, "descricoes": {"2": ["Rua das Flores", "123"]}})[1] == []              # compliance cobre as legendas
    g = GR.Grade(C.ctx_previa(), grao=0.8, vinheta=0.15, contraste=0.05, bloom=0.16)
    img = np.full((1280, 720, 3), 120, np.uint8); img[100:300, 100:300] = 255
    o = g(img); assert o.shape == img.shape and o.dtype == np.uint8 and o[200, 200, 0] >= 250 and abs(int(o[900, 360, 0]) - 120) < 20
    print("cinema OK")

    # ---- travas do job (schema) + versão ----
    from motor import schema, __version__
    e, a = schema.validar({**jc, "acabamento": "cinma", "descricoess": {}, "descricoes": {"2": ["x" * 50, "ok"], "99": ["a", "b"]}}, [1, 2, 3])
    assert any("acabamento" in x for x in e) and any("descricoess" in x and "descricoes" in x for x in a) and any("99" in x for x in a) and any("longo" in x for x in a), (e, a)
    assert render.produzir({**jc, "acabamento": "cinma"}, tmp, out, C.ctx_previa(), dry=True)["status"] == "BLOQUEADO"      # typo em enum não vira vídeo errado
    assert not schema.validar(json.loads((ROOT / "jobs" / "modelo_premium.json").read_text()), [1])[0]
    assert f"Versão {__version__}" in (ROOT / "README.md").read_text(), "README com versão desatualizada"
    print("schema OK")
