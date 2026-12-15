import secrets
import string

DESCRIPTION = "Generate a secure random password."

PARAMETERS = {
    "type": "object",
    "properties": {
        "length": {
            "type": "integer",
            "description": "Number of characters, 8 to 128. Default 10.",
        },
        "use_symbols": {
            "type": "boolean",
            "description": "Include symbols such as !@#. Default true.",
        },
    },
}


def run(length=10, use_symbols=True):
    """Return a random password with letters, digits and optional symbols."""
    if not 8 <= length <= 128:
        raise ValueError("length must be between 8 and 128")

    groups = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if use_symbols:
        groups.append("!@#$%^&*()-_=+")

    # One character from every group, then fill the rest from all of them
    chars = [secrets.choice(group) for group in groups]
    pool = "".join(groups)
    chars += [secrets.choice(pool) for _ in range(length - len(chars))]
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)
