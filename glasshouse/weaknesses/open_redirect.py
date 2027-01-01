"""GH-16. The login page forwards you anywhere (CWE-601)."""

from urllib.parse import urlsplit


def breakable(target):
    return target or "/"


def fixed(target):
    # Only paths on this shop. Browsers read // and /\ as "another site", so a
    # check for a leading slash is not enough.
    parts = urlsplit(target or "")
    ours = target and target.startswith("/") and not target.startswith(("//", "/\\"))
    return target if ours and not parts.scheme and not parts.netloc else "/"
