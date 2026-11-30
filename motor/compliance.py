"""CAMADA 7 — Portão de compliance (regras do projeto: nada inventado, sem dado pessoal)."""
import re

PADROES_PROIBIDOS = [
    (r"\b(rua|av\.?|avenida|travessa|alameda|rodovia|estrada)\b", "endereço (rua/avenida)"),
    (r"\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}", "telefone"),
    (r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "CPF"),
    (r"\bcreci\s*[:\-]?\s*\d+", "CRECI digitado (Victor é captador: não exibir CRECI)"),
]


def _textos(job):
    for k in ("tipo", "bairro", "cidade", "titulo", "cta", "arroba"):
        if job.get(k):
            yield k, str(job[k])
    if job.get("legenda_gancho"):
        yield "legenda_gancho", str(job["legenda_gancho"])
    g = job.get("gancho") or {}
    for k in ("destaque", "detalhe", "preco"):
        if g.get(k):
            yield f"gancho.{k}", str(g[k])
    for i, v in enumerate(g.get("linhas") or []):
        yield f"gancho.linhas[{i}]", str(v)
    for k, v in (job.get("rotulos") or {}).items():
        yield f"rotulos[{k}]", str(v)
    for i, v in enumerate(job.get("diferenciais") or []):
        yield f"diferenciais[{i}]", str(v)
    for k, v in (job.get("descricoes") or {}).items():
        yield f"descricoes[{k}]", " ".join(map(str, v))
    rs = job.get("resumo") or {}
    for k in ("tag", "rodape"):
        if rs.get(k):
            yield f"resumo.{k}", str(rs[k])
    for i, v in enumerate(list(rs.get("titulo") or []) + [" ".join(map(str, it)) for it in rs.get("itens") or []]):
        yield f"resumo[{i}]", str(v)


def checar(job):
    """Retorna (status, bloqueios, avisos). status: LIBERADO | LIBERADO COM AVISOS | BLOQUEADO."""
    bloqueios, avisos = [], []
    if not job.get("autorizacao_proprietario"):
        bloqueios.append("autorizacao_proprietario != true (proprietário não autorizou/ não confirmado)")
    for campo, txt in _textos(job):
        for pad, nome in PADROES_PROIBIDOS:
            if re.search(pad, txt, re.I):
                bloqueios.append(f"{campo}: contém {nome}")
    # LOG já confirmou (30/11/2026): Victor é captador, não exibe CRECI; só encaminha ao corretor.
    if job.get("identificacao_log_confirmada") is False:
        avisos.append("Job marcou identificação da LOG como NÃO confirmada: alinhar com a LOG antes de postar.")
    for k in ("tipo", "bairro"):
        if not job.get(k):
            avisos.append(f"Campo '{k}' vazio: o título ficará genérico.")
    status = "BLOQUEADO" if bloqueios else ("LIBERADO COM AVISOS" if avisos else "LIBERADO")
    return status, bloqueios, avisos
