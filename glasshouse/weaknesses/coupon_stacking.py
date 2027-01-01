"""GH-11. One coupon works again and again (CWE-837)."""


def breakable(db, codes, total):
    for code in codes:
        row = db.execute("SELECT percent FROM coupons WHERE code = ?", (code,)).fetchone()
        if row:
            total -= total * row["percent"] // 100
    return total


def fixed(db, codes, total):
    # One coupon per order, and the best one wins, so typing the same code ten
    # times or adding a second one changes nothing.
    best = 0
    for code in codes:
        row = db.execute("SELECT percent FROM coupons WHERE code = ?", (code,)).fetchone()
        if row:
            best = max(best, row["percent"])
    return total - total * best // 100
