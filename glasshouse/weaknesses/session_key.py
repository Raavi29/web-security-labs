"""GH-14. The session key is in every tutorial (CWE-1391)."""

import secrets
from pathlib import Path


def breakable(instance):
    # Flask signs the session cookie with this. Whoever knows it can write
    # their own cookie, and "dev" is the first thing anybody tries.
    return "dev"


def fixed(instance):
    # Made once, kept out of the code, readable only by the owner.
    path = Path(instance) / "session.key"
    if not path.exists():
        path.touch(mode=0o600)
        path.write_text(secrets.token_hex(32))
    return path.read_text()
