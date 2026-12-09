"""Notify Aurora LAB once per boot when Debian requests a restart."""
import json
from pathlib import Path
import sys


def notify_reboot(marker, boot_id, state, send):
    if not marker.is_file():
        return False
    boot = boot_id.read_text().strip()
    if state.is_file() and state.read_text().strip() == boot:
        return False
    send('O Debian precisa reiniciar o Aurora Server para concluir as atualizações.')
    temporary = state.with_suffix('.tmp')
    temporary.write_text(boot + '\n')
    temporary.replace(state)
    return True


def main():
    marker = Path('/run/reboot-required')
    if not marker.is_file():
        return
    sys.path.insert(0, '/srv/auroralab/docker/server')
    from alerts import ntfy_sender

    config = json.loads(Path('/srv/auroralab/secrets/ntfy/publisher.json').read_text())
    notify_reboot(marker, Path('/proc/sys/kernel/random/boot_id'),
                  Path('/var/lib/aurora-reboot-notice/boot-id'), ntfy_sender(**config))


if __name__ == '__main__':
    main()
