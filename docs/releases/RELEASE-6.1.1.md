# Aurora LAB 6.1.1

- Padroniza as tags das imagens próprias do Compose em `auroralab-<serviço>:6.1.0`, com o mesmo ID de imagem da versão que já estava em execução.
- O instalador por pacote valida o ID aprovado, limita cada etapa a um serviço e exige backup, restauração isolada e checagens de saúde.
- O OpenCloud e o Home Assistant continuam em projetos Compose próprios, cobertos pelo backup principal e pela validação de restauração.

## Validação

A implantação por pacote padronizou 11 serviços, um de cada vez, com o mesmo ID de imagem. O Monitor já usava a tag padronizada. O diagnóstico confirmou as 12 imagens próprias em `6.1.0`, Monitor HTTP 200 e OpenCloud e Home Assistant saudáveis. A última restauração isolada passou.

Das 108 imagens inventariadas nesta rodada, 73 foram arquivadas com SHA-256 e retiradas. O volume do OctoPrint também foi arquivado e retirado. O inventário final confirmou 35 imagens, nenhum volume órfão e 69,5 GiB em uso, abaixo da meta de 70 GiB. Os scripts de implantação avulsos foram arquivados.
