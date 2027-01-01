"""The sixteen weaknesses.

Each module holds the same function twice: `breakable` and `fixed`. The shop is
identical in both builds except for which of the two it calls, so the whole
difference between a hole and its repair fits on one screen.
"""

from dataclasses import dataclass
from importlib import import_module


@dataclass(frozen=True)
class Weakness:
    id: str
    module: str
    title: str
    cwe: int

    def load(self):
        return import_module(f"{__name__}.{self.module}")


ALL = [
    Weakness("GH-01", "sql_injection", "Search text becomes part of the SQL", 89),
    Weakness("GH-02", "reflected_xss", "Search text comes back as HTML", 79),
    Weakness("GH-03", "stored_xss", "A review runs as a script for every visitor", 79),
    Weakness("GH-04", "path_traversal", "A guide name can point at any file", 22),
    Weakness("GH-05", "csrf", "Another website can change your email", 352),
    Weakness("GH-06", "missing_role_check", "The admin page never asks who you are", 862),
    Weakness("GH-07", "order_idor", "Order numbers open other people's orders", 639),
    Weakness("GH-08", "mass_assignment", "Signing up can include making yourself admin", 915),
    Weakness("GH-09", "client_price", "The browser decides the price", 602),
    Weakness("GH-10", "negative_quantity", "Buying minus three plants earns money", 1284),
    Weakness("GH-11", "coupon_stacking", "One coupon works again and again", 837),
    Weakness("GH-12", "gift_card_race", "A gift card can be spent twice at once", 362),
    Weakness("GH-13", "password_storage", "Leaked passwords can be looked up", 916),
    Weakness("GH-14", "session_key", "The session key is in every tutorial", 1391),
    Weakness("GH-15", "login_guessing", "Unlimited guesses at a password", 307),
    Weakness("GH-16", "open_redirect", "The login page forwards you anywhere", 601),
]
BY_ID = {w.id: w for w in ALL}
