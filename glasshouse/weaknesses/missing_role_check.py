"""GH-06. The admin page never asks who you are (CWE-862)."""


def breakable(user):
    # "Nobody links to /admin" is not a lock.
    return True


def fixed(user):
    return user is not None and user["role"] == "admin"
