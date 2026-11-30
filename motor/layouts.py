"""Layouts do vídeo: posição/alinhamento do gancho, da etiqueta de cômodo e da capa. TRAVADO dentro de cada vídeo
(mesmo ponto em todos os cômodos), mas variável entre vídeos. Tudo dentro da zona segura da grade 3:4 (y 240–1680)."""
import hashlib

LAYOUTS = {
    "classico":  dict(h="left",   hook="baixo", label="esq"),      # gancho embaixo à esquerda, etiqueta embaixo à esquerda
    "direita":   dict(h="right",  hook="baixo", label="dir"),      # tudo espelhado à direita
    "centro":    dict(h="center", hook="baixo", label="centro"),   # tudo centralizado
    "editorial": dict(h="left",   hook="topo",  label="dir"),      # gancho no alto à esquerda, etiqueta embaixo à direita
    "espelho":   dict(h="right",  hook="topo",  label="esq"),      # gancho no alto à direita, etiqueta embaixo à esquerda
}
ORDEM = ["classico", "direita", "centro", "editorial", "espelho"]


def escolher(job):
    """job['layout']: nome | 'auto' (determinístico pelo slug) | ausente = 'classico' (compatível com vídeos já aprovados)."""
    nome = job.get("layout_resolvido") or job.get("layout", "classico")
    if nome == "auto":                               # (sem análise de foto disponível: determinístico pelo slug)
        nome = ORDEM[int(hashlib.md5(str(job.get("slug", "")).encode()).hexdigest(), 16) % len(ORDEM)]
    if nome not in LAYOUTS:
        nome = "classico"
    return nome, LAYOUTS[nome]
