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
