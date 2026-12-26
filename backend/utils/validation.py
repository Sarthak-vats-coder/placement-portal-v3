import re
from datetime import datetime, timezone
from urllib.parse import urlsplit


def json_object(request):
    value = request.get_json(silent=True)
    return value if isinstance(value, dict) else None


def nonempty_string(value, max_length):
    return isinstance(value, str) and 0 < len(value.strip()) <= max_length


def valid_email(value):
    return nonempty_string(value, 100) and re.fullmatch(r"[^\s@]+@[^\s@]+", value) is not None


def valid_url(value):
    if not isinstance(value, str) or len(value) > 255:
        return False
    try:
        parsed = urlsplit(value)
        return parsed.scheme in {"http", "https"} and bool(parsed.hostname)
    except ValueError:
        return False


def utc_datetime(value):
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def deadline_open(deadline):
    return utc_datetime(deadline) >= datetime.now(timezone.utc)
