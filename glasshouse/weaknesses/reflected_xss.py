"""GH-02. Search text comes back as HTML (CWE-79)."""

from markupsafe import Markup, escape


def breakable(text):
    # Markup() tells the template "this is already safe HTML". It is not.
    return Markup(text)  # noqa: S704


def fixed(text):
    return escape(text)
