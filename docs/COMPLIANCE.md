# Compliance (portão automático em `motor/compliance.py`)
- BLOQUEIA: `autorizacao_proprietario` ≠ true; endereço (rua/av.), telefone, CPF ou "CRECI" digitado nos textos.
- AVISA: `identificacao_log_confirmada` ≠ true → confirmar com a LOG a identificação exigida (nome/CRECI do responsável) antes de postar.
- Dados do imóvel só vêm do job. Sem preço, prazo ou promessa de resultado.
- Fotos de proprietários nunca vão para o Git (`.gitignore`).
- Declaração do Victor (30/11/2026): fotos que ele envia já têm autorização e fazem parte do trabalho dele com a LOG.
