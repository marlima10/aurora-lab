#!/bin/sh
# Preparar somente diretorios/arquivos ausentes; preservar dados existentes.
set -eu
cd "$(dirname "$0")/../.."

fail() {
    printf '%s\n' "$1" >&2
    exit 1
}

# Bind mounts ausentes podem ser criados como diretorios pelo Docker.
# rmdir nunca apaga conteudo: diretorios ocupados/com dados exigem revisao.
prepare_file_path() {
    file_path=$1
    [ ! -L "$file_path" ] || fail "Caminho de arquivo e um link simbolico; revise: $file_path"
    if [ -d "$file_path" ]; then
        if ! rmdir -- "$file_path" 2>/dev/null; then
            fail "Esperado arquivo em $file_path, mas existe um diretorio com conteudo ou em uso. Pare o servico que o monta e revise o caminho; nenhum conteudo foi removido."
        fi
        printf 'Diretorio vazio removido para preparar arquivo: %s\n' "$file_path"
    elif [ -e "$file_path" ] && [ ! -f "$file_path" ]; then
        fail "Esperado arquivo regular; revise: $file_path"
    fi
}

[ "$(id -u)" -eq 0 ] || fail 'Execute com sudo sh docker/server/prepare.sh'
umask 077
[ ! -L secrets ] || fail 'O diretorio secrets e um link simbolico; revise antes de preparar.'
mkdir -p data/opencloud-snapshot data/monitor data/backup-status data/tailscale secrets backups

# Validar antes de alterar permissoes ou solicitar a senha.
prepare_file_path .env

chmod 700 secrets backups data/tailscale
chmod 755 data/monitor data/backup-status
chown 65534:65534 data/monitor
[ -f .env ] || cp .env.example .env
chmod 600 .env

echo 'Preparacao concluida. Revise SERVER_IP em .env antes de iniciar.'
