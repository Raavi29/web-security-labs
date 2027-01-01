"""GH-09. The browser decides the price (CWE-602)."""


def breakable(form, product):
    # A hidden field is hidden from the page, not from the person.
    return int(form.get("price", product["price"]))


def fixed(form, product):
    return product["price"]
