"""GH-04. A guide name can point at any file (CWE-22)."""

from pathlib import Path


def breakable(folder, name):
    # ?name=../db.py walks out of the folder.
    path = Path(folder) / name
    return path.read_text(encoding="utf-8") if path.is_file() else None


def fixed(folder, name):
    # Look the name up in a list of what exists. The user's text never
    # becomes a path, so there is nothing to walk out of.
    guides = {p.name: p for p in Path(folder).glob("*.txt")}
    path = guides.get(name)
    return path.read_text(encoding="utf-8") if path else None
