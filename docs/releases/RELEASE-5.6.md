# Aurora LAB 5.6

- **Avisos no celular.** O Monitor envia pelo ntfy alertas de indisponibilidade, recuperação, disco crítico e falha ou atraso do backup. O aviso de teste chegou ao iPhone com a tela aberta e bloqueada.
- **Fitness legado.** O código PHP e as páginas exclusivas do Fitness saíram do repositório. O perfil portátil roda apenas o portal estático com Nginx. Os dados arquivados e a verificação de backups antigos foram preservados.
- **Implantação seletiva.** O script exige um checkout Git limpo, verifica um backup novo, recria os serviços selecionados e usa os healthchecks dos contêineres. As imagens anteriores são mantidas para retorno.
- **Testes e dependências.** A CI roda na rafael e em pull requests para a main. O relatório mensal apresenta novas versões e avisos de segurança para revisão manual.
