"""CAMADA 0 — Trava do job: erro de digitação não pode virar vídeo errado em silêncio.
Valores inválidos (enum) BLOQUEIAM; chaves desconhecidas e legendas longas viram AVISO."""
import difflib

CHAVES = {"slug", "tipo", "titulo", "bairro", "cidade", "condominio", "dados", "diferenciais", "rotulos", "publico", "acabamento", "camera",
          "cameras", "enquadramento", "enquadramentos", "foto_s", "duracoes", "foco", "transicoes", "transicao_s", "transicoes_fixas",
          "movimentos", "movimentos_auto", "movimento_estilo", "layout", "layout_resolvido", "layout_custos", "gancho", "legenda_gancho",
          "preco", "cta", "arroba", "card", "descricoes", "legendas_integradas", "mostrar_rotulo", "resumo", "excluir",
          "marca", "autorizacao_proprietario", "identificacao_log_confirmada"}
ENUMS = {"acabamento": {"fiel", "suave", "filme", "cinema"}, "camera": {"normal", "2.5d"}, "enquadramento": {"cobrir", "painel", "auto"},
         "transicoes": {"dinamico", "suave", "cinema", "editorial", "premium", "cinematografico"}, "publico": {"comprador", "proprietario"},
         "movimento_estilo": {"cine"}, "marca": {"padrao", "espacado"}, "layout": {"auto", "classico", "direita", "centro", "editorial", "espelho"}}
MAX_TITULO, MAX_DETALHE, MAX_S = 40, 60, 105.0


def validar(job, nums_fotos, total_s=None):
    """Retorna (erros, avisos). `nums_fotos` = números das fotos que entram no vídeo."""
    erros, avisos = [], []
    for k in job:
        if k not in CHAVES and not k.startswith("_"):
            sug = difflib.get_close_matches(k, CHAVES, 1, 0.7)
            avisos.append(f"chave desconhecida no job: '{k}'" + (f" (quis dizer '{sug[0]}'?)" if sug else "") + " — será IGNORADA")
    for k, ok in ENUMS.items():
        if k in job and job[k] not in ok:
            erros.append(f"{k}: valor inválido {job[k]!r} (aceitos: {', '.join(sorted(ok))})")
    nums = {str(n) for n in nums_fotos}
    for k in ("descricoes", "rotulos", "duracoes", "cameras", "movimentos", "enquadramentos", "foco"):
        for n in (job.get(k) or {}):
            if str(n) not in nums and str(n) not in {str(x) for x in job.get("excluir") or []}:
                avisos.append(f"{k}: foto {n} não existe na pasta")
    for n, v in (job.get("descricoes") or {}).items():
        if not isinstance(v, (list, tuple)) or not 1 <= len(v) <= 2 or not all(isinstance(s, str) for s in v):
            erros.append(f"descricoes[{n}]: use [título, detalhe]")
            continue
        if len(v[0]) > MAX_TITULO or (len(v) > 1 and len(v[1]) > MAX_DETALHE):
            avisos.append(f"descricoes[{n}]: texto longo (título ≤{MAX_TITULO}, detalhe ≤{MAX_DETALHE}) — encurte p/ dar tempo de ler")
    if job.get("camera") == "2.5d" or "2.5d" in (job.get("cameras") or {}).values():
        avisos.append("camera 2.5d deforma móveis/portas (visto no CA0940): use só se pedido e confira quadro a quadro")
    if total_s and total_s > MAX_S:
        avisos.append(f"vídeo com {total_s:.0f}s (alvo 95–100 s; acima de {MAX_S:.0f} s a retenção cai)")
    return erros, avisos
