"""GH-15. Unlimited guesses at a password (CWE-307)."""

import time

LIMIT = 5
WINDOW = 15 * 60


def breakable(db, email, address):
    return True


def fixed(db, email, address):
    # Five wrong guesses for one account from one address, then a wait. Counting
    # both means a stranger cannot lock a customer out from somewhere else.
    wrong = db.execute(
        "SELECT COUNT(*) FROM failed_logins WHERE email = ? AND address = ? AND at > ?",
        (email, address, time.time() - WINDOW),
    ).fetchone()[0]
    return wrong < LIMIT
