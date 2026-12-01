# Motor Reels Imóveis — instruções para agentes (Claude Code / outros)
Dono: Victor Borelli, captador da LOG (NÃO é corretor). Só roda; não reescreva código.
- Rodar: `python run.py jobs/<slug>.json --dry` → `--previa` → aprovação do Victor → render final.
- Compliance (motor/compliance.py) é portão: nunca contornar. Sem endereço, telefone, CPF, CRECI digitado ou promessa. Preço e metragem só se o Victor informar.
- Fotos ficam em fotos/ (ignorado pelo git por padrão; autorização das fotos confirmada pelo Victor). Só versionar foto se o Victor pedir explicitamente.
- Repo PÚBLICO por decisão do Victor (30/11/2026): jobs reais (bairro/preço informados por ele) podem ser versionados. Nunca endereço, telefone, CPF, token ou foto. Não tornar privado nem reescrever histórico sem ele pedir.
- Render final roda auditoria automática (`saida/<slug>_auditoria.txt`). Modelo de profundidade: só o Small (Apache-2.0), SHA-256 conferido.
- Sem IA generativa para "expandir" cômodos. Vídeo sai mudo.
- Rascunho ≠ aprovado ≠ publicado. Nada é postado sem aprovação explícita.
- Antes de alterar código: `python tests/smoke_test.py`. Mudanças mínimas, reversíveis.
Subagentes só se houver ganho real: ingest (checar fotos), revisão visual da prévia (contact sheet), legenda. O render é determinístico e não precisa de LLM.
- Estilo padrão (v0.12.0): `movimento_estilo: cine`, `acabamento: cinema`, `camera: normal` (NUNCA 2.5D por padrão: deforma móveis/portas), legendas integradas e centralizadas, 60 fps, ~95–100 s. Legendas (`descricoes`/`resumo`) só com fatos que o Victor confirmou; passam pelo compliance. Texto/legendas são escritos na entrevista (olhando as fotos) e aprovados antes do render.
- Economia de token (fluxo curto): 1) `python scripts/folha_contato.py fotos/<slug>` (1 imagem = todas as fotos: ordem, repetidas, rótulos); 2) entrevista curta (quartos/suítes/vagas, planejados, repetidas) e textos `descricoes`/`resumo` aprovados; 3) `--dry`; 4) `--previa`; 5) `python scripts/folha_contato.py saida/<slug>_previa.mp4` (1 imagem = vídeo inteiro: legendas, cortes, distorção) e enviar o mp4 no chat; 6) após aprovação, render final em background (nohup) e conferir `saida/<slug>_auditoria.txt`. Não gerar contact sheet na mão, não reler código, não rodar 2 renders ao mesmo tempo.
- Travas: `motor/schema.py` (enum inválido = BLOQUEADO; chave desconhecida/legenda longa/foto inexistente/2.5D = aviso), compliance, auditoria do render final, `tests/smoke_test.py` + CI. Jobs aprovados (ex.: `sobrado1_cheia.json`) NÃO mudam.
