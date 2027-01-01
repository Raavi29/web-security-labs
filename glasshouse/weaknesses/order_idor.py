"""GH-07. Order numbers open other people's orders (CWE-639)."""


def breakable(db, order_id, user):
    return db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()


def fixed(db, order_id, user):
    # Ownership is part of the question, so there is no order to leak. The page
    # says "not found" either way, and does not confirm that the order exists.
    return db.execute(
        "SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, user["id"])
    ).fetchone()
