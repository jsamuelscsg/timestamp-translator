# timestamp-translator

CompactConnect records and logs times in UTC. This plugin makes Claude show your local time in parentheses before every UTC time:

`(10:30 AM EST) 2026-12-15 15:30 UTC`

## What's included

| Part | What it does |
| --- | --- |
| Skill `timestamp-translator` | The format and rules: daylight saving, day changes, tables, and leaving queries and raw logs in UTC. Works in the Claude app and Claude Code. |
| Script `tz_convert.py` | Exact conversions for ISO 8601, CloudWatch and epoch timestamps. Claude runs it when a shell is available. |
| Startup hook | In Claude Code, adds the current local and UTC time and the convention to every session. |

## Your time zone

US Eastern is the default. To use another zone, add this to `~/.zshrc` (or `~/.bashrc`) and open a new terminal:

```
export TIMESTAMP_TZ=America/Denver
```

Any IANA zone name works: `America/Chicago`, `America/Denver`, `America/Los_Angeles`, `UTC`. In the Claude app, just tell Claude your time zone.

## Using Cursor

Cursor doesn't run Claude plugins. Use the rule file in `cursor/` at the root of this repo instead (see the main README).

## Requirements

Python 3.9 or later for the script and hook, on macOS, Linux or Windows. On Windows, also run `pip install tzdata` once. A misspelled time zone falls back to US Eastern with a note instead of an error.

Run the tests with `python3 -m unittest discover tests` from this folder.
