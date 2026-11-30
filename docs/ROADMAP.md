# Roadmap (v0.2 em 30/11/2026)
Feito: motor v0.1 + mudo por padrão, HEIC, enquadramento painel/auto. Testado: full-res 1080x1920 (13,9 s de vídeo em ~25 s) com fotos sintéticas.
NÃO testado: fotos reais; foco automático; textos sobre o modo painel em fotos claras.

## Upgrades planejados (ordem)
1. (CÓDIGO PRONTO v0.4, caminho ONNX NÃO testado por falta do modelo) **Câmera 2.5D (parallax por mapa de profundidade)**: Depth Anything V2 Small (ONNX, CPU) -> dolly-in/orbit leve (±3-6°) com preenchimento clássico (OpenCV, não generativo). BLOQUEIO: sandbox não acessa huggingface.co; liberar o domínio em Settings > Capabilities OU enviar o arquivo .onnx.
2. Foco automático por saliência (FFT spectral residual) com revisão do Victor.
3. Acabamento cine: motion blur direcional nas transições, camera shake sutil, light leak opcional, LUT.
4. Legenda pronta gerada junto (legenda.md).
5. Opcional: HyperFrames/Remotion só se houver ganho que o motor atual não cubra.

## Política de "recriar/expandir ambiente" (decisão do Victor/LOG)
Expandir cômodo com IA generativa cria área que não existe -> risco de publicidade enganosa. Permitido no motor: fundo desfocado/estendido da própria foto. Proibido: gerar móveis, paredes, vistas, cômodos.


## Status 2.5D (30/11/2026)
- Depth Anything V2 Small (ONNX fp16) validado: carrega, gera profundidade coerente (~2 s/foto em CPU) e a prévia 2.5D renderizou 13,9 s sem aviso de modelo ausente.
- Ainda NÃO testado com fotos reais de imóvel (só sintéticas). Aprovação estética pendente do Victor.


## Status v0.8.0 (30/11/2026) — Lote 1 concluído
Feito: 60 fps, câmera 2.5D integrada, 5 s uniformes por cômodo, transições cinema, auditoria automática no render final, SHA-256 do modelo, testes ampliados (transições, sorteio reproduzível, compliance de gancho, job 2.5D completo), repo público documentado.
Aprovado pelo Victor: vídeo do sobrado (`jobs/sobrado1_cheia.json`). Publicação: só com aprovação dele.

## Status v0.12.0 (30/11/2026) — estilo cinema (autorizado pelo Victor: "virar realmente um motor")
Câmera de cinema A→B alternada com easing de gimbal (`cine_lr`/`cine_rl`, `movimento_estilo: cine`), acabamento `cinema`, legendas integradas por cômodo (`descricoes`), cena `resumo`, `excluir`, `mostrar_rotulo`. 2.5D desligado por padrão (deformava o armário no CA0940). Travas no `tests/smoke_test.py` ("cinema OK") e no CI. Pendente só o render final do CA0940 após aprovação do Victor.

## Backlog (NÃO autorizado — só quando o Victor mandar "faz")
**Lote 2** (capa FEITA em v0.9.0: `motor/capa.py` gera `<slug>_capa.png` + `_capa_grade.png` e confere a zona segura y 240–1680): pré-checagem de fotos (OCR de números/placas/documentos, desfoque, resolução, duplicadas, contact sheet); medir velocidade do render antes de otimizar.
**Lote 3**: teste opcional de upscaler (laboratório, sem alterar o vídeo aprovado); sugestão de nome de cômodo por CLIP (apenas sugestão).
Limite de qualidade atual: fotos de origem ~1086 px de largura; originais maiores melhorariam o resultado.

## Medição de velocidade do render (30/11/2026, máquina de 2 núcleos; `scripts/medir_render.py`)
Sobrado (21 cenas, 88,5 s, 5310 quadros, 1080×1920): ~9,6 min reais. Por quadro: cena 2.5D ~42 ms (2 `cv2.remap` = ~20 ms + resto da paralaxe ~10 ms) · grade suave 15 ms · encode x264 medium crf 15 22 ms · transições 28–38 ms (fade/deslize/dipblack) e 81–90 ms (dolly/luz, que são ~20% dos quadros).
Conclusão: o gargalo é a câmera 2.5D (~50% do tempo), não o encode. Ganho possível sem mudar o visual: dividir o vídeo em trechos e renderizar em paralelo (só ajuda em PC com mais núcleos). Trocar interpolação/resolução do remap muda a imagem aprovada → NÃO fazer sem aprovação do Victor. Recomendação: não otimizar agora; 10 min em segundo plano é aceitável.
