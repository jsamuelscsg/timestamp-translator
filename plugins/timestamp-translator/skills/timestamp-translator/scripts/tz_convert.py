#!/usr/bin/env python3
"""Convert UTC timestamps to "(local) UTC" pairs. Default zone: America/New_York.

Usage:
  tz_convert.py now
  tz_convert.py 2026-12-15T15:30:00Z 1734276600 1734276600123
  echo "2026-07-04 18:05:09.123" | tz_convert.py -
  tz_convert.py --tz America/Chicago 2026-12-15T15:30:00Z
Accepts ISO 8601 (Z, +00:00 or no offset = UTC), "YYYY-MM-DD HH:MM[:SS[.fff]]",
CloudWatch "DD/Mon/YYYY:HH:MM:SS +0000", and epoch seconds or milliseconds.
Zone: --tz, else the TIMESTAMP_TZ environment variable, else America/New_York.
Works on Python 3.9+ on macOS, Linux and Windows (Windows also needs: pip install tzdata).
"""
import argparse
import os
import re
import sys
from datetime import datetime, timezone

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:  # Python 3.8 or older
    sys.exit("timestamp-translator needs Python 3.9 or later.")

DEFAULT_TZ = "America/New_York"
_FRACTION = re.compile(r"(\d{2}:\d{2}:\d{2})\.(\d+)")
_HAS_SECONDS = re.compile(r"\d{1,2}:\d{2}:\d{2}")


def resolve_zone(requested=None):
    """Return (ZoneInfo or None, warning). Falls back to Eastern, then to None if no tz database exists."""
    name = requested or os.environ.get("TIMESTAMP_TZ") or DEFAULT_TZ
    try:
        return ZoneInfo(name), ""
    except (ZoneInfoNotFoundError, ValueError):
        warning = f"Unknown time zone '{name}'; using {DEFAULT_TZ}. Use an IANA name such as America/Denver."
    try:
        return ZoneInfo(DEFAULT_TZ), warning
    except (ZoneInfoNotFoundError, ValueError):
        return None, "No time zone database found. On Windows, run: pip install tzdata"


def parse(raw):
    """Return (UTC datetime, whether the source included seconds)."""
    s = raw.strip()
    if s.lower() == "now":
        return datetime.now(timezone.utc), True
    if re.fullmatch(r"\d{12,13}", s):
        dt = datetime.fromtimestamp(int(s) / 1000, timezone.utc)
        return dt, bool(dt.second or dt.microsecond)
    if re.fullmatch(r"\d{9,11}(\.\d+)?", s):
        dt = datetime.fromtimestamp(float(s), timezone.utc)
        return dt, bool(dt.second or dt.microsecond)
    if re.fullmatch(r"\d{2}/\w{3}/\d{4}:\d{2}:\d{2}:\d{2} [+-]\d{4}", s):
        return datetime.strptime(s, "%d/%b/%Y:%H:%M:%S %z").astimezone(timezone.utc), True
    s2 = re.sub(r"\s*UTC$", "", s)
    s2 = re.sub(r"Z$", "+00:00", s2).replace(" ", "T", 1)
    # Python 3.9 and 3.10 accept only 3- or 6-digit fractions; normalize to 6.
    s2 = _FRACTION.sub(lambda m: f"{m.group(1)}.{(m.group(2) + '000000')[:6]}", s2)
    dt = datetime.fromisoformat(s2)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc), bool(_HAS_SECONDS.search(s))


def _clock(dt, seconds):
    hour = int(dt.strftime("%I"))  # portable: %-I fails on Windows
    return f"{hour}:{dt:%M}{dt.strftime(':%S') if seconds else ''} {dt:%p}"


def fmt(dt_utc, zone, seconds):
    utc_part = dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC" if seconds else "%Y-%m-%d %H:%M UTC")
    if zone is None:
        return utc_part
    local = dt_utc.astimezone(zone)
    day = "" if local.date() == dt_utc.date() else f"{local:%a %b} {local.day}, "
    return f"({day}{_clock(local, seconds)} {local.tzname()}) {utc_part}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tz")
    ap.add_argument("values", nargs="+")
    a = ap.parse_args()
    zone, warning = resolve_zone(a.tz)
    if warning:
        print(f"Note: {warning}", file=sys.stderr)
    vals = sys.stdin.read().split("\n") if a.values == ["-"] else a.values
    status = 0
    for v in (x for x in vals if x.strip()):
        try:
            dt, seconds = parse(v)
            print(f"{v.strip()} -> {fmt(dt, zone, seconds)}")
        except (ValueError, OverflowError, OSError):
            print(f"{v.strip()} -> could not parse", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
