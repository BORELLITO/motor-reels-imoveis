---
name: motor-reels-imoveis
description: Gera Reels 9:16 de casa captada a partir de fotos numeradas (Victor Borelli, captador, LOG). Use quando o Victor mandar a pasta/fotos de uma casa e pedir o vídeo.
---
# Fluxo (gastar pouco token — NÃO reescrever código)
1. Clonar/abrir o repo `motor-reels-imoveis`; `pip install -r requirements.txt` se faltar.
2. (opcional, barato) `python scripts/folha_contato.py fotos/<slug>` = 1 imagem com todas as fotos numeradas. Fotos → `fotos/<slug>/` com nomes `1.jpg, 2.jpg...` (ordem já editada pelo Victor).
   Preferir: `device_stage_files` (pasta do Drive sincronizada no PC) ou upload no chat.
   Evitar o conector Drive para baixar fotos (base64 gasta muito token).
3. Copiar `jobs/modelo_premium.json` → `jobs/<slug>.json`; preencher só: tipo, bairro, dados/rotulos se o Victor informou. Nunca inventar dados. Sem endereço.
3b. Entrevista curta ANTES do render: quantos quartos/suítes/vagas, o que é planejado, qual banheiro é de qual quarto, fotos repetidas (`excluir`). Olhar cada foto e escrever `descricoes` só dos ambientes principais (título curto + detalhe, tom de conversa em 2ª pessoa, sem clichê, sem fato não confirmado) e o `resumo`; mostrar os textos ao Victor e só então renderizar. Estilo padrão: `movimento_estilo: cine`, `acabamento: cinema`, `camera: normal`, ~95–100 s, 60 fps.
4. `python run.py jobs/<slug>.json --dry` (compliance + plano) → `--previa` → enviar a prévia no chat (SendUserFile) → após aprovação, rodar o final.
5. O render final audita sozinho (`saida/<slug>_auditoria.txt`): conferir OK antes de entregar. Revisar a prévia com `python scripts/folha_contato.py saida/<slug>_previa.mp4` (1 imagem). Renders longos (~15 min no final): rodar em background (nohup) e consultar.
6. Entregar o mp4 no chat + legenda curta. Rascunho ≠ aprovado ≠ publicado: nunca postar.
Vídeo sai MUDO (música o Victor põe no Instagram). Fotos de paisagem: sugerir `"enquadramento": "auto"`. Saem junto: `<slug>.mp4` e `<slug>_legenda.md`.
Regras: Victor é captador (não corretor); LOG só vende; sem IA generativa; sem dado pessoal; sem preço/promessa.
Job completo de referência: `jobs/sobrado1_cheia.json` (2.5D, 5 s por cômodo, `transicoes: cinematografico`, `movimentos_auto`). Repo público por decisão do Victor; nunca versionar foto/endereço/telefone/CPF. Só o modelo Small de profundidade.

## Perguntas padrão ao Victor (1 rodada, só o que faltar)
1. Tipo (casa, sobrado, apto…) e bairro. Cidade (padrão Americana).
2. Nome de cada cômodo por número de foto (ex.: 3 = Sala). Foto sem nome = sem etiqueta.
3. Metragem e preço: SOMENTE se ele quiser mostrar (sem isso o gancho sai sem esses itens).
4. Gancho: se não vier, o motor gera um (`motor/gancho.py`, só com dados do job); posso propor 2 frases e ele escolhe.
5. Layout: `auto` (analisa a 1ª foto e escolhe a posição estratégica do gancho; info.layout_custos mostra os custos) ou escolher: classico, direita, centro, editorial, espelho. Dentro do vídeo é TRAVADO.
6. Público do CTA: comprador (padrão) ou proprietario.
Autorização do proprietário (`autorizacao_proprietario: true`) é o portão: sem ela o motor bloqueia. O modelo nasce com `false`.
Duração: `foto_s: "auto"` ajusta ao nº de fotos (máx. 5 s, mín. 3,5 s, uniforme). Cada render gera também `<slug>_capa.png` (+ `_capa_grade.png`).
