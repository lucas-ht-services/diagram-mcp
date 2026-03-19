import re


def to_kebab_case(name: str) -> str:
    """
    Normalize an arbitrary icon name to kebab-case.
    """

    s = re.sub(r"[_.\s/\\]+", "-", name)
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1-\2", s)
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", s)
    s = re.sub(r"-{2,}", "-", s).strip("-")

    return s.lower()
