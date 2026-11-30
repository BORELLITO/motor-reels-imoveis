"""CAMADA 10 — Legenda pronta (só dados do job; sem preço, sem endereço, sem promessa)."""


def gerar(job):
    tipo, bairro, cidade = job.get("tipo", "Casa"), job.get("bairro", ""), job.get("cidade", "Americana")
    d = job.get("dados") or {}
    partes = []
    for k, s, p in (("quartos", "quarto", "quartos"), ("suites", "suíte", "suítes"), ("vagas", "vaga", "vagas")):
        if d.get(k):
            partes.append(f"{d[k]} {s if int(d[k]) == 1 else p}")
    if d.get("area_m2"):
        partes.append(f"{d['area_m2']} m²")
    linha = " · ".join(partes)
    local = f"{tipo} em {bairro}, {cidade}" if bairro else f"{tipo} em {cidade}"
    tags = "#americanasp #santabarbaradoeste #novaodessa #imoveis #casaavenda"
    corpo = [f"{local} 🏡"] + ([linha] if linha else []) + [
        "", ("Tem casa pra vender? Me manda " + job.get("cta", "VENDER") + " no direct.") if job.get("publico") == "proprietario"
        else "Gostou da casa? Me chama no direct que eu te direciono para um consultor da LOG.",
        "", "Captação: Victor Borelli · LOG Consultoria Imobiliária",
        "", tags]
    return "\n".join(corpo)
