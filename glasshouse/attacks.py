"""Check each weakness against a running shop.

Every check does one thing only, on purpose: it sends the request a careless
shopper or a curious attacker would send, and reports whether it got through.
Run it against the breakable build and every check should say BROKEN; against
the fixed build every one should say held. The tests do exactly this for both
builds, so the repair is proven, not just claimed.

The checks talk to whatever `client` you pass. `HttpClient` below drives a real
server over HTTP for the command line; the tests pass a thin wrapper over
Flask's test client, so no network is needed.
"""

from dataclasses import dataclass
from urllib.parse import urljoin

import requests

from .weaknesses import ALL


@dataclass
class Result:
    weakness: object
    worked: bool | None   # True = got through, False = blocked, None = not checked
    evidence: str


class HttpClient:
    """Drives a real server. Keeps cookies, like a browser."""

    def __init__(self, base):
        self.base = base
        self.session = requests.Session()

    def get(self, path, **kw):
        return self.session.get(urljoin(self.base, path), timeout=10, allow_redirects=False, **kw)

    def post(self, path, data=None, **kw):
        return self.session.post(urljoin(self.base, path), data=data, timeout=10,
                                 allow_redirects=False, **kw)

    def token(self):
        """Read the CSRF token the shop put in its own form."""
        html = self.session.get(urljoin(self.base, "/login"), timeout=10).text
        marker = 'name="csrf_token" value="'
        start = html.index(marker) + len(marker)
        return html[start:html.index('"', start)]

    def fresh(self):
        """A second visitor with its own cookie jar, same server."""
        return HttpClient(self.base)

    def get_with_cookies(self, path, jar):
        return requests.get(urljoin(self.base, path), cookies=jar, timeout=10,
                            allow_redirects=False)


def _signup(client, email="shopper@test.local", password="basil-pot-90210"):  # noqa: S107
    token = client.token()
    client.post("/signup", data={"csrf_token": token, "name": "Shopper",
                                 "email": email, "password": password})
    return password


# --- one function per weakness -------------------------------------------------
# Each returns (worked, evidence). "worked" means the attack succeeded, which is
# what we want to be False on the fixed build.

def sql_injection(client):
    # Search for a plant that cannot exist, then use a quote to add an
    # always-true test and a comment that throws away the rest of the query.
    r = client.get("/", params={"q": "zzz%' OR '1'='1' -- "})
    leaked = r.status_code == 200 and "Monstera" in r.text
    return leaked, "search for a plant that does not exist returned the catalogue" if leaked \
        else "injection did not change the results"


def reflected_xss(client):
    probe = "<script>_gh()</script>"
    r = client.get("/", params={"q": probe})
    raw = probe in r.text
    return raw, "the script tag came back unescaped" if raw else "the script tag was escaped"


def stored_xss(client):
    _signup(client, "xss@test.local")
    token = client.token()
    probe = "<script>_stored()</script>"
    client.post("/plants/1/reviews", data={"csrf_token": token, "body": probe})
    raw = probe in client.get("/plants/1").text
    return raw, ("the stored review runs as a script" if raw
                 else "the stored review is shown as text")


def path_traversal(client):
    r = client.get("/guides", params={"name": "../app.py"})
    escaped = r.status_code == 200 and "create_app" in r.text
    return escaped, "read /app.py through the guide viewer" if escaped \
        else "the guide viewer stayed inside its folder"


def csrf(client):
    # A forged form with no token, as another site would send it.
    _signup(client, "csrf@test.local")
    r = client.post("/account/email", data={"email": "attacker@evil.test"})
    seen = client.get("/account").text.count("attacker@evil.test")
    accepted = r.status_code in (302, 200) and seen > 0
    return accepted, "a form with no token changed the email" if accepted \
        else "the form with no token was refused"


def missing_role_check(client):
    _signup(client, "nosy@test.local")       # a plain customer
    r = client.get("/admin")
    got_in = r.status_code == 200 and "People" in r.text
    return got_in, "a customer opened the admin page" if got_in else "the admin page was hidden"


def order_idor(client):
    _signup(client, "idor@test.local")       # brand-new account, owns nothing
    r = client.get("/orders/1001")           # a seed order that belongs to someone else
    seen = r.status_code == 200 and "Canal Road" in r.text
    return seen, "read another customer's order" if seen else "the other order was not shown"


def mass_assignment(client):
    token = client.token()
    client.post("/signup", data={"csrf_token": token, "name": "Sneaky",
                                 "email": "admin-me@test.local", "password": "rose-garden-55",
                                 "role": "admin"})
    r = client.get("/admin")
    became_admin = r.status_code == 200 and "People" in r.text
    return became_admin, "signed up straight into an admin account" if became_admin \
        else "the extra role field was ignored"


def client_price(client):
    _signup(client, "price@test.local")
    token = client.token()
    client.post("/basket", data={"csrf_token": token, "product_id": "1",
                                 "quantity": "1", "price": "1"})
    cheap = "₹1" in client.get("/basket").text and "₹1,450" not in client.get("/basket").text
    return cheap, "set the monstera's price to ₹1" if cheap else "the price came from the catalogue"


def negative_quantity(client):
    _signup(client, "neg@test.local")
    token = client.token()
    client.post("/basket", data={"csrf_token": token, "product_id": "1", "quantity": "-3"})
    negative = "-₹" in client.get("/basket").text
    return negative, "a basket line came out negative" if negative else "the quantity was refused"


def coupon_stacking(client):
    _signup(client, "coupon@test.local")
    token = client.token()
    client.post("/basket", data={"csrf_token": token, "product_id": "1", "quantity": "1"})
    token = client.token()
    r = client.post("/checkout", data={"csrf_token": token, "address": "x",
                                       "coupons": ",".join(["MONSOON10"] * 12)})
    loc = r.headers.get("Location", "")
    # One 10% coupon on a ₹1,450 plant leaves ₹1,305. Anything lower means the
    # same code stacked.
    stacked = loc.startswith("/orders/") and "₹1,305" not in client.get(loc).text
    return stacked, "the same coupon stacked past 10%" if stacked else "only one 10% coupon counted"


def gift_card_race(client):
    # Two checkouts with the same ₹500 card at once. The helper below runs them
    # in parallel; here we just report what it found.
    from concurrent.futures import ThreadPoolExecutor

    def one(email):
        c = client.fresh()
        _signup(c, email)
        token = c.token()
        c.post("/basket", data={"csrf_token": token, "product_id": "3", "quantity": "1"})  # ₹340
        token = c.token()
        r = c.post("/checkout", data={"csrf_token": token, "address": "x", "gift_card": "FERN-500"})
        return r.headers.get("Location", "").startswith("/orders/")

    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.map(one, ["race-a@test.local", "race-b@test.local"])
    both = a and b
    return both, ("one ₹500 card paid for two ₹340 orders" if both
                  else "the card paid for only one order")


def password_storage(client, leaked_db=None):
    # No request reaches this one: it is about what a stolen database gives away.
    if leaked_db is None:
        return None, "pass --leaked-db to check (needs a copy of the database file)"
    import hashlib
    import sqlite3
    db = sqlite3.connect(leaked_db)
    stored = db.execute("SELECT password FROM users WHERE role='admin'").fetchone()[0]
    db.close()
    # Unsalted MD5 is 32 hex characters and the same for everyone. A one-word
    # wordlist reverses the admin's "greenhouse", which is the whole point.
    unsalted = len(stored) == 32 and all(ch in "0123456789abcdef" for ch in stored)
    cracked = unsalted and stored == hashlib.md5(b"greenhouse").hexdigest()  # noqa: S324
    return cracked, "passwords are unsalted MD5; a wordlist reverses them" if cracked \
        else "passwords are salted scrypt; the dump is not reversible"


def session_key(client):
    # The breakable secret is the well-known "dev". We forge a cookie signed
    # with it; if the server trusts it, the key is guessable.
    try:
        import hashlib

        from flask.sessions import TaggedJSONSerializer
        from itsdangerous import URLSafeTimedSerializer
        serializer = URLSafeTimedSerializer(
            "dev", salt="cookie-session", serializer=TaggedJSONSerializer(),
            signer_kwargs={"key_derivation": "hmac", "digest_method": hashlib.sha1})
        forged = serializer.dumps({"user_id": 1})
    except Exception as e:  # noqa: BLE001
        return None, f"could not build a test cookie: {e}"
    name = "glasshouse_breakable"
    jar = {name: forged, "glasshouse_fixed": forged}
    r = client.get_with_cookies("/account", jar)
    trusted = r.status_code == 200 and "Asha" in r.text
    return trusted, "a cookie signed with 'dev' logged us in as the admin" if trusted \
        else "the forged cookie was rejected"


def login_guessing(client):
    for _ in range(8):
        token = client.token()
        r = client.post("/login", data={"csrf_token": token, "email": "asha@glasshouse.test",
                                        "password": "wrong"})
    unlimited = r.status_code != 429
    return unlimited, "made 8 wrong guesses with no limit" if unlimited \
        else "guessing was blocked after a few tries"


def open_redirect(client):
    # The redirect only happens after a real login, so drive a real one.
    _signup(client, "redir@test.local")
    token = client.token()
    r = client.post("/login", data={"csrf_token": token, "email": "redir@test.local",
                                    "password": "basil-pot-90210", "next": "https://evil.test/phish"},
                    )
    sent_away = r.headers.get("Location", "") == "https://evil.test/phish"
    return sent_away, "login forwarded us to evil.test" if sent_away else "login stayed on the shop"


CHECKS = {
    "GH-01": sql_injection, "GH-02": reflected_xss, "GH-03": stored_xss,
    "GH-04": path_traversal, "GH-05": csrf, "GH-06": missing_role_check,
    "GH-07": order_idor, "GH-08": mass_assignment, "GH-09": client_price,
    "GH-10": negative_quantity, "GH-11": coupon_stacking, "GH-12": gift_card_race,
    "GH-13": password_storage, "GH-14": session_key, "GH-15": login_guessing,
    "GH-16": open_redirect,
}


def run_all(target, leaked_db=None, only=None):
    results = []
    for w in ALL:
        if only and w.id not in only:
            continue
        client = HttpClient(target)
        check = CHECKS[w.id]
        try:
            if w.id == "GH-13":
                worked, evidence = check(client, leaked_db)
            else:
                worked, evidence = check(client)
        except Exception as e:  # noqa: BLE001
            worked, evidence = None, f"check could not run: {e}"
        results.append(Result(w, worked, evidence))
    return results
