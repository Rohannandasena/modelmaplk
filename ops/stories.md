# Writing Stories (3 a week, fully automatic)

Stories are easy, gripping reads about Sri Lankan pageant history, winners and the modelling industry. They live in `content/stories/`. Each one goes live on modelmap.lk and posts itself to the Model Map LK Facebook Page. Follow `agents/RULES.md` at all times. Every fact needs a source you actually opened.

## 1. Pick the topic
Take the first unchecked topic in `ops/story-topics.md`. If it can't be sourced well (fewer than 3 solid sources), mark it `(skipped: reason)` and take the next one. Never repeat a published story. If fewer than 6 topics are left, add 6 new ones at the bottom (winners, firsts, comebacks, "where are they now" using only public news, history of a title, fashion week moments).

## 2. Research
Use Sri Lankan news first (Ada Derana, Daily Mirror, Sunday Times, Sunday Observer, Daily FT, The Morning, life.lk, The Island), then official pageant sites, then Wikipedia (say "according to Wikipedia" when it is the only source). Reuse what the site already has: `data/titleholders.json`, `content/guides/*winners-list.md`, `content/guides/sri-lanka-pageant-firsts.md`. Public, professional facts only. No private life, bodies, measurements, rumours or gossip.

## 3. How it must sound
Write like a person telling a friend something surprising. Simple words, short sentences.
- Open with a moment, a surprising fact or a question. Never open with "In the world of" or a definition.
- One idea per paragraph, 2 to 4 sentences.
- No long dashes at all (the build refuses them). Use a full stop or a comma.
- No AI phrases: "delve", "tapestry", "testament to", "in conclusion", "it's worth noting", "journey" (unless literal), "iconic", "game changer", "unveil", "elevate", "navigate the world of".
- No emojis in the story itself. No invented quotes. No hype words.
- Headings are short and curious, like a question someone would ask.
- End the story with a line that makes people want more: what could happen next, a record still waiting to be broken, or a link to the next thing to read.

## 4. Write (English) in `content/stories/<slug>.md`
```
---
title: Short, curious title, under 70 characters
summary: One or two lines that make people want to read on
description: Under 160 characters, includes the main search phrase
published: YYYY-MM-DD
updated: YYYY-MM-DD
people: titleholder-slug, titleholder-slug   (2 to 4 people from data/titleholders.json with photos)
facts: Label=Value | Label=Value | Label=Value | Label=Value
draft: false
---
```
Body 600 to 1,000 words: the hook, 4 to 6 `##` sections, one `> **Did you know?** ...` box, a timeline where it fits (a list where every item starts with a bold year, e.g. `- **1955** Maureen Hingert ...`), links to `/titleholders/<slug>/` and `/guides/<slug>/`, then `## Sources` as the last section.

## 5. Translate
Write `content/stories/si/<slug>.md` and `content/stories/ta/<slug>.md` (body only), natural Sinhala and Tamil, same rules (no long dashes). Keep names, pageant titles and words like casting, runway, portfolio in English. Add the title, summary and every fact label and value to `data/i18n_content.json`.

## 6. Facebook post
- Images: `node tools/fb_post.js <slug> si` and `node tools/fb_post.js <slug>`. Look at both: title not cut, faces visible.
- Write `ops/facebook/<slug>.md` with a Sinhala caption and an English caption. Caption rules:
  - Line 1: a hook that stops the scroll (a surprising number, a record, a "nobody expected" moment).
  - 2 or 3 short lines that tease the story but DON'T give the ending or the answer away.
  - Last line: a curious question or cliffhanger, then `සම්පූර්ණ කතාව කියවන්න 👇` (Sinhala) or `Read the full story 👇` (English) and the link `https://modelmap.lk/stories/<slug>/`.
  - 2 or 3 emojis at most, up to 3 hashtags. No long dashes, no "I/we made", no clickbait that the story doesn't deliver.
- Queue it: `ops/facebook/queue/<YYYY-MM-DD>-<slug>.json` with `{"message": "<Sinhala caption>", "image": "https://modelmap.lk/img/fb/<slug>-si.jpg", "link": "https://modelmap.lk/stories/<slug>/"}`. The GitHub Action posts it to the Page after the site deploys and moves it to `ops/facebook/posted/`.

## 7. Build and ship
`python3 build.py` must pass (it rejects long dashes). Check `site/stories/<slug>/index.html`. Tick the topic in `ops/story-topics.md` with the date. Commit everything (story, translations, images, caption, queue file) in one commit and push to `main`.

## 8. Report to Rohan
One short message: the story title and link, the Facebook caption, the sources, and anyone in it who still needs a photo. Never add photos of people yourself.

## Taking a story down
If Rohan asks to remove one: set `draft: true` (it moves to `/drafts/<slug>/`, hidden from Google) and push. The Facebook post has to be deleted on Facebook.
