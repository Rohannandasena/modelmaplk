# Model Map LK

Static site for modelmap.lk, a guide and directory for modelling in Sri Lanka.

- Edit content in `content/guides/*.md` and `data/*.json`, then run `python3 build.py` (needs `pip install -r requirements.txt`). The build writes `site/`, which Cloudflare deploys on every push to `main`.
- Agent team: read `agents/RULES.md` and follow `agents/weekly-run.md`. Subagents are in `.claude/agents/` (researcher, writer, checker).
- Rohan's instructions: `notes/mentor.md` (highest priority).
