# Aurora LAB 6.1

- Atualiza o Debian e o kernel do Aurora Server. As atualizações automáticas usam apenas a origem de segurança e o ntfy avisa quando um reinício é necessário.
- Mantém o Portainer acessível pelo Tailscale. O firewall preserva o portal na porta 80 e o SSH na 22 para os clientes da rede local. O SSH direto de root e o encaminhamento X11 foram desativados.
- As ações administrativas exigem autenticação. A implantação sem senha aciona somente um pacote preparado e aprovado pelo administrador.
- O Monitor passa a usar imagem versionada com healthcheck. Os avisos de energia detectam desconexão do carregador, bateria baixa e retorno da alimentação. O UPower está configurado para desligamento em 8% de bateria.
- Foram arquivados e removidos três contêineres de teste. A retenção do journal foi limitada a 500 MB. Os diretórios do backend legado, Manyfold, Samba e Fitness foram retirados da instalação após arquivamento verificado.

## Validação da candidata

Em produção, o pacote atualizou o Monitor após o backup e a restauração isolada. O novo contêiner respondeu HTTP 200 no healthcheck antes de o instalador gravar a versão 6.1.0. Os testes automatizados de implantação e de alertas passaram. Rafael confirmou o acesso ao portal pela rede local com o Tailscale desligado no aparelho. Também recebeu os dois avisos do ntfy ao retirar e reconectar o carregador. O limiar de bateria baixa foi testado com dados sintéticos e Rafael confirmou a simulação do desligamento crítico.
