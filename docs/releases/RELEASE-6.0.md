# Aurora LAB 6.0

- OpenCloud é o gerenciador de arquivos do Aurora Server. A pasta **Backups / Impressora 3D** recebeu os 109 arquivos do compartilhamento Samba e cada cópia foi conferida por SHA-256. O Samba, o Manyfold e o Redis dedicado foram retirados. Os arquivos de recuperação e os dados originais foram preservados.
- O Home Assistant voltou com login único pelo portal no navegador e acesso nativo pelo Companion. Inclui o calendário **Agenda Aurora** e avisos em um tópico ntfy próprio. O aviso de teste chegou ao celular.
- O MagicMirror consulta o calendário do Home Assistant para os perfis individuais autorizados. O Home Assistant também lê o feed privado do Aurora por uma integração de calendário remoto. Os eventos de origem Home Assistant ficam fora desse feed.
- A restauração isolada confirmou o SQLite do Home Assistant e o snapshot do OpenCloud, incluindo a restauração de arquivos e metadados do OpenCloud.

Os atalhos do OpenCloud e do Home Assistant estão no topo do portal. A troca de eventos foi validada nos dois sentidos e o acesso pelo navegador foi confirmado. A conferência do OpenCloud no cliente móvel ficou fora dos testes realizados.
