# Home Assistant Container

O Aurora Server usa o Home Assistant Container 2026.12.0, com imagem fixada por digest em `compose.homeassistant.yaml`. A instalação usa um projeto Compose separado, com porta local 8123. O Tailscale Serve publica HTTPS na tailnet. A conta de proprietário do Home Assistant é independente da conta do portal Aurora LAB.

## Acesso

No navegador, abra **Home Assistant** pelo portal. O gateway em HTTPS na porta 8124 exige a sessão Aurora e vincula o token nativo à identidade autorizada. No app Companion, use `https://<host-tailscale>:8123` com a conta nativa. A configuração HTTP do Home Assistant confia nos endereços específicos do gateway da rede Docker e do adaptador SSO.

## Agenda e notificações

O calendário local **Agenda Aurora** é a fonte Home Assistant na agenda do MagicMirror para os perfis individuais autorizados. A consulta usa uma conta local somente leitura e um token guardado em `secrets/ha-calendar-token`. A associação entre perfil e calendário fica no mapa `homeassistantCalendars` da configuração privada do Mirror.

No sentido inverso, o **Remote Calendar** importa o calendário **Aurora LAB - Rafael** por um feed iCalendar da rede Docker dedicada. O feed é limitado ao perfil autorizado, recupera os vínculos vigentes pelo login central e exclui os eventos do Home Assistant. A URL do feed contém uma credencial e fica na configuração privada da integração.

A integração ntfy usa uma rede interna dedicada e um tópico próprio. A conta do Home Assistant tem acesso a esse tópico, e o usuário leitor do celular pode assiná-lo. A publicação de teste foi confirmada no servidor.

## Dados e recuperação

`data/homeassistant/` contém autenticação, configuração e histórico, fora do Git. O backup do servidor inclui arquivos comuns e snapshots SQLite; novos serviços ou dispositivos externos não ganham backup automaticamente.

Para restaurar, pare homeassistant, preserve o estado atual e recoloque os arquivos e snapshots `sqlite-snapshots/homeassistant/` nos locais correspondentes. Não misture WAL/SHM antigos com um snapshot restaurado. Confira permissões, inicie e valide. Use a seleção Compose da instalação para parar/reiniciar, evitando aviso de órfãos.

Desativar o serviço não remove seus dados. Remova somente a rota Serve 8123 quando ela não for mais usada. Não recrie uma segunda instância pela loja CasaOS.

Referência da modalidade: [Home Assistant Container](https://www.home-assistant.io/installation/linux).
