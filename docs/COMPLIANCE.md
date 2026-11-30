# Compliance (portão automático em `motor/compliance.py`)
- BLOQUEIA: `autorizacao_proprietario` ≠ true; endereço (rua/av.), telefone, CPF ou "CRECI" digitado nos textos.
- Identificação: a LOG confirmou (30/11/2026) que o Victor, como captador, não exibe CRECI; ele posta e encaminha ao corretor. Aviso só se o job marcar `identificacao_log_confirmada: false`.
- Autorização da LOG (logo/nome) e das fotos: confirmadas pelo Victor em 30/11/2026.
- Dados do imóvel só vêm do job. Sem preço, prazo ou promessa de resultado.
- Fotos de proprietários nunca vão para o Git (`.gitignore`).
- Declaração do Victor (30/11/2026): fotos que ele envia já têm autorização e fazem parte do trabalho dele com a LOG.
