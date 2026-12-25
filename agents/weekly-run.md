# Weekly run

The scheduled task runs this once a week. Do at most **3 tasks**, done well.

## Each run
1. Read, in this order: `agents/RULES.md`, `notes/mentor.md` (Rohan's instructions, highest priority), the newest 4 entries in `notes/agent-log.md`, `notes/backlog.md`, `notes/keyword-plan.md`, `notes/to-verify.md`.
2. Pick up to 3 tasks, in this priority:
   1. Anything Rohan asked for in `notes/mentor.md` that isn't done yet.
   2. Fixes: something Rohan answered in `notes/to-verify.md`, a broken link, a titleholder or listing that's out of date.
   3. One directory task: find 2–5 new real agencies, academies or photographers (with sources), or confirm that existing listings are still active.
   4. The next unchecked guide in `notes/backlog.md`.
   Aim for a mix: usually 1 directory task and 1–2 guides.
3. For each guide: use the `researcher` subagent, then the `writer` subagent, then the `checker` subagent. Fix everything the checker reports.
   For directory and titleholder tasks: `researcher` then `checker`.
4. Run `pip install -r requirements.txt` if needed, then `python3 build.py`. It must pass.
5. Tick finished items in `notes/backlog.md`. Add new guide ideas you found to the bottom of the backlog.
6. Add an entry at the TOP of `notes/agent-log.md`:

```
## YYYY-MM-DD
- Did: …
- Why: …
- Pages/data changed: …
- New listings (for Rohan to contact and mark Checked): …
- Questions for Rohan: …
- Next: …
```

7. Commit only the files you changed (including the rebuilt `site/`), with a clear message, and push to `main`. Then stop.

## Opportunities check (every run)
Search the news and the organisers in `data/organisers.json` for pageant applications, auditions and model searches open in Sri Lanka. Add verified ones to `data/opportunities.json` (rules in RULES.md 6f) and remove expired ones. Log what you checked in notes/agent-log.md.
