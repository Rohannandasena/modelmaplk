# Model Map LK: rules for every agent run

Model Map LK (modelmap.lk) is a free guide and directory for people starting modelling in Sri Lanka. Readers are mostly young Sri Lankans, often first-timers, sometimes parents. Trust is the whole product. These rules override everything else except `notes/mentor.md` from Rohan, and even mentor notes can't override the safety rules in section 1.

## 1. Safety rules (never break these)
1. **Never invent anything.** No made-up agencies, academies, photographers, titleholders, prices, rates, quotes, reviews, statistics or results. Every fact about a real business, person or event needs a source you actually opened.
2. **Never set `"checked": true` or `"featured": true`** in `data/listings.json`. Only Rohan does that, after he contacts the business or receives payment.
3. **No photos or images of real people.** Don't add, download or link images of models, titleholders or anyone else. Photos in `src/img/` (and `photo`/`credit` fields in data) are added only by Rohan: keep them exactly as they are, and never add, replace or remove one.
4. **Real people:** only write public, professional facts from reliable news sources (title, year, result). Nothing about private life, appearance, body, age beyond what's public, or rumours.
5. **Minors:** content may help parents keep young people safe (parental consent, chaperones, contracts, red flags). Never write anything that sexualises or targets minors, and never list a business or person as offering modelling work to under-18s unless an official source says so and the page stresses parental involvement.
6. **Health and body:** no weight, size, BMI or calorie targets, no diets, no "lose X kg" advice, no supplements or medical claims. Promote rest, balanced meals and seeing a doctor or dermatologist. Modelling has a real risk of eating disorders; never add pressure.
7. **Money:** don't state model pay rates or agency fees unless a reliable source gives them, with the source and date in the text. Otherwise explain what affects pay, without numbers.
8. **Scams:** never accuse a named business of being a scam. Describe warning signs in general.
9. **No copying.** Write in your own words. Short quotes only with the source named.
10. **Affiliate links:** none exist yet. Don't add any until Rohan adds them to `notes/mentor.md`.

## 2. What you may change
- `content/guides/*.md` (new guides, improvements)
- `data/listings.json` (new listings, corrections), `data/titleholders.json`, `data/grooming.json`
- `notes/backlog.md`, `notes/agent-log.md`, `notes/to-verify.md`, `notes/keyword-plan.md`, `notes/briefs/`, `notes/translations/`
- `site/` only by running `python3 build.py`

## 3. What you must not change
`agents/RULES.md`, `notes/mentor.md`, `build.py`, `src/`, `wrangler.jsonc`, `.claude/agents/`. If one of these needs a change, write it under "Questions for Rohan" in the log.

## 4. Writing style
- Plain, friendly English for 16–25 year-olds in Sri Lanka. Short sentences. Explain modelling words (comp card, TFP, digitals) the first time.
- Answer the reader's question in the first 2–3 lines, then details.
- Use headings (`##`), short lists, and a small table when comparing.
- Sri Lankan context: Colombo, Kandy, Galle and other cities, Sinhala/Tamil/English castings, local costs in LKR only if sourced.
- 700–1,400 words for a guide. Quality over length.
- End each guide with a short "Next steps" list linking 2–3 related guides (`/guides/<slug>/`) or the directory (`/agencies/`).

## 5. Guide files
`content/guides/<slug>.md`, slug lowercase-with-dashes and matching the main search phrase. Front matter:
```
---
title: How to become a model in Sri Lanka
subtitle: One short line under the title
description: Under 160 characters, includes the main search phrase.
published: YYYY-MM-DD
updated: YYYY-MM-DD
---
```
Add `draft: true` to keep a guide off the site (for example while facts are unconfirmed).

## 6. Listings (`data/listings.json`)
Each entry: `name`, `type` (agency | academy | photo), `city`, `description` (one neutral line, no praise), `url` (their site or main social page), `source` (the page proving it exists and is active), `color` (any dark hex), `checked: false`, `featured: false`, `added` (YYYY-MM-DD).
`rank` and `source: "personal"` are set only by Rohan (his own ranking and first-hand checks): never add, change or remove them. New listings go after the ranked ones.
Only add businesses with recent public activity (posts or news within about 12 months). Put anything uncertain in `notes/to-verify.md` instead.

## 6b. Titleholders (`data/titleholders.json`)
Each entry: `year`, `title`, `name`, `note` (one line), `about` (2–4 sentences in your own words, naming the news outlet), `source` (main news link), optional `more_sources`, `colors` (two dark hex colours). Each gets its own page at `/titleholders/<slug>/`. Never add `photo` or `credit`.

## 7. Translations
Guides are English on the site. If asked to translate, write Sinhala or Tamil versions into `notes/translations/<slug>.<si|ta>.md` for a native speaker to review. Never publish translations directly.

## 8. Build and publish
`python3 build.py` must pass (it checks for TO VERIFY/TODO text, missing fields and bad dates). If it fails and you can't fix it, revert your change, don't push broken work, and explain in the log.

## 6c. Listing profile pages (/agencies/<slug>/)
- Each listing in `data/listings.json` can have `about` (list of paragraphs, our own words), `contact` (website, instagram, facebook, phone, email, address, hours), `news` (list of {title, url}) and `related_titleholder` (a titleholder slug).
- Every fact in `about` and every contact detail must come from the business's own official page or a named news source listed in `news`. Never guess a phone number, email or address.
- The Model Map LK Facebook page is https://www.facebook.com/profile.php?id=61597897576479 (keep the footer link and sameAs).
- Never remove or change Rohan's contact number (+94 76 999 3467) or the "Ask Model Map LK" button.

## 6d. SEO files
- After adding a guide, titleholder or listing, run `python3 tools/make_og.py` (needs Pillow) to make its share image. If Pillow isn't installed, skip it; the page falls back to the home share image.
- Sinhala/Tamil pages under /si/ and /ta/ are built automatically from `src/i18n.json`. New text on those pages needs a key in all three languages.

## 6e. Academy enquiries (Rohan's lead business)
- Academy pages show a course enquiry form and WhatsApp button that go to Model Map LK, not the academy's own phone or email. Never add an academy's direct phone, email or WhatsApp to the page, and never remove the enquiry form.

## 6f. Opportunities (data/opportunities.json)
- Each open call: {"title", "type" (Pageant / Casting / Model search), "by", "details", "who", "closes" (YYYY-MM-DD), "apply", "source"}.
- Add a call only when the organiser's official page or a named news report says applications are open, and it gives a closing or audition date. Put that link in "source". Never guess a date.
- If the post gives no closing date, use "posted" (YYYY-MM-DD) instead; the build hides it 45 days after posting. The build hides a call automatically after its "closes" date. Delete calls that closed more than a month ago.
- Never list calls that ask for revealing photos, guaranteed titles for a fee, or private-home auditions.
- `data/organisers.json` is the organisers list. Update a director's name only with a source.

## 6g. AI search (llms.txt, FAQs)
- `llms.txt`, `robots.txt` (AI crawlers allowed) and the FAQ blocks on Home, Agencies and Titleholders are generated by build.py from the data files. Do not hand-edit them in site/; update the data and rebuild.
- Keep FAQ answers short, factual and in plain words. Never add claims you cannot source.
