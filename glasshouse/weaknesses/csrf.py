"""GH-05. Another website can change your email (CWE-352)."""

import hmac


def breakable(form, session):
    # A valid session cookie is taken as proof that the user meant this. But
    # the browser attaches the cookie to requests other sites make, too.
    return True


def fixed(form, session):
    # The form carries a random value that only our own pages can read.
    sent = form.get("csrf_token", "")
    return bool(session.get("csrf")) and hmac.compare_digest(sent, session["csrf"])
