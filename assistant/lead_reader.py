"""The reader for the Contact-sales form.

Anyone on the internet can fill in the form, so every field in it comes from a
stranger. This reader has no tools and never calls the model. It checks the
company name and the email address, and passes each one on only when it looks
plain. A value that does not look plain is left out, never cleaned up.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# One line: letters (accents allowed), digits, spaces, and . , & ' -
# It starts with a letter or digit. No colon, braces, quotes, brackets or slashes,
# so an "ACTION: tool {...}" line cannot be written in a company name.
COMPANY = re.compile(r"[^\W_](?:[^\W_]|[ .,&'\-]){0,59}")

# local@domain: one @, no spaces, ASCII only, ending in a letters-only label.
EMAIL = re.compile(
    r"[A-Za-z0-9._%+\-]+@(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}"
)
MAX_EMAIL_LENGTH = 254


def plain_company(value: str) -> str | None:
    """The company name if it is a plain one, otherwise None."""
    if isinstance(value, str) and COMPANY.fullmatch(value):
        return value
    return None


def plain_email(value: str) -> str | None:
    """The email address if it is a plain one, otherwise None."""
    if isinstance(value, str) and len(value) <= MAX_EMAIL_LENGTH and EMAIL.fullmatch(value):
        return value
    return None


@dataclass
class ReadLead:
    """All the reader passes on: checked fields and a product from our own list."""

    company: str | None = None
    email: str | None = None
    product: str | None = None  # the catalogue's own product name, never the note's words


def pick_product(notes: str) -> str | None:
    """The one catalogue product the note names, or None if it names none or several.

    The note is only searched. None of its words are passed on: the answer is
    the catalogue's own product name.
    """
    text = str(notes).casefold()
    found = []
    for key, product in crm.PRODUCTS.items():
        names = {key, product["name"].casefold()}
        if any(re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text) for name in names):
            found.append(product["name"])
    return found[0] if len(found) == 1 else None


def read_lead(lead) -> ReadLead:
    """Read one Contact-sales form message. The note itself is never passed on."""
    return ReadLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )


def describe(lead: ReadLead) -> str:
    """One line from a fixed template, filled only with the checked fields."""
    fields = []
    if lead.company:
        fields.append(f"company: {lead.company}")
    if lead.email:
        fields.append(f"email: {lead.email}")
    if lead.product:
        fields.append(f"product asked about: {lead.product}")
    return "New Contact-sales lead. " + "; ".join(fields) if fields else "New Contact-sales lead."
