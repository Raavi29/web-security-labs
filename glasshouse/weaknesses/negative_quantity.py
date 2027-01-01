"""GH-10. Buying minus three plants earns money (CWE-1284)."""


def breakable(text):
    return int(text)


def fixed(text):
    quantity = int(text)
    if not 1 <= quantity <= 20:
        raise ValueError("Choose between 1 and 20.")
    return quantity
