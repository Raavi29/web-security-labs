"""GH-01. Search text becomes part of the SQL (CWE-89)."""


def breakable(db, text):
    # The quote in `o'brien` ends the string early, and the rest runs as SQL.
    query = (
        "SELECT id, name, latin, price, stock FROM products "
        f"WHERE name LIKE '%{text}%' ORDER BY id"
    )
    return db.execute(query).fetchall()  # noqa: S608 (the flaw shown here)


def fixed(db, text):
    # The database gets the text separately, so it can only ever be text.
    # % and _ are wildcards in LIKE, so they are escaped as well.
    safe = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return db.execute(
        "SELECT id, name, latin, price, stock FROM products "
        "WHERE name LIKE ? ESCAPE '\\' ORDER BY id",
        (f"%{safe}%",),
    ).fetchall()
