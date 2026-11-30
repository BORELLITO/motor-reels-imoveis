---
name: motor-reels-imoveis
description: Gera Reels 9:16 de casa captada a partir de fotos numeradas (Victor Borelli, captador, LOG). Use quando o Victor mandar a pasta/fotos de uma casa e pedir o vídeo.
---
# Fluxo (gastar pouco token — NÃO reescrever código)
1. Clonar/abrir o repo `motor-reels-imoveis`; `pip install -r requirements.txt` se faltar.
2. Fotos → `fotos/<slug>/` com nomes `1.jpg, 2.jpg...` (ordem já editada pelo Victor).
   Preferir: `device_stage_files` (pasta do Drive sincronizada no PC) ou upload no chat.
   Evitar o conector Drive para baixar fotos (base64 gasta muito token).
3. Copiar `jobs/exemplo.json` → `jobs/<slug>.json`; preencher só: tipo, bairro, dados/rotulos se o Victor informou. Nunca inventar dados. Sem endereço.
4. `python run.py jobs/<slug>.json --dry` (compliance + plano) → `--previa` → enviar a prévia no chat (SendUserFile) → após aprovação, rodar o final.
5. Entregar o mp4 no chat + legenda curta. Rascunho ≠ aprovado ≠ publicado: nunca postar.
Vídeo sai MUDO (música o Victor põe no Instagram). Fotos de paisagem: sugerir `"enquadramento": "auto"`. Saem junto: `<slug>.mp4` e `<slug>_legenda.md`.
Regras: Victor é captador (não corretor); LOG só vende; sem IA generativa; sem dado pessoal; sem preço/promessa.
