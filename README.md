# Motor Reels Imóveis

Pasta de **fotos numeradas** (1, 2, 3… na ordem da edição) → **Reels 9:16 1080×1920** com movimento de câmera,
transições, card de dados e fechamento da marca (Victor Borelli, captador · LOG).
Tudo em Python + ffmpeg. **Custo: zero** (sem API paga, sem IA generativa — só as fotos reais).

## Botão START (3 comandos)
```bash
pip install -r requirements.txt     # 1x (ffmpeg precisa estar instalado)
cp jobs/exemplo.json jobs/minha-casa.json   # edite tipo, bairro, dados, rótulos
# coloque as fotos em fotos/minha-casa/  (1.jpg, 2.jpg, 3.jpg ...)
python run.py jobs/minha-casa.json --previa   # prévia rápida 540x960
python run.py jobs/minha-casa.json            # final 1080x1920  -> saida/minha-casa.mp4
python run.py jobs/minha-casa.json --dry      # só plano + compliance (não renderiza)
```

## O que o job aceita (tudo opcional, exceto tipo/bairro/autorização)
`tipo`, `bairro`, `cidade`, `dados` (quartos, suites, banheiros, vagas, area_m2, terreno_m2), `diferenciais` (lista),
`rotulos` ({"3": "Sala"}), `foco` ({"1": [0.5, 0.4]} ponto de interesse), `movimentos` ({"2": "pan_lr"}),
`transicoes` ("dinamico" | "suave"), `cta`, `arroba`, `autorizacao_proprietario`, `identificacao_log_confirmada`.
**Só aparece no vídeo o que estiver no job** — nada é inventado.

## Áudio
Padrão: **vídeo mudo** (a música entra no Instagram). `--musica` = trilha bossa opcional; `--musica arq.mp3` = outra.

## Enquadramento (9:16 sem inventar nada)
`"enquadramento"`: `cobrir` (padrão, corta e faz pan) | `painel` (foto INTEIRA sobre fundo desfocado dela mesma) | `auto` (paisagem→painel, retrato→cobrir). Por foto: `"enquadramentos": {"3": "painel"}`. Fotos HEIC (iPhone) aceitas.

## Câmera 2.5D (paralaxe por profundidade)
`"camera": "2.5d"` (todas) ou `"cameras": {"2": "2.5d"}` (por foto). Dolly-in + deriva lateral leve; só move pixels da foto real.
Modelo real: `python scripts/baixar_modelo.py` (no seu PC) ou salve `depth_anything_v2_small.onnx` em `models/` (fora do Git).
Sem o modelo o motor usa uma heurística de baixa qualidade e AVISA. Não vale no modo `painel`. Fotos muito planas/fachadas podem distorcer: use `cameras` só nas boas.

## Regras fixas
- Só fotos reais, sem IA generativa; sem endereço, telefone, CPF ou dado pessoal (o portão bloqueia).
- Victor é **captador, não corretor**. LOG só vende (nunca "alugar").
- `fotos/` e `saida/` ficam fora do Git (privacidade dos proprietários).
- Nada é publicado por este motor: rascunho ≠ aprovado ≠ publicado.

Arquitetura: `docs/ARQUITETURA.md` · Pesquisa GitHub: `docs/PESQUISA_GITHUB.md` · Compliance: `docs/COMPLIANCE.md` · Skill: `skills/motor-reels-imoveis/SKILL.md`
