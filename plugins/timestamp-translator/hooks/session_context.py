#!/usr/bin/env python3
"""SessionStart hook: tell Claude the current time and the UTC display convention."""
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

tz = os.environ.get("TIMESTAMP_TZ", "America/New_York")
now = datetime.now(timezone.utc)
local = now.astimezone(ZoneInfo(tz))
print(
    f"Time convention (timestamp-translator plugin): it is now {local:%-I:%M %p} {local.tzname()} "
    f"({now:%Y-%m-%d %H:%M} UTC). Whenever you show a UTC timestamp, put the {tz} time in "
    f"parentheses before it, e.g. ({local:%-I:%M %p} {local.tzname()}) {now:%Y-%m-%d %H:%M} UTC. "
    "Use the timestamp-translator skill's tz_convert.py script for exact conversions."
)
