import re
from urllib.parse import urlparse

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)


def encode(num: int) -> str:
    """Converts a base-10 integer (DB ID) to a Base62 string."""
    if num == 0:
        return ALPHABET[0]
    chars = []
    while num > 0:
        chars.append(ALPHABET[num % BASE])
        num //= BASE
    return "".join(reversed(chars))


def make_smart_code(url: str, row_id: int) -> str:
    """Builds a short slug using the domain name and Base62-encoded DB ID."""
    parsed = urlparse(url)
    host = parsed.netloc.lower().replace("www.", "")
    domain = host.split(".")[0] if host else "link"
    clean_domain = re.sub(r"[^a-z0-9]", "", domain)[:8] or "link"
    return f"{clean_domain}-{encode(row_id)}"