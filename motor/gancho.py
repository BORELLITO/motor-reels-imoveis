"""Gancho padrão gerado SÓ com dados do job (tipo, cidade, bairro, área, preço). Sem adjetivo inventado, sem promessa, sem clichê.
Se o job já traz `gancho` (dict), nada muda; `"gancho": false` desliga. Variação de frase pelo slug (determinística)."""
import hashlib

MASC = {"sobrado", "apartamento", "terreno", "condomínio", "condominio", "galpão", "galpao", "sítio", "sitio", "flat", "loft", "prédio", "predio", "imóvel", "imovel", "barracão", "barracao"}
FEM = {"casa", "chácara", "chacara", "cobertura", "kitnet", "fazenda", "sala", "loja", "edícula", "edicula", "residência", "residencia"}

# (linhas, destaque, legenda) — {T}=TIPO, {C}=CIDADE; {UM}/{O}/{ESSE} só quando o gênero é conhecido
_G = [
    (["PROCURANDO {UM} {T}", "EM {C}?"], "VEM CONFERIR {ESSE} AQUI!", "Procurando {um} {t} em {c}? Vem conferir {esse} aqui! 🏡", True),
    (["CONHEÇA {O} {T}", "EM {C}"], "TOUR COMPLETO, CÔMODO POR CÔMODO", "Conheça {o} {t} em {c}: tour completo, cômodo por cômodo. 🏡", True),
    (["TOUR PELO {T}", "EM {C}"], "VEM VER POR DENTRO", "Tour pelo {t} em {c}. Vem ver por dentro! 🏡", False),
    (["{T} EM {C}"], "VEM CONHECER POR DENTRO", "{T0} em {c}. Vem conhecer por dentro! 🏡", False),
]


def _genero(tipo):
    t = tipo.strip().lower().split()[0] if tipo.strip() else ""
    return "m" if t in MASC else ("f" if t in FEM else None)


def completar(job):
    """Retorna cópia do job com gancho/legenda_gancho preenchidos quando ausentes (usa só campos informados)."""
    if job.get("gancho") is False:
        return job
    j = dict(job); g = dict(job.get("gancho") or {})
    tipo = (job.get("tipo") or "Casa").strip(); cidade = (job.get("cidade") or "Americana").strip()
    gen = _genero(tipo)
    if not g.get("linhas"):
        pool = [t for t in _G if gen or not t[3]]
        idx = int(hashlib.md5(str(job.get("slug", "")).encode()).hexdigest(), 16) % len(pool)
        linhas, destaque, leg, _ = pool[idx]
        sub = dict(UM="UM" if gen == "m" else "UMA", O="O" if gen == "m" else "A", ESSE="ESSE" if gen == "m" else "ESSA",
                   T=tipo.upper(), C=cidade.upper())
        g["linhas"] = [l.format(**sub) for l in linhas]
        g.setdefault("destaque", destaque.format(**sub))
        j.setdefault("legenda_gancho", leg.format(um="um" if gen == "m" else "uma", o="o" if gen == "m" else "a",
                                                 esse="esse" if gen == "m" else "essa", t=tipo.lower(), T0=tipo, c=cidade))
    if "detalhe" not in g:
        d = job.get("dados") or {}
        partes = ([f"{d['area_m2']} m²"] if d.get("area_m2") else []) + ([job["bairro"]] if job.get("bairro") else [])
        if partes:
            g["detalhe"] = " | ".join(partes)
    if "preco" not in g and job.get("preco"):
        g["preco"] = job["preco"]
    j["gancho"] = g
    return j
