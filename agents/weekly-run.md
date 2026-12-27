# Weekly run

The scheduled task runs this once a week. Since 2026-12-27 Rohan wants the weekly run to do **one thing only: the opportunities check.**
Do not add, change or research agencies, academies, photographers, titleholders or guides. Rohan does those himself.

## Each run
1. Read `agents/RULES.md` (especially 1 and 6f), `notes/mentor.md` (highest priority), and the newest entry in `notes/agent-log.md`.
2. Opportunities check: search the news and the organisers in `data/organisers.json` for pageant applications, auditions and model searches open in Sri Lanka. Use the `researcher` subagent, then the `checker` subagent.
   - Add verified calls to `data/opportunities.json` (rules in RULES.md 6f: official page or named news report, with a closing date or a posted date; never guess a date).
   - Remove calls that closed more than a month ago.
3. Run `pip install -r requirements.txt` if needed, then `python3 build.py`. It must pass.
4. Add a short entry at the TOP of `notes/agent-log.md`:

```
## YYYY-MM-DD
- Opportunities checked: …
- Added: … (with source)
- Removed: …
- Questions for Rohan: …
```

5. If nothing changed, still add the log entry. Commit only the files you changed (`data/opportunities.json`, `notes/agent-log.md` and the rebuilt `site/`), with a clear message, and push to `main`. Then stop.
