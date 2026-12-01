# Arquitetura (camada por camada)

| Camada | Arquivo | Responsabilidade |
|---|---|---|
| 0 | `motor/config.py` | Paleta aprovada (navy/âmbar/off-white), fontes Inter, ritmo, contexto full/prévia |
| 1 | `motor/ingest.py` | Lê fotos numeradas, avisa lacunas/baixa resolução, corrige EXIF |
| 2 | `motor/motion.py` | Câmera por recorte sub-pixel (LANCZOS em 2x), easing 30% smootherstep + 70% linear; presets pan_*_amplo/push, push_in, pull_out, diagonais, revela, tilt; `sortear` (seed fixa) e `normalizar` (velocidade aparente uniforme) |
| 2b/2c | `motor/depth.py`, `motor/parallax.py` | Profundidade (ONNX Depth Anything V2 Small ou heurística) + câmera 2.5D |
| 3 | `motor/transitions.py` | fade, wipe, push, slideup, zoomthru, iris, dipwhite + cinema: dolly, luz, dipblack, deslize (numpy/OpenCV, sem recompilar ffmpeg) |
| 4 | `motor/graphics.py` | Tipografia, camadas RGBA pré-renderizadas, scrims, tags, logo |
| 5 | `motor/grade.py` | Contraste suave, vinheta, grão de filme |
| 6 | `motor/audio.py` | Trilha bossa aprovada (`assets/trilha_bossa.m4a`) ou `--musica`, fade, loudnorm -14 LUFS |
| 7 | `motor/compliance.py` | Bloqueia sem autorização / com endereço, telefone, CPF; avisa sobre identificação LOG |
| 8 | `motor/scenes.py` | FotoCena (título/rótulo), CardCena (dados), FechamentoCena (CTA + assinatura + logo LOG) |
| 9 | `motor/render.py` | Linha do tempo, transições, pipe de frames → ffmpeg, mux de áudio |
| 8b | `motor/layouts.py`, `motor/posicao.py`, `motor/gancho.py`, `motor/capa.py` | 5 layouts (gancho/etiqueta/capa em posições diferentes, travados por vídeo); `posicao.py` escolhe o layout analisando a 1ª foto (resíduo espectral + bordas + peso do centro) — só decide posição, não altera a foto, gancho automático só com dados do job, capa 1080×1920 na zona segura 3:4 |
| 10 | `motor/auditoria.py` | Auditoria pós-render do final (formato, fps, cor, mudo, sincronia, pretos/congelados/saltos) → `_auditoria.txt` |
| — | `run.py` | CLI (START) |

Padrão atual: 1080×1920 a 60 fps, cada cômodo 5 s, câmera 2.5D integrada (paralaxe mínima), modo cobrir (tela cheia), etiqueta de cômodo e marca d'água a 65%.

Fluxo: `job.json + fotos/<slug>/` → compliance → cenas → timeline → frames → mp4 (1 renderização).
Economia de token: o Claude só edita o `job.json` e roda `run.py`; não reescreve código.

Estrutura do vídeo: foto 1 com título (cidade · tipo · bairro) → fotos com transições (+ rótulos) → card de dados
(só se houver dados) → fechamento "Tem casa pra vender? Me manda VENDER" + Victor Borelli + LOG + @.

## v0.12.0 — camadas novas
- `motor/schema.py` (camada 0): valida o job antes de tudo (enums = BLOQUEIO; chaves desconhecidas, legendas longas, fotos inexistentes, 2.5D, duração > 105 s = aviso).
- `motion.py`: presets `cine_lr`/`cine_rl` (varredura A→B com push/pull) + `ease_cine` (gimbal); `movimento_estilo: cine` alterna os sentidos automaticamente.
- `grade.py`: `acabamento: cinema` (bloom, vinheta, grão sutis). `scenes.py`: legendas integradas (`descricoes`) e `CardCena(resumo)`.
- `scripts/folha_contato.py`: folha de contato de fotos/vídeo (revisão em 1 imagem).
