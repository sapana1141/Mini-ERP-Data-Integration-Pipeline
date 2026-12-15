"""Small, dependency-free validators (easy to unit test)."""
import re

# Lowercase letters, digits and underscore; must start with a letter; 3-40 chars.
_DB_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{2,39}$")

# Names that must never be used as tenant databases.
_RESERVED = {"postgres", "template0", "template1"}


def validate_db_name(name: str) -> str:
    """Return the name if safe to use as a database identifier, else raise ValueError.

    Database names come from the URL (?db=...) and from the create-db form, so they
    are untrusted input. Restricting them to a strict pattern blocks SQL/URL injection.
    """
    if not isinstance(name, str) or not _DB_NAME_RE.fullmatch(name):
        raise ValueError(
            "Invalid database name: use 3-40 chars, lowercase letters, digits or "
            "underscore, starting with a letter."
        )
    if name in _RESERVED:
        raise ValueError("Reserved database name.")
    return name
