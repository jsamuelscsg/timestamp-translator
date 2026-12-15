# timestamp-translator

| Plugin | What it does |
| --- | --- |
| [timestamp-translator](plugins/timestamp-translator) | Shows your local time (US Eastern by default) in parentheses before every UTC timestamp, e.g. `(10:30 AM EST) 2026-12-15 15:30 UTC`. |

## Claude Code

```
/plugin marketplace add jsamuelscsg/timestamp-translator
/plugin install timestamp-translator@joe-plugins
```

Start a new session afterward. To pick up changes later: `/plugin marketplace update joe-plugins`.

Not in US Eastern? Add `export TIMESTAMP_TZ=America/Denver` (your IANA zone) to `~/.zshrc` and open a new terminal.

## Cursor

Cursor doesn't run Claude plugins, so there's a rule file instead.

1. Copy `cursor/timestamp-translator.mdc` into your project's `.cursor/rules/` folder (create the folder if needed).
2. Edit the `Time zone:` line if you're not in US Eastern.
3. Cursor applies it to every chat in that project.

To use it in every project, open Cursor Settings, then Rules, and paste the file's text (without the lines between `---`) into User Rules.
