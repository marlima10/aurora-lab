# Aurora LAB 6.0.2

- Corrige o atalho do Home Assistant no Mirror, que respondia 403 (commit `cd3b5a3`, de 07/12/2026).
- Contas com a permissão `homeassistant` no login único abrem o Home Assistant pela rota `/homeassistant` do portal. As demais seguem para a tela de login do próprio Home Assistant, na porta 8123.
- A correção já estava ativa em produção desde 07/12/2026, ainda com a versão 6.0.1. Esta versão alinha o número publicado ao código em execução.

## Validação

- O usuário confirmou em 07/12/2026 que o atalho voltou a abrir o Home Assistant.
- A imagem `auroralab-magicmirror` passa a usar a tag `6.0.2`. A implantação por pacote grava o `VERSION` 6.0.2 só depois da checagem de saúde.
