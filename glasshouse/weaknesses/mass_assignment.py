"""GH-08. Signing up can include making yourself admin (CWE-915)."""


def breakable(form):
    # Takes whatever the form sends. The page has three boxes, but an attacker
    # can send a fourth one called `role`.
    return {"role": "customer", **form}


def fixed(form):
    return {
        "name": form.get("name", ""),
        "email": form.get("email", ""),
        "password": form.get("password", ""),
        "role": "customer",
    }
