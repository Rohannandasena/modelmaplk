# Model Map LK

The website at https://modelmap.lk: a free guide and directory for people starting modelling in Sri Lanka.

## How it works
- `content/guides/` — one Markdown file per guide (`/guides/<file-name>/`)
- `data/listings.json` — agencies, academies, photographers
- `data/titleholders.json` — pageant titleholders (with news sources)
- `data/grooming.json` — grooming tips
- `src/` — design (CSS), scripts and translations
- `build.py` — builds everything into `site/`
- `site/` — the finished website. Cloudflare publishes it automatically on every push to `main`.

## Update the site by hand
```
pip install -r requirements.txt
python3 build.py
git add -A && git commit -m "describe the change" && git push
```

## AI agent team
A weekly Claude scheduled task follows `agents/weekly-run.md` under the rules in `agents/RULES.md`.
Give it instructions in `notes/mentor.md`. See what it did in `notes/agent-log.md`.
Only Rohan marks listings as Checked or Featured.

## Deploys
Connected to Cloudflare Workers Builds on 2026-12-24: every push to `main` publishes `site/` to modelmap.lk.
