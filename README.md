# Motor Reels Imóveis

Versão 0.12.1. Pasta de **fotos numeradas** (1, 2, 3… na ordem da edição) → **Reels 9:16 1080×1920 a 60 fps** com movimento de câmera,
transições, card de dados e fechamento da marca (Victor Borelli, captador · LOG).
Tudo em Python + ffmpeg. **Custo: zero** (sem API paga, sem IA generativa — só as fotos reais).

## Botão START (3 comandos)
```bash
pip install -r requirements.txt     # 1x (ffmpeg precisa estar instalado)
cp jobs/modelo_premium.json jobs/minha-casa.json   # modelo no padrão do vídeo aprovado: edite tipo, bairro, rótulos, gancho
# coloque as fotos em fotos/minha-casa/  (1.jpg, 2.jpg, 3.jpg ...)
python run.py jobs/minha-casa.json --previa   # prévia rápida 720x1280
python run.py jobs/minha-casa.json            # final 1080x1920  -> saida/minha-casa.mp4
python run.py jobs/minha-casa.json --dry      # só plano + compliance (não renderiza)
```

## O que o job aceita (tudo opcional, exceto tipo/bairro/autorização)
`tipo`, `bairro`, `cidade`, `dados` (quartos, suites, banheiros, vagas, area_m2, terreno_m2), `diferenciais`, `rotulos` ({"3": "Sala"}),
`gancho` ({"estilo": "premium" (título grande, kicker, sombra suave, entrada lenta, ~3 s de leitura parada), "kicker", "linhas": [...], "destaque", "detalhe", "preco"}; se faltar, é gerado só com tipo/cidade/área/bairro/preco; `false` desliga), `preco` (só se informado), `legenda_gancho`, `publico`, `layout` ("auto" = o motor analisa a 1ª foto e põe o gancho na região MENOS importante da imagem (saliência + detalhe), com desempate por slug para variar; ou classico | direita | centro | editorial | espelho — vale para gancho, etiqueta de cômodo e capa; travado no vídeo),
`foto_s` (número ou "auto") + `duracoes` ({"3": 5.0} duração por cômodo; uniforme = mais profissional), `acabamento` ("fiel" | "suave" | "filme"),
`camera` ("2.5d") / `cameras` por foto, `movimentos` ({"2": "pan_lr_amplo"}), `movimentos_auto` ({"seed": 11, "fixos": {...}, "laterais": {"14": "lr"}} — sorteio reproduzível),
`transicoes` ("editorial" | "premium" | "cinematografico"), `transicao_s`, `transicoes_fixas` ({"12": ["dipblack", 0.9]}),
`foco`, `enquadramento(s)`, `cta`, `arroba`, `autorizacao_proprietario`, `identificacao_log_confirmada`.
**Só aparece no vídeo o que estiver no job** — nada é inventado. Exemplo real completo: `jobs/sobrado1_cheia.json`. `jobs/sobrado1.json` é uma versão antiga (modo painel), só histórico.

## Auditoria automática
O render **final** (1080×1920) roda sozinho `motor/auditoria.py` e grava `saida/<slug>_auditoria.txt`: resolução, 60 fps, h264/bt709, mudo,
quadros × tempo, bitrate, quadros pretos/congelados, saltos bruscos (transições dipblack isentas). Manual: `python scripts/auditar_video.py video.mp4`.

## Capa automática
Cada render gera `saida/<slug>_capa.png` (1080×1920, gancho completo) e `<slug>_capa_grade.png` (recorte 3:4 = como aparece na grade do perfil). O motor confere que todo texto fica na zona segura (y 240–1680) e avisa se não. Para usar: no Instagram, escolha a capa em "Editar capa" > enviar da galeria.

## Áudio
Padrão: **vídeo mudo** (a música entra no Instagram). `--musica arq.mp3` = trilha opcional própria.

## Enquadramento (9:16 sem inventar nada)
`"enquadramento"`: `cobrir` (padrão, corta e faz pan) | `painel` (foto INTEIRA sobre fundo desfocado dela mesma) | `auto` (paisagem→painel, retrato→cobrir). Por foto: `"enquadramentos": {"3": "painel"}`. Fotos HEIC (iPhone) aceitas.

## Estilo cinema (padrão recomendado desde v0.12.0)
`"movimento_estilo": "cine"` (câmera de cinema: varredura A→B em cada cômodo, alternando esquerda→direita e direita→esquerda, com push/pull suave e easing de gimbal; só recorte da foto real, zero distorção), `"acabamento": "cinema"` (bloom leve nas luzes, vinheta e grão sutis, cores fiéis), `"camera": "normal"`, `"legendas_integradas": true` + `"mostrar_rotulo": false` (legenda centralizada na própria cena, sem etiqueta), `"descricoes": {"2": ["Título curto", "Detalhe curto."]}` (só nos ambientes principais; texto de benefício escrito a partir da foto e dos dados que o Victor CONFIRMOU — nunca fato não confirmado), `"resumo": {"tag", "titulo", "itens": [["3","quartos"]], "rodape"}` (cena de dados antes do fechamento), `"excluir": [14]` (fotos repetidas). Saída sempre 1080x1920 @ 60 fps, mudo. Duração-alvo: ~95–100 s (≈5,4 s por cômodo; banheiros/cozinha/suíte um pouco mais). Modelo: `jobs/modelo_premium.json`; exemplo real: `jobs/ca0940.json`.

## Câmera 2.5D (paralaxe por profundidade) — NÃO usar por padrão
Móveis altos e quinas retas (armários, portas) deformam com a paralaxe (visto no CA0940). O estilo cinema usa `"camera": "normal"`.
`"camera": "2.5d"` (todas) ou `"cameras": {"2": "2.5d"}` (por foto). Dolly-in + deriva lateral leve; só move pixels da foto real.
Modelo real (Depth Anything V2 **Small**, Apache-2.0; os maiores são não-comerciais, não usar): `python scripts/baixar_modelo.py` (no seu PC, confere SHA-256) ou salve `depth_anything_v2_small.onnx` em `models/` (fora do Git).
Sem o modelo o motor usa uma heurística de baixa qualidade e AVISA. Não vale no modo `painel`. Fotos muito planas/fachadas podem distorcer: use `cameras` só nas boas.

## Regras fixas
- Só fotos reais, sem IA generativa; sem endereço, telefone, CPF ou dado pessoal (o portão bloqueia).
- Victor é **captador, não corretor**. LOG só vende (nunca "alugar").
- `fotos/` e `saida/` ficam fora do Git. **Repositório PÚBLICO por decisão explícita do Victor (30/11/2026)**: os jobs de imóveis reais (com bairro e preço informados por ele) são versionados. Nunca endereço, telefone, CPF, token ou foto no Git.
- Nada é publicado por este motor: rascunho ≠ aprovado ≠ publicado.

Arquitetura: `docs/ARQUITETURA.md` · Pesquisa GitHub: `docs/PESQUISA_GITHUB.md` · Compliance: `docs/COMPLIANCE.md` · Skill: `skills/motor-reels-imoveis/SKILL.md`
