# Compliance (portão automático em `motor/compliance.py`)
- BLOQUEIA: `autorizacao_proprietario` ≠ true; endereço (rua/av.), telefone, CPF ou "CRECI" digitado nos textos.
- Identificação: a LOG confirmou (30/11/2026) que o Victor, como captador, não exibe CRECI; ele posta e encaminha ao corretor. Aviso só se o job marcar `identificacao_log_confirmada: false`.
- Autorização da LOG (logo/nome) e das fotos: confirmadas pelo Victor em 30/11/2026.
- Dados do imóvel só vêm do job. Sem preço, prazo ou promessa de resultado.
- Fotos de proprietários nunca vão para o Git (`.gitignore`).
- Declaração do Victor (30/11/2026): fotos que ele envia já têm autorização e fazem parte do trabalho dele com a LOG.
- Decisão do Victor (30/11/2026): o repositório fica **PÚBLICO** e jobs de imóveis reais (bairro e preço que ele mesmo informou) podem ser versionados. Continuam proibidos no Git: fotos, endereço, telefone, CPF, nome do proprietário, tokens/chaves. Não tornar privado nem reescrever histórico sem pedido dele.
- O portão também checa `gancho` (linhas/destaque/detalhe/preço) e `legenda_gancho`. Cobertos por teste automático.
- Modelo de profundidade: apenas Depth Anything V2 Small (Apache-2.0). Base/Large/Giant são CC-BY-NC (uso comercial proibido).

- Legendas por cômodo (`descricoes`) e `resumo`: só fatos vistos na foto ou confirmados pelo Victor (ex.: planejados, nº de quartos/suítes/vagas). O compliance varre esses textos (endereço, telefone, CPF, CRECI). Sem promessa, sem urgência falsa.
