"""CAMADA 9 — Orquestração: job + fotos -> linha do tempo -> frames -> mp4 com áudio."""
import subprocess, tempfile, time
from dataclasses import replace
from pathlib import Path
import numpy as np
from . import config as C, ingest, depth as profundidade, motion as M, transitions as T, audio, compliance, scenes, layouts, gancho as gancho_mod
from .grade import Grade


def _layout_inteligente(job, foto0, ctx, dur_foto, foco, mov, cam, cam_pad):
    """Monta a abertura SEM textos (câmera real, no preset real), amostra quadros do trecho em que o gancho aparece e escolhe o layout."""
    from . import posicao
    num, path = foto0
    img = ingest.carregar(path, min(ctx.max_side, 1600))
    preset = M.escolher(0, *img.size, mov.get(str(num)))
    d = max(dur_foto, scenes.duracao_gancho_premium(job['gancho']) if job['gancho'].get('estilo') == 'premium' else C.ABERTURA_MIN_S)
    dep = None
    if cam.get(str(num), cam_pad) == "2.5d":
        dep, _ = profundidade.estimar(img, f"{path.name}{path.stat().st_size}{min(ctx.max_side, 1600)}")
    probe = scenes.FotoCena(ctx, img, preset, tuple(foco.get(str(num), (0.5, 0.5))), d, None, None, "cobrir", dep, gancho=dict(linhas=["x"]))
    frames = [probe.base_frame(t) for t in (0.8, 1.8, 2.8, 3.7)]
    return posicao.escolher_layout(ctx, frames, job["gancho"], job.get("slug", ""))


def montar_cenas(job, fotos, ctx, avisos_cam=None):
    avisos_cam = [] if avisos_cam is None else avisos_cam
    n = len(fotos)
    if str(job.get("foto_s")) == "auto":            # uniforme, mas ajustada ao nº de fotos p/ o vídeo ficar em ~85 s (máx. 5 s, mín. 3,5 s por cômodo)
        dur_foto = round(min(5.0, max(3.5, 79.0 / max(n, 1) + 0.9)), 2)
    elif job.get("foto_s"):                         # duração fixa por foto (vídeo de casa completa, mais lento)
        dur_foto = float(job["foto_s"])
    else:
        dur_foto = C.FOTO_S if n * C.FOTO_S <= C.TETO_FOTOS_S else max(C.FOTO_MIN_S, C.TETO_FOTOS_S / n)
    duracoes = {str(k): v for k, v in (job.get("duracoes") or {}).items()}
    rot = {str(k): v for k, v in (job.get("rotulos") or {}).items()}
    foco = {str(k): v for k, v in (job.get("foco") or {}).items()}
    mov = {str(k): v for k, v in (job.get("movimentos") or {}).items()}
    auto = job.get("movimentos_auto")                  # sorteio determinístico (seed) de câmera por foto; "fixos" = preset travado
    if auto:
        mov = {**M.sortear([n for n, _ in fotos], int(auto.get("seed", 1)), {str(k): v for k, v in (auto.get("fixos") or {}).items()},
                           {str(k): v for k, v in (auto.get("laterais") or {}).items()}), **mov}
    desc = {str(k): v for k, v in (job.get("descricoes") or {}).items()}      # legenda por ambiente: [título, detalhe]
    if job.get("movimento_estilo") == "cine":          # câmera de cinema automática: varredura A→B alternando esq→dir / dir→esq (fixos do job prevalecem)
        mov = {**{str(n): ("cine_lr" if k % 2 == 0 else "cine_rl") for k, (n, _) in enumerate(fotos)}, **{k: v for k, v in mov.items() if (job.get("movimentos") or {}).get(k)}}
    cam = {str(k): v for k, v in (job.get("cameras") or {}).items()}
    cam_pad = job.get("camera", "normal")
    enq = {str(k): v for k, v in (job.get("enquadramentos") or {}).items()}
    enq_pad = job.get("enquadramento", "cobrir")
    titulo = job.get("titulo")
    tipo = (job.get("tipo") or "Casa"); bairro = job.get("bairro") or ""; cidade = job.get("cidade") or "Americana"
    if job.get("layout") == "auto" and job.get("gancho") and fotos:        # posição estratégica: analisa a 1ª foto
        job["layout_resolvido"], job["layout_custos"] = _layout_inteligente(job, fotos[0], ctx, dur_foto, foco, mov, cam, cam_pad)
    lay_nome, lay = layouts.escolher(job)
    lista = []
    for i, (num, path) in enumerate(fotos):
        img = ingest.carregar(path, ctx.max_side)
        preset = M.escolher(i, *img.size, mov.get(str(num)))
        gancho = job.get("gancho") if i == 0 else None
        t = ((titulo or tipo), bairro and (f"em {bairro}" if not titulo else bairro), cidade) if (i == 0 and not gancho) else None
        d = float(duracoes.get(str(num), dur_foto))                       # duração por ambiente (job "duracoes")
        if i == 0:                                                         # abertura: tempo p/ ler o gancho com calma
            if gancho and gancho.get("estilo") == "premium":                # leitura calma: o gancho completo fica parado ~3 s
                d = max(d, scenes.duracao_gancho_premium(gancho))
            else:
                d = max(d, C.ABERTURA_MIN_S) if gancho else d + 0.6
        modo = enq.get(str(num), enq_pad)
        if modo == "auto":
            modo = "painel" if img.width / img.height >= 1.2 else "cobrir"
        dep = None
        if cam.get(str(num), cam_pad) == "2.5d":
            dep, origem = profundidade.estimar(img, f"{path.name}{path.stat().st_size}{ctx.max_side}")
            avisos_cam.append(origem)
        lista.append(scenes.FotoCena(ctx, img, preset, tuple(foco.get(str(num), (0.5, 0.5))), d, t, (None if (job.get("legendas_integradas") and not job.get("mostrar_rotulo", True)) else rot.get(str(num))), modo, dep,
                                    inverso=bool(i % 2), lateral=1.0 if (i // 2) % 2 == 0 else -1.0, gancho=gancho, layout=lay,
                                    descricao=(None if i == 0 else desc.get(str(num))), integrada=bool(job.get("legendas_integradas")), marca=job.get("marca")))
    if job.get("resumo") or ((job.get("dados") or job.get("diferenciais")) and job.get("card", True)):      # "card": false = só usa `dados` na capa/legenda, sem cena de card
        lista.append(scenes.CardCena(ctx, job.get("dados") or {}, job.get("diferenciais"), C.CARD_S + (1.6 if job.get("resumo") else 0.0), job.get("resumo")))
    lista.append(scenes.FechamentoCena(ctx, job.get("cta", "VENDER"), job.get("arroba", C.HANDLE), publico=job.get("publico", "comprador")))
    return lista


def plano_transicoes(job, n_cenas, ctx):
    """Retorna [(nome, duração_s)] para cada junção. 'editorial' = discreto e variado (corte, dissolução, direcional)."""
    nome = job.get("transicoes", "dinamico")
    if nome in ("editorial", "premium", "cinematografico"):
        ciclo = {"premium": C.TRANS_PREMIUM, "cinematografico": C.TRANS_CINEMA}.get(nome, C.TRANS_EDITORIAL)
        plano = [ciclo[k % len(ciclo)] for k in range(n_cenas - 1)]
        for k, v in (job.get("transicoes_fixas") or {}).items():          # junção APÓS a foto k (1-based)
            if 0 < int(k) <= len(plano):
                plano[int(k) - 1] = (v[0], float(v[1]))
        if plano:
            plano[-1] = ("fade", 0.9)            # entrada no fechamento: fade com justificativa narrativa
        return plano
    modo = C.TRANSICOES.get(nome, C.TRANSICOES["dinamico"])
    plano = [(modo[k % len(modo)], ctx.trans_s) for k in range(n_cenas - 1)]
    if plano:
        plano[-1] = ("fade" if nome == "cinema" else "wipe", ctx.trans_s)
    return plano


def linha_do_tempo(cenas, tss):
    starts, t = [], 0.0
    for k, c in enumerate(cenas):
        starts.append(t); t += c.dur - (tss[k] if k < len(tss) else 0.0)
    return starts, starts[-1] + cenas[-1].dur


def produzir(job, pasta_fotos, saida, ctx, musica=None, dry=False):
    ctx = replace(ctx, trans_s=float(job.get("transicao_s", C.TRANSICAO_S)))   # sem estado global
    job = gancho_mod.completar(job)              # gancho padrão com dados do job (se faltar); passa pelo compliance abaixo
    status, bloqueios, avisos = compliance.checar(job)
    fotos, av2 = ingest.listar(pasta_fotos)
    exc = {int(x) for x in (job.get("excluir") or [])}              # fotos que ficam de fora do vídeo (ex.: ângulo repetido do mesmo cômodo)
    if exc:
        fotos = [(n, p) for n, p in fotos if n not in exc]
        av2 = [a for a in av2 if not a.startswith("Faltam números")]
    avisos += av2 + [a for a in (ingest.aviso_resolucao(p) for _, p in fotos) if a]
    from . import schema
    e_sch, a_sch = schema.validar(job, [n for n, _ in fotos])
    bloqueios, avisos = list(bloqueios) + e_sch, avisos + a_sch
    if e_sch:
        status = "BLOQUEADO"
    if bloqueios:
        return dict(status=status, bloqueios=bloqueios, avisos=avisos)
    origens = []
    cenas = montar_cenas(job, fotos, ctx, origens)
    if "heuristica" in origens:
        avisos.append("Câmera 2.5D SEM modelo de profundidade (heurística, qualidade menor). Coloque models/depth_anything_v2_small.onnx para o modo real.")
    if "onnx" in origens:
        from . import depth
        if not depth.checksum_ok():
            avisos.append("models/depth_anything_v2_small.onnx tem checksum diferente do esperado: rode scripts/baixar_modelo.py.")
    plano = plano_transicoes(job, len(cenas), ctx)
    trans, tss = [p[0] for p in plano], [p[1] for p in plano]
    starts, total = linha_do_tempo(cenas, tss)
    if total > schema.MAX_S:
        avisos.append(f"Vídeo com {total:.0f}s: acima de {schema.MAX_S:.0f}s a retenção cai (alvo 95–100 s). Reduza duracoes ou o número de fotos.")
    info = dict(status=status, avisos=avisos, layout=layouts.escolher(job)[0], layout_custos=job.get("layout_custos"), fotos=len(fotos), cenas=len(cenas),
                duracao_s=round(total, 1), transicoes=trans)
    if dry:
        return info
    saida = Path(saida); saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    mudo, wav = tmp / "mudo.mp4", tmp / "audio.m4a"
    ac = job.get("acabamento", "fiel")           # fiel = pixels originais | suave = S-curve mínima, sem vinheta/grão | filme = look antigo
    grade = (lambda a: a) if ac == "fiel" else (Grade(ctx, grao=0.0, vinheta=0.0, contraste=0.03) if ac == "suave" else Grade(ctx, grao=0.8, vinheta=0.15, contraste=0.05, bloom=0.16) if ac == "cinema" else Grade(ctx))
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{ctx.W}x{ctx.H}", "-r", str(ctx.fps), "-i", "-", "-c:v", "libx264",
                            "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                            "-preset", ctx.preset, "-crf", str(ctx.crf), "-profile:v", "high", "-x264-params", "aq-mode=3:deblock=-1,-1",
                            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", str(mudo)],
                           stdin=subprocess.PIPE)
    t0 = time.time(); nf = int(round(total * ctx.fps))
    for f in range(nf):
        t = f / ctx.fps
        ativos = [i for i, c in enumerate(cenas) if starts[i] <= t < starts[i] + c.dur] or [len(cenas) - 1]
        a = np.asarray(cenas[ativos[0]].frame(t - starts[ativos[0]]))
        if len(ativos) > 1:
            j = ativos[1]
            b = np.asarray(cenas[j].frame(t - starts[j]))
            a = T.aplicar(trans[ativos[0]], a, b, (t - starts[j]) / max(tss[ativos[0]], 1e-3))
        enc.stdin.write(grade(a).tobytes())
    enc.stdin.close(); enc.wait()
    if musica:                                   # padrão: SEM música (Victor coloca no Instagram)
        audio.preparar(total, wav, musica)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(wav), "-map", "0:v",
                        "-map", "1:a", "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                        str(saida)], check=True)
    else:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-c", "copy", "-an",
                        "-movflags", "+faststart", str(saida)], check=True)
    from . import legenda
    saida.with_name(saida.stem + "_legenda.md").write_text(legenda.gerar(job), encoding="utf-8")
    from . import capa
    info["capa"] = capa.gerar(cenas[0], ctx, saida.with_name(saida.stem + "_capa.png"), job)
    if not info["capa"]["ok"]:
        avisos.append("Capa: texto fora da zona segura da grade 3:4 do perfil (ver info['capa']).")
    info.update(saida=str(saida), frames=nf, render_s=round(time.time() - t0))
    if ctx.W >= 1080:                            # render final: auditoria automática (prévia não precisa)
        from . import auditoria
        janelas = [(starts[i + 1], starts[i + 1] + tss[i]) for i, t in enumerate(trans) if t == "dipblack" and i + 1 < len(starts)]
        okk, rel = auditoria.auditar(saida, (ctx.W, ctx.H), ctx.fps, janelas, mudo=not musica)
        saida.with_name(saida.stem + "_auditoria.txt").write_text("\n".join(rel) + "\n", encoding="utf-8")
        info.update(auditoria="OK" if okk else "FALHA", auditoria_itens=rel)
    return info
