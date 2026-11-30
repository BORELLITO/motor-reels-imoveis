# Pesquisa GitHub (30/11/2026) e decisões

| Projeto | Decisão | Motivo |
|---|---|---|
| FFmpeg xfade/zoompan + kburns (remko/kburns) | **Base conceitual** (implementado em numpy/PIL) | Ken Burns + transições sem custo |
| gl-transitions / ffmpeg-concat (~870–960★) | Adiar | Exige ffmpeg recompilado + OpenGL; ganho pequeno vs. nossas 7 transições |
| editly (mifi) | Adiar | headless-gl pesado no sandbox |
| Remotion + remotion-dev/skills (~54–64k★) | Opcional (v2) | Poderoso; licença a verificar (NOASSERTION); exige Node+Chrome |
| HyperFrames (heygen-com, gratuito/open source) | Opcional (v2) | HTML→MP4; não testado |
| OpenMontage (calesthio) | Não usar | Foco em IA generativa/narração; exagero para foto→reels |
| Pacotes pagos (Listing Video Studio, RE Walkthrough Pro/Higgsfield) | Não usar | Custo; IA que anima cômodos pode inventar características do imóvel |

Regra: só fotos reais (IA de vídeo pode inventar o que o imóvel não tem).

## Status de integração (honesto)
Nenhum projeto de terceiros está instalado/integrado no código. Foram usados só os conceitos (Ken Burns, xfade, gl-transitions) reimplementados em numpy/PIL. Candidato real de integração: Depth Anything V2 (parallax) — ver ROADMAP.
