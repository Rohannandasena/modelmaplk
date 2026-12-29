# Processing listing requests (Gmail)

Requests arrive at modelmaplk@gmail.com from Web3Forms ("New listing request: Model Map LK"). Never reply to the notify+...@web3forms.com sender; it bounces.

1. Search Gmail: `subject:"listing request" -label:"Model Map/Done"`. Also look for replies from businesses that contain a logo or photo attachment.
2. For each new request, read the fields (business, type, city, phone, email, social, website). Research the business from its own website or social pages only.
3. Add or update the entry in `data/listings.json` following `agents/RULES.md`: `checked: false`, `featured: false`, no rank change, never add photos of people, never set `source: "personal"`. Strip tracking parameters (fbclid etc.) from URLs.
4. Logo: if the business sent a logo (attachment), save it to `src/img/logos/<slug>.<ext>` and link it on the listing. If not, leave it out.
5. Run `python3 build.py`, check the page, commit and push to `main`.
6. Email the business at the email address it gave (or the one on its own website). Use `ops/emails/page-live.html` (new listing) or `ops/emails/page-updated.html` (update). Fill every [bracket]. Always keep the "Your page:" link line so they can find their live page, and the "Help more models find you" line asking them to link the page from their Instagram bio or website. Keep the logo request paragraph only if no logo was received; remove it otherwise. Images in HTML email must be inline attachments, so use the text "M." mark instead of the remote logo image.
7. Create the email as a Gmail **draft** (Rohan sends it), then label the request thread `Model Map/Done`.
8. If no business email can be found, don't guess one: list it in the summary for Rohan.
