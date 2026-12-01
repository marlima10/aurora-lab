# Docker portátil — portal estático

O `compose.yaml` executa o Nginx com os arquivos de `site/`. Use o Docker Desktop com contêineres Linux ou o Docker Compose no Linux. Na raiz do repositório, execute:

```sh
docker compose -f compose.yaml up -d
docker compose -f compose.yaml ps
```

Abra [o portal em localhost](http://localhost:8088/). As páginas e os ativos estáticos ficam disponíveis. Os dados do Monitor, o openGym e a autenticação dependem da instalação completa do Aurora Server. [Guia do servidor](AURORASERVER.md)

Para parar o portal portátil, use `docker compose -f compose.yaml stop`.
