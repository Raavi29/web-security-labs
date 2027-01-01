"""GH-03. A review runs as a script for every visitor (CWE-79)."""

from markupsafe import Markup, escape


def breakable(text):
    return Markup(text)  # noqa: S704


def fixed(text):
    # Escaping happens on the way out, not on the way in. The database keeps
    # what the customer wrote, and every page decides how to show it.
    return escape(text)
