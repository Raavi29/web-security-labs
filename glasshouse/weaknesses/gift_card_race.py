"""GH-12. A gift card can be spent twice at once (CWE-362)."""

import time


def breakable(db, code, amount, pause):
    # Read, think, write. Two orders that arrive together both read the old
    # balance, and both are told there is enough.
    row = db.execute("SELECT balance FROM gift_cards WHERE code = ?", (code,)).fetchone()
    if row is None or row["balance"] < amount:
        return False
    time.sleep(pause)  # stands in for the call to a payment provider
    db.execute("UPDATE gift_cards SET balance = ? WHERE code = ?", (row["balance"] - amount, code))
    db.commit()
    return True


def fixed(db, code, amount, pause):
    # Check and change in one statement. The database runs them one after the
    # other, so the second order sees what the first one left.
    done = db.execute(
        "UPDATE gift_cards SET balance = balance - ? WHERE code = ? AND balance >= ?",
        (amount, code, amount),
    )
    db.commit()
    time.sleep(pause)
    return done.rowcount == 1
