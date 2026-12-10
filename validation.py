"""Reusable input validation for the visitor-facing forms."""
import re

def required_text(value, label, maximum=1000):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} cannot be empty.")
    value = value.strip()
    if len(value) > maximum:
        raise ValueError(f"{label} must be at most {maximum} characters.")
    return value

def validate_name(value):
    value = required_text(value, "Name", 100)
    # Permit Unicode letters and common punctuation in Malaysian names.
    if not any(c.isalpha() for c in value) or not all(
        c.isalpha() or c in " -.'’/@" for c in value
    ):
        raise ValueError("Name must contain letters, not numbers or unsupported symbols.")
    return value

def validate_email(value):
    value = required_text(value, "Email", 254)
    if not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", value):
        raise ValueError("Enter a valid email, for example visitor@example.com.")
    local, domain = value.rsplit("@", 1)
    if len(local)>64 or local.startswith(".") or local.endswith(".") or ".." in local or any(
        part.startswith("-") or part.endswith("-") for part in domain.split(".")
    ):
        raise ValueError("Enter a valid email address.")
    return value

def validate_phone(value):
    value = required_text(value, "Phone number", 30)
    if not re.fullmatch(r"\+?[0-9][0-9 -]*", value):
        raise ValueError("Phone must contain digits, optionally +, spaces or hyphens.")
    digits = re.sub(r"\D", "", value)
    if not 7 <= len(digits) <= 15:
        raise ValueError("Phone number must contain 7–15 digits.")
    return value

def whole_number(value, label, minimum=1, maximum=None):
    if isinstance(value, bool) or not (isinstance(value,int) or
        isinstance(value,str) and re.fullmatch(r"[0-9]+",value.strip())):
        raise ValueError(f"{label} must be a whole number.")
    number = int(value)
    if number < minimum or (maximum is not None and number > maximum):
        if maximum is None:
            raise ValueError(f"{label} must be at least {minimum}.")
        raise ValueError(f"{label} must be between {minimum} and {maximum}.")
    return number
