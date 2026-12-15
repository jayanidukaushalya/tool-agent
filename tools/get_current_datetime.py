from datetime import datetime

DESCRIPTION = "Get the current local date, time and weekday."


def run():
    """Return the local date, time and weekday."""
    return datetime.now().astimezone().strftime("%A, %d %B %Y, %H:%M:%S %Z")
