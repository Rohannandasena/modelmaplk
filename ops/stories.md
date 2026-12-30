# Writing Stories (weekly)

Stories are easy-to-read articles about Sri Lankan pageant history, winners and the modelling industry. They live in `content/stories/`. Follow `agents/RULES.md` (safety rules) at all times. Every fact needs a source you actually opened.

## 1. Pick the topic
Take the first unchecked topic in `ops/story-topics.md`. If it can't be sourced well (fewer than 3 solid sources), mark it `(skipped: reason)` and take the next one. Never repeat a published story.

## 2. Research
- Use Sri Lankan news first (Ada Derana, Daily Mirror, Sunday Times, Sunday Observer, Daily FT, The Morning, life.lk, The Island), then official pageant sites, then Wikipedia (say "according to Wikipedia" when it is the only source).
- Reuse what the site already has: `data/titleholders.json`, `content/guides/*winners-list.md`, `content/guides/sri-lanka-pageant-firsts.md`.
- Public, professional facts only. No private life, bodies, measurements, ages beyond what news states, rumours or controversy beyond a neutral one-line mention with its source.

## 3. Write (English) — `content/stories/<slug>.md`
Front matter:
```
---
title: Short, curious title (under 70 characters)
summary: Two lines that make people want to read on
description: Under 160 characters, includes the main search phrase
published: YYYY-MM-DD
updated: YYYY-MM-DD
people: titleholder-slug, titleholder-slug   (2–4 people from data/titleholders.json; their photos make the cover)
facts: Label=Value | Label=Value | Label=Value | Label=Value   (4 quick facts)
draft: true
---
```
Body, 700–1,100 words:
- Open with 2–3 sentences that hook: a surprising fact, a moment, a question.
- 4–6 `##` sections with plain, question-like headings. 3–4 short sentences per paragraph.
- One "did you know" box: a line starting `> **Did you know?**`.
- A timeline where it fits: a list where every item starts with a bold year, e.g. `- **1955** Maureen Hingert ...`.
- Link people to `/titleholders/<slug>/` and lists to `/guides/<slug>/`.
- End with `## Sources` (linked list) and nothing after it.
- Plain English for 16–25 year-olds. No "In conclusion", no hype words, no emojis, no invented quotes.

## 4. Translate
Write `content/stories/si/<slug>.md` and `content/stories/ta/<slug>.md` (body only, no front matter), natural Sinhala and Tamil. Keep names, pageant titles and words like casting, runway, portfolio in English. Add the title, summary and each fact label and value to `data/i18n_content.json` as `{"English text": {"si": "...", "ta": "..."}}`.

## 5. Build, check, publish as a draft
- `python3 build.py` must pass. The draft is built at `/drafts/<slug>/` with noindex. It isn't linked anywhere or in the sitemap.
- Check `site/drafts/<slug>/index.html` renders (title, facts, timeline, sources).
- Commit and push to `main`. Tick the topic in `ops/story-topics.md` with the date.
- Report: story title, the preview link `https://modelmap.lk/drafts/<slug>/`, the people pictured, and any person who needs a photo (no photo in data). Never add photos yourself.

## 5b. Facebook post kit (every story)
The full story lives on the site; Facebook gets a short post that links to it.
- Make the post images: `node tools/fb_post.js <slug> si` and `node tools/fb_post.js <slug>` (English). They are saved to `src/img/fb/<slug>-si.jpg` and `src/img/fb/<slug>.jpg` and go live at `https://modelmap.lk/img/fb/...` after the push.
- Write `ops/facebook/<slug>.md` with two ready-to-paste captions:
  - **Sinhala** (main post): a 1-line hook, 2–3 short lines with the most interesting facts, then `සම්පූර්ණ කතාව 👇` and the link `https://modelmap.lk/stories/<slug>/`.
  - **English** (for English groups/comments): same shape, shorter.
  - Up to 3 hashtags at the end, e.g. `#ModelMapLK #MissSriLanka #SriLanka`. No "I made/we made" wording, no clickbait, nothing a source doesn't support.
- Check the images look right (title not cut, faces visible) before pushing.

## 6. Publishing (only when Rohan says "publish")
Set `draft: false`, set `published`/`updated` to today, build, push. The story then appears at `/stories/<slug>/`, on the Stories page, on the Guides page and in the sitemap. Delete `src/img/og/stories-<slug>.jpg` first if the people changed, so the share image rebuilds.
Then queue the Facebook post: create `ops/facebook/queue/<YYYY-MM-DD>-<slug>.json` with
`{"message": "<the Sinhala caption from ops/facebook/<slug>.md>", "image": "https://modelmap.lk/img/fb/<slug>-si.jpg", "link": "https://modelmap.lk/stories/<slug>/"}`
and push it in the same commit. The GitHub Action `.github/workflows/facebook.yml` waits for the site to deploy, posts it to the Model Map LK Page and moves the file to `ops/facebook/posted/`. Rohan does not post anything by hand.
Other Facebook posts (new castings, new titleholders) use the same queue: one JSON file per post, Sinhala first, always with a modelmap.lk link.
