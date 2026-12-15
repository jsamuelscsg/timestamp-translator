#!/usr/bin/env python3
"""SessionStart hook: tell Claude the current time and the UTC display convention.

Never fails: a bad TIMESTAMP_TZ or missing time zone database produces a short note instead of an error.
"""
import os
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "skills", "timestamp-translator", "scripts"))
try:
    from tz_convert import resolve_zone, fmt
except Exception:  # noqa: BLE001 - a broken install must not block the session
    sys.exit(0)

zone, warning = resolve_zone()
now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
example = fmt(now, zone, seconds=False)
zone_name = getattr(zone, "key", "UTC") if zone else "UTC"
message = (
    f"Time convention (timestamp-translator plugin): it is now {example}. Whenever you show a UTC timestamp, "
    f"put the {zone_name} time in parentheses before it, in that format. Use the timestamp-translator skill's "
    "tz_convert.py script for exact conversions."
)
if warning:
    message += f" Setup note for the user: {warning}"
print(message)
