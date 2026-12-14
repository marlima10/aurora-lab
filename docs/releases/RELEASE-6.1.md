# Aurora LAB 6.1

- Atualiza o Debian e o kernel do Aurora Server. As atualizações automáticas usam apenas a origem de segurança e o ntfy avisa quando um reinício é necessário.
- Mantém o Portainer acessível pelo Tailscale. O firewall preserva o portal na porta 80 e o SSH na 22 para os clientes da rede local. O SSH direto de root e o encaminhamento X11 foram desativados.
- As ações administrativas exigem autenticação. A implantação sem senha aciona somente um pacote preparado e aprovado pelo administrador.
- O Monitor passa a usar imagem versionada com healthcheck. Os avisos de energia detectam desconexão do carregador, bateria baixa e retorno da alimentação. O UPower está configurado para desligamento em 8% de bateria.
- Foram arquivados e removidos três contêineres de teste. A retenção do journal foi limitada a 500 MB. Os diretórios do backend legado, Manyfold, Samba e Fitness foram retirados da instalação após arquivamento verificado.
- A implantação por pacote atende também aos projetos separados do OpenCloud e do Home Assistant. A consulta de status reúne os três projetos. As imagens em execução mantêm suas referências até a próxima atualização de cada serviço.

## Validação em produção

Em produção, o pacote atualizou o Monitor após o backup e a restauração isolada. O novo contêiner respondeu HTTP 200 no healthcheck antes de o instalador gravar a versão 6.1.0. Os testes automatizados de implantação e de alertas passaram. Rafael confirmou o acesso ao portal pela rede local com o Tailscale desligado no aparelho. Também recebeu os dois avisos do ntfy ao retirar e reconectar o carregador. O limiar de bateria baixa foi testado com dados sintéticos e Rafael confirmou a simulação do desligamento crítico.

## Inventário de fechamento

O Aurora Server ficou em cerca de 65 GiB em uso, abaixo da meta de 70 GiB. A limpeza retirou nove imagens antigas e três volumes vazios. As cópias de retorno passaram na conferência de SHA-256. Um volume órfão com arquivos, dados legados preservados e as cópias de retorno permanecem armazenados.

O instalador e a consulta unificada de status foram instalados no Aurora Server. Os pacotes do OpenCloud e do Home Assistant passaram na simulação em produção com as imagens atuais. Os testes de sucesso e retorno de pacote usaram dados sintéticos.
