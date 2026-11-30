# Motor Reels Imóveis — instruções para agentes (Claude Code / outros)
Dono: Victor Borelli, captador da LOG (NÃO é corretor). Só roda; não reescreva código.
- Rodar: `python run.py jobs/<slug>.json --dry` → `--previa` → aprovação do Victor → render final.
- Compliance (motor/compliance.py) é portão: nunca contornar. Sem endereço, telefone, CPF, CRECI digitado ou promessa. Preço e metragem só se o Victor informar.
- Fotos ficam em fotos/ (ignorado pelo git por padrão; autorização das fotos confirmada pelo Victor). Só versionar foto se o Victor pedir explicitamente.
- Sem IA generativa para "expandir" cômodos. Vídeo sai mudo.
- Rascunho ≠ aprovado ≠ publicado. Nada é postado sem aprovação explícita.
- Antes de alterar código: `python tests/smoke_test.py`. Mudanças mínimas, reversíveis.
Subagentes só se houver ganho real: ingest (checar fotos), revisão visual da prévia (contact sheet), legenda. O render é determinístico e não precisa de LLM.
