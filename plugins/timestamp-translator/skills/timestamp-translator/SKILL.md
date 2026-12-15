---
name: timestamp-translator
description: This skill should be used whenever a response shows, quotes or discusses a UTC timestamp - CompactConnect records, CloudWatch logs and alarms, DynamoDB items, CloudTrail events, API responses, error emails, support tickets, ISO 8601 times ending in Z or +00:00, or epoch times - and when the user asks "what time is that for me", "convert to my time", "in my timezone" or "what time is it in UTC". It puts the user's local time in parentheses before each UTC time.
---

# Local time before UTC

CompactConnect stores and logs every time in UTC. Show the user's local time too, local first, in parentheses.

## Which time zone

Use, in order: a zone the user names in the conversation; the `TIMESTAMP_TZ` environment variable (an IANA name such as `America/Denver`); otherwise `America/New_York` (US Eastern). Use the zone's own abbreviation for that date: EST or EDT, MST or MDT, and so on. Never label a daylight-saving time with the standard abbreviation.

## Format

`(<local time> <zone abbreviation>) <UTC date and time> UTC`

- Same calendar day: `(10:30 AM EST) 2026-12-15 15:30 UTC`
- Local day differs from the UTC day: include it, e.g. `(Mon Dec 14, 10:10 PM EST) 2026-12-15 03:10 UTC`
- Keep seconds when the source has them: `(2:05:09 PM EDT) 2026-07-04 18:05:09 UTC`

## Rules

1. Convert with the script whenever a shell is available, instead of doing the arithmetic in your head:
   `python3 ${CLAUDE_PLUGIN_ROOT}/skills/timestamp-translator/scripts/tz_convert.py <timestamp> [<timestamp> ...]`
   Add `--tz <IANA zone>` for a zone the user named. It accepts ISO 8601, `YYYY-MM-DD HH:MM[:SS]`, CloudWatch `DD/Mon/YYYY:HH:MM:SS +0000`, epoch seconds and milliseconds, and `now`. Pass several at once, or `-` to read one per line from stdin.
2. Without a shell, convert manually using the zone's offset for that date, and carry the day when it crosses midnight.
3. Apply it to every UTC time in prose, tables and summaries. In a table, add a local-time column to the left of the UTC column instead of repeating parentheses in each cell.
4. Leave raw log lines, code, JSON, query text and command output unchanged; add the converted times after them. Never rewrite a timestamp inside a query, filter or file the user will run or keep, because CompactConnect and AWS expect UTC.
5. When the user gives a local time to search for (for example "around 3pm yesterday"), convert it to UTC for the query, and say both.
6. Durations and relative times ("15 minutes later", "2 hours ago") need no conversion.
7. Timestamps with a non-UTC offset: convert to UTC first, then show both as above.
