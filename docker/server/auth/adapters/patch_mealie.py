"""Fail closed when the reviewed native Mealie entry point changes."""
from pathlib import Path
import hashlib
import sys

path = Path(sys.argv[1])
raw = path.read_bytes()
expected = '99ec5b9ef8ad97e13ec7a0a6ebb42a3bf5841ba0686663590629d84909997a2c'
if hashlib.sha256(raw).hexdigest() != expected:
    raise SystemExit('Mealie entry point differs from reviewed revision')
insertion = '\nfrom aurora_mealie import AuroraIdentityMiddleware\napp.add_middleware(AuroraIdentityMiddleware)\n\n'
text = raw.decode()
anchor = '\nif __name__ == "__main__":'
if text.count(anchor) != 1:
    raise SystemExit('Mealie entry point anchor is ambiguous')
path.write_text(text.replace(anchor, insertion + anchor))
