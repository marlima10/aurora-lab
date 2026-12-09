#!/bin/sh
# Report the primary project and the services with independent Compose projects.
set -eu
root=${1:-$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)}
cd "$root"

printf '%s\n' '== Aurora LAB =='
docker compose ps

printf '\n%s\n' '== OpenCloud =='
docker compose -p auroralab-opencloud -f compose.opencloud.yaml ps

printf '\n%s\n' '== Home Assistant =='
docker compose -p auroralab-homeassistant -f compose.homeassistant.yaml ps
