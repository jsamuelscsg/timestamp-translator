#!/usr/bin/env python3
"""Convert UTC timestamps to "(local) UTC" pairs. Default zone: America/New_York.

Usage:
  tz_convert.py now
  tz_convert.py 2026-12-15T15:30:00Z 1734276600 1734276600123
  echo "2026-07-04 18:05:09.123" | tz_convert.py -
  tz_convert.py --tz America/Chicago 2026-12-15T15:30:00Z
Accepts ISO 8601 (Z, +00:00 or no offset = UTC), "YYYY-MM-DD HH:MM[:SS[.fff]]",
CloudWatch "DD/Mon/YYYY:HH:MM:SS +0000", and epoch seconds or milliseconds.
"""
import argparse
import os
import re
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

DEFAULT_TZ = os.environ.get("TIMESTAMP_TZ", "America/New_York")


def parse(raw: str) -> datetime:
    s = raw.strip()
    if s.lower() == "now":
        return datetime.now(timezone.utc)
    if re.fullmatch(r"\d{12,13}", s):
        return datetime.fromtimestamp(int(s) / 1000, timezone.utc)
    if re.fullmatch(r"\d{9,11}(\.\d+)?", s):
        return datetime.fromtimestamp(float(s), timezone.utc)
    m = re.fullmatch(r"(\d{2})/(\w{3})/(\d{4}):(\d{2}:\d{2}:\d{2}) ([+-]\d{4})", s)
    if m:
        return datetime.strptime(s, "%d/%b/%Y:%H:%M:%S %z").astimezone(timezone.utc)
    s2 = s.replace(" UTC", "").replace("Z", "+00:00").replace(" ", "T", 1)
    dt = datetime.fromisoformat(s2)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def fmt(dt_utc: datetime, tz: str) -> str:
    local = dt_utc.astimezone(ZoneInfo(tz))
    secs = dt_utc.second or dt_utc.microsecond
    utc_part = dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC" if secs else "%Y-%m-%d %H:%M UTC")
    clock = local.strftime("%-I:%M:%S %p" if secs else "%-I:%M %p")
    day = "" if local.date() == dt_utc.date() else local.strftime("%a %b %-d, ")
    return f"({day}{clock} {local.tzname()}) {utc_part}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tz", default=DEFAULT_TZ)
    ap.add_argument("values", nargs="+")
    a = ap.parse_args()
    vals = sys.stdin.read().split("\n") if a.values == ["-"] else a.values
    status = 0
    for v in (x for x in vals if x.strip()):
        try:
            print(f"{v.strip()} -> {fmt(parse(v), a.tz)}")
        except ValueError:
            print(f"{v.strip()} -> could not parse", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
