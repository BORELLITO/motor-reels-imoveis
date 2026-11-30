# Arquitetura (camada por camada)

| Camada | Arquivo | Responsabilidade |
|---|---|---|
| 0 | `motor/config.py` | Paleta aprovada (navy/âmbar/off-white), fontes Inter, ritmo, contexto full/prévia |
| 1 | `motor/ingest.py` | Lê fotos numeradas, avisa lacunas/baixa resolução, corrige EXIF |
| 2 | `motor/motion.py` | Ken Burns sub-pixel com easing: zoom_in/out, pan_lr/rl, tilt_up/down, foco |
| 2b/2c | `motor/depth.py`, `motor/parallax.py` | Profundidade (ONNX Depth Anything V2 Small ou heurística) + câmera 2.5D |
| 3 | `motor/transitions.py` | fade, wipe, push, slideup, zoomthru, iris, dipwhite (numpy, sem recompilar ffmpeg) |
| 4 | `motor/graphics.py` | Tipografia, camadas RGBA pré-renderizadas, scrims, tags, logo |
| 5 | `motor/grade.py` | Contraste suave, vinheta, grão de filme |
| 6 | `motor/audio.py` | Trilha bossa aprovada (`assets/trilha_bossa.m4a`) ou `--musica`, fade, loudnorm -14 LUFS |
| 7 | `motor/compliance.py` | Bloqueia sem autorização / com endereço, telefone, CPF; avisa sobre identificação LOG |
| 8 | `motor/scenes.py` | FotoCena (título/rótulo), CardCena (dados), FechamentoCena (CTA + assinatura + logo LOG) |
| 9 | `motor/render.py` | Linha do tempo, transições, pipe de frames → ffmpeg, mux de áudio |
| — | `run.py` | CLI (START) |

Fluxo: `job.json + fotos/<slug>/` → compliance → cenas → timeline → frames → mp4 (1 renderização).
Economia de token: o Claude só edita o `job.json` e roda `run.py`; não reescreve código.

Estrutura do vídeo: foto 1 com título (cidade · tipo · bairro) → fotos com transições (+ rótulos) → card de dados
(só se houver dados) → fechamento "Tem casa pra vender? Me manda VENDER" + Victor Borelli + LOG + @.
