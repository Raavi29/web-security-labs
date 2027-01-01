# Glasshouse

One plant shop, built twice. The **breakable** build has sixteen real web
weaknesses left in on purpose. The **fixed** build is the same shop with every
one repaired. The point is to attack the first, read the one-screen difference,
and confirm the repair holds on the second.

It is a teaching target, like [DVWA](https://github.com/digininja/DVWA) or
[OWASP Juice Shop](https://owasp.org/www-project-juice-shop/), built small so the
whole of each flaw and its fix fits on one page.

> **The breakable build is dangerous by design.** It reads files off your disk,
> trusts forged logins and runs scripts from its own pages. Run it on your own
> computer only. It refuses to start on any address but `127.0.0.1`.

## The sixteen weaknesses

Each is in `glasshouse/weaknesses/<name>.py`, which holds the same function
twice: `breakable` and `fixed`. The shop calls one or the other, and nothing
else changes, so the repair is the diff between two short functions.

| # | Weakness | CWE | OWASP 2025 |
|---|----------|-----|------------|
| GH-01 | Search text becomes part of the SQL | [89](https://cwe.mitre.org/data/definitions/89.html) | A03 Injection |
| GH-02 | Search text comes back as HTML (reflected XSS) | [79](https://cwe.mitre.org/data/definitions/79.html) | A03 Injection |
| GH-03 | A review runs as a script for every visitor (stored XSS) | [79](https://cwe.mitre.org/data/definitions/79.html) | A03 Injection |
| GH-04 | A guide name can point at any file (path traversal) | [22](https://cwe.mitre.org/data/definitions/22.html) | A01 Broken Access Control |
| GH-05 | Another website can change your email (CSRF) | [352](https://cwe.mitre.org/data/definitions/352.html) | A01 Broken Access Control |
| GH-06 | The admin page never asks who you are | [862](https://cwe.mitre.org/data/definitions/862.html) | A01 Broken Access Control |
| GH-07 | Order numbers open other people's orders (IDOR) | [639](https://cwe.mitre.org/data/definitions/639.html) | A01 Broken Access Control |
| GH-08 | Signing up can include making yourself admin (mass assignment) | [915](https://cwe.mitre.org/data/definitions/915.html) | A08 Software and Data Integrity |
| GH-09 | The browser decides the price | [602](https://cwe.mitre.org/data/definitions/602.html) | A04 Insecure Design |
| GH-10 | Buying minus three plants earns money | [1284](https://cwe.mitre.org/data/definitions/1284.html) | A04 Insecure Design |
| GH-11 | One coupon works again and again | [837](https://cwe.mitre.org/data/definitions/837.html) | A04 Insecure Design |
| GH-12 | A gift card can be spent twice at once (race) | [362](https://cwe.mitre.org/data/definitions/362.html) | A04 Insecure Design |
| GH-13 | Leaked passwords can be looked up (unsalted MD5) | [916](https://cwe.mitre.org/data/definitions/916.html) | A02 Cryptographic Failures |
| GH-14 | The session key is in every tutorial | [1391](https://cwe.mitre.org/data/definitions/1391.html) | A07 Identification and Authentication |
| GH-15 | Unlimited guesses at a password | [307](https://cwe.mitre.org/data/definitions/307.html) | A07 Identification and Authentication |
| GH-16 | The login page forwards you anywhere (open redirect) | [601](https://cwe.mitre.org/data/definitions/601.html) | A01 Broken Access Control |

The mapping is to the [OWASP Top 10:2025](https://top10.owasp.org/2025/).
Longer write-ups, one per weakness, are in [`docs/weaknesses.md`](docs/weaknesses.md).

## Run it

```
pip install -r requirements.txt

python -m glasshouse serve breakable     # http://127.0.0.1:5001
python -m glasshouse serve fixed         # http://127.0.0.1:5002
```

Both ship with the same plants and these accounts (the passwords are weak on
purpose and belong to nobody):

| Email | Password | Role |
|-------|----------|------|
| `asha@glasshouse.test` | `greenhouse` | admin |
| `mina@example.test` | `sunflower` | customer |

## Attack it

`attack` runs every weakness against a shop and says which got through. Point it
at the breakable build and all sixteen work; point it at the fixed build and none
do. This is the same code the tests run, so the repairs are proven, not claimed.

```
python -m glasshouse attack http://127.0.0.1:5001 --leaked-db instance/breakable.db
```

```
GH-01  Search text becomes part of the SQL           BROKEN   search for a plant that does not exist returned the catalogue
GH-06  The admin page never asks who you are         BROKEN   a customer opened the admin page
GH-12  A gift card can be spent twice at once        BROKEN   one ₹500 card paid for two ₹340 orders
...
16 of 16 attacks worked against http://127.0.0.1:5001
```

Against the fixed build: `0 of 16 attacks worked`.

## The tests are the proof

```
pip install -r requirements-dev.txt
pytest
```

The suite starts both builds and runs all sixteen attacks against each. It asserts
every one **succeeds on breakable** and **fails on fixed** (32 checks), plus that
the shop itself still works in both. If a repair ever regresses, a test goes red.

## How it is built

Flask, server-rendered with Jinja, SQLite with one file per build. No JavaScript
build step and no framework magic, so the security decision in each handler is
visible in the handler. `glasshouse/app.py` is the whole shop; `glasshouse/db.py`
is the schema and seed data.

## A note on scope

This is a learning project. Real shops need defence in depth, dependency
scanning, logging and monitoring, and a security review, none of which a toy like
this can stand in for. The value here is seeing one clean flaw and one clean fix
at a time.
