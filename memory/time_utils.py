from datetime import datetime, timezone


def utc_now():
    """Return a naive datetime whose value is normalized to UTC.

    SQLite stores DateTime values as strings and does not reliably retain
    timezone information, so this project stores UTC consistently and treats
    loaded naive values as UTC as well.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)
