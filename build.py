"""Builds the Model Map LK static site into ./site from ./content, ./data and ./src.

Run:  python3 build.py
Needs: pip install -r requirements.txt   (the "markdown" package)

The build stops with an error if a safety check fails (see check() below).
"""
import json, os, re, sys, html, shutil, datetime
from urllib.parse import quote

try:
    import markdown
except ImportError:
    sys.exit('Missing package: run  pip install -r requirements.txt')

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'site')
SITE = 'https://modelmap.lk'
KEY = '475ef4e5-21b8-43ec-869b-23df940b0650'   # Web3Forms public access key (safe to publish)
e = html.escape


def _thumbs(t):
    """In table cells, add a small photo next to any titleholder we have a photo for, and link the name."""
    import re as _r
    have = {c['slug']: c for c in globals().get('CROWNS', []) if c.get('photo')}
    if not have:
        return t
    names = []
    for c in have.values():
        for n in [c['name']] + list(c.get('alt_names') or []):
            names.append((n, c))
    names.sort(key=lambda x: -len(x[0]))
    def pic(c):
        return (f'<img class="wth" src="/img/titleholders/th/{c["slug"]}.jpg" alt="{c["name"]}" '
                f'width="36" height="36" loading="lazy" decoding="async">')
    def cell(m):
        inner = m.group(2)
        if 'class="wth"' in inner:
            return m.group(0)
        lk = _r.search(r'<a href="/titleholders/([a-z0-9-]+)/">', inner)
        if lk and lk.group(1) in have:
            return m.group(1) + '<span class="wcell">' + pic(have[lk.group(1)]) + inner + '</span>' + m.group(3)
        if '<a ' in inner:
            return m.group(0)
        for n, c in names:
            if inner.startswith(n):
                return (m.group(1) + '<span class="wcell">' + pic(c) + f'<a href="/titleholders/{c["slug"]}/">{n}</a>' + inner[len(n):] + '</span>' + m.group(3))
        return m.group(0)
    return _r.sub(r'(<span class="tv">)(.*?)(</span></td>)', cell, t, flags=_r.S)

def _tables(html):
    """Wrap tables in a card and label each cell with its column, so phones can stack rows."""
    import re as _r
    def one(m):
        t = m.group(0)
        heads = [_r.sub(r'<[^>]+>', '', h).strip() for h in _r.findall(r'<th[^>]*>(.*?)</th>', t, _r.S)]
        def row(rm):
            i = [0]
            def cell(cm):
                lab = heads[i[0]] if i[0] < len(heads) else ''
                i[0] += 1
                return '<td data-l="' + lab.replace('"', '&quot;') + '" data-label="' + lab.replace('"', '&quot;') + '"' + cm.group(1) + '>'
            row = _r.sub(r'<td([^>]*)>', cell, rm.group(0))
            return _r.sub(r'(<td[^>]*>)(.*?)(</td>)', lambda m: m.group(1) + '<span class="tv">' + m.group(2) + '</span>' + m.group(3), row, flags=_r.S)
        t = _r.sub(r'<tr>.*?</tr>', row, t, flags=_r.S)
        t = _thumbs(t)
        kv = len(heads) == 2 and not any(heads)
        cls = ['t-kv' if kv else 't-stack'] + (['tw'] if any(h.lower() == 'winner' for h in heads) else [])
        return '<div class="tbl table-scroll"><table class="' + ' '.join(cls) + '">' + t[len('<table>'):] + '</div>'
    return _r.sub(r'<table>.*?</table>', one, html, flags=_r.S)

def rd(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def jl(p): return json.loads(rd(p))

T = jl('src/i18n.json')
LIST = jl('data/listings.json')
# Rohan's ranking first (rank 1, 2, ...), then everything else in file order
TYPE_ORDER = {'agency': 0, 'academy': 1, 'photo': 2, 'designer': 3}
LIST.sort(key=lambda d: (TYPE_ORDER.get(d['type'], 9), d.get('rank') or 9999))
for _d in LIST:
    _d.setdefault('slug', re.sub(r'[^a-z0-9]+', '-', _d['name'].lower()).strip('-'))
CROWNS = jl('data/titleholders.json')
for _c in CROWNS:
    _c.setdefault('slug', re.sub(r'[^a-z0-9]+', '-', _c.get('name', '').lower()).strip('-'))
GROOM = jl('data/grooming.json')
TYPE_EN = {'agency': 'Agency', 'academy': 'Academy', 'photo': 'Photographer', 'designer': 'Designer'}

# ---------- guides ----------
def load_guides():
    out = []
    d = os.path.join(ROOT, 'content/guides')
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md'):
            continue
        raw = open(os.path.join(d, f), encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
        if not m:
            sys.exit(f'content/guides/{f}: missing front matter block')
        meta = {}
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
        meta['slug'] = f[:-3]
        meta['md'] = m.group(2)
        meta['html'] = _tables(markdown.markdown(m.group(2), extensions=['tables', 'sane_lists']))
        for _l in ('si', 'ta'):
            _p = os.path.join(d, _l, f)
            if os.path.exists(_p):
                meta['html_' + _l] = _tables(markdown.markdown(open(_p, encoding='utf-8').read(), extensions=['tables', 'sane_lists']))
        if meta.get('draft', '').lower() == 'true':
            continue
        out.append(meta)
    out.sort(key=lambda g: g.get('published', ''), reverse=True)
    return out

GUIDES = load_guides()

def load_stories():
    out = []
    d = os.path.join(ROOT, 'content/stories')
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md'):
            continue
        raw = open(os.path.join(d, f), encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
        if not m:
            sys.exit(f'content/stories/{f}: missing front matter block')
        meta = {}
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
        for k in ('title', 'summary', 'description', 'published', 'updated'):
            if not meta.get(k):
                sys.exit(f'content/stories/{f}: missing {k}')
        meta['slug'] = f[:-3]
        meta['draft'] = meta.get('draft', '').lower() == 'true'
        meta['people'] = [p.strip() for p in meta.get('people', '').split(',') if p.strip()]
        meta['facts'] = [tuple(x.split('=', 1)) for x in meta.get('facts', '').split(' | ') if '=' in x]
        meta['md'] = m.group(2)
        _bad = [ch for ch in ('\u2014', '\u2013') if ch in raw]
        if _bad:
            sys.exit(f'content/stories/{f}: remove long dashes ({" ".join(_bad)}). Stories must read like a person wrote them: use a full stop or a comma instead.')
        meta['html'] = _story_html(m.group(2))
        for _l in ('si', 'ta'):
            _p = os.path.join(d, _l, f)
            if os.path.exists(_p):
                _t = open(_p, encoding='utf-8').read()
                if '\u2014' in _t or '\u2013' in _t:
                    sys.exit(f'content/stories/{_l}/{f}: remove long dashes. Use a full stop or a comma instead.')
                meta['html_' + _l] = _story_html(_t)
        out.append(meta)
    out.sort(key=lambda x: x['published'], reverse=True)
    return out

def _story_html(md):
    h = _tables(markdown.markdown(md, extensions=['tables', 'sane_lists']))
    def tl(m):
        items = re.findall(r'<li>(.*?)</li>', m.group(1), re.S)
        if items and all(re.match(r'<strong>[^<]*\d{4}[^<]*</strong>', i.strip()) for i in items):
            li = ''.join('<li>' + re.sub(r'^\s*<strong>([^<]*)</strong>\s*[:\u2013\u2014-]?\s*', r'<span class="tly">\1</span><span class="tlt">', i.strip(), count=1) + '</span></li>' for i in items)
            return '<ol class="sttl">' + li + '</ol>'
        return m.group(0)
    h = re.sub(r'<ul>(.*?)</ul>', tl, h, flags=re.S)
    h = h.replace('<blockquote>', '<aside class="dyk">').replace('</blockquote>', '</aside>')
    return h

STORIES = load_stories()
LIVE_STORIES = [x for x in STORIES if not x['draft']]

# ---------- safety checks ----------
def check():
    errs = []
    date_re = re.compile(r'^\d{4}-\d{2}-\d{2}$')
    for g in GUIDES:
        for k in ('title', 'subtitle', 'description', 'published', 'updated'):
            if not g.get(k):
                errs.append(f'guide {g["slug"]}: missing "{k}"')
        for k in ('published', 'updated'):
            if g.get(k) and not date_re.match(g[k]):
                errs.append(f'guide {g["slug"]}: {k} must be YYYY-MM-DD')
        if not re.match(r'^[a-z0-9-]+$', g['slug']):
            errs.append(f'guide {g["slug"]}: file name must be lowercase-with-dashes')
        if re.search(r'TO VERIFY|TODO|\[citation needed\]|lorem ipsum', g['md'], re.I):
            errs.append(f'guide {g["slug"]}: contains TO VERIFY / TODO text. Fix it or mark the guide "draft: true"')
        if len(g.get('description', '')) > 170:
            errs.append(f'guide {g["slug"]}: description over 170 characters')
    for i, d in enumerate(LIST):
        for k in ('name', 'type', 'city', 'description', 'source'):
            if not d.get(k):
                errs.append(f'listings.json #{i} ({d.get("name")}): missing "{k}"')
        if d.get('type') not in TYPE_EN:
            errs.append(f'listings.json #{i}: type must be agency, academy, photo or designer')
        if d.get('source') == 'personal' and not d.get('checked'):
            errs.append(f'listings.json #{i}: source "personal" is only for listings Rohan has checked himself')
        if d.get('source') and d['source'] != 'personal' and not d['source'].startswith('https://'):
            errs.append(f'listings.json #{i}: source must be an https:// link')
    names = [d['name'].lower() for d in LIST]
    for n in set(names):
        if names.count(n) > 1:
            errs.append(f'listings.json: duplicate listing "{n}"')
    for i, c in enumerate(CROWNS):
        for k in ('year', 'title', 'name', 'source', 'about'):
            if not c.get(k):
                errs.append(f'titleholders.json #{i}: missing "{k}"')
    if errs:
        print('BUILD STOPPED. Fix these first:')
        for x in errs:
            print(' -', x)
        sys.exit(1)

check()

# ---------- helpers ----------
def ini(n):
    w = n.split()
    if w and w[0].lower() in ('sample', 'the'):
        w = w[1:]
    return ''.join(x[0] for x in w[:2]).upper()

def og_image(path):
    key = path.strip('/').replace('/', '-') or 'home'
    if os.path.exists(os.path.join('src', 'img', 'og', key + '.jpg')):
        return f'{SITE}/img/og/{key}.jpg'
    return f'{SITE}/img/og/home.jpg'

CRUMB = {'agencies': 'Directory', 'titleholders': 'Titleholders', 'guides': 'Guides', 'grooming': 'Grooming', 'stories': 'Stories', 'fashion-shows': 'Fashion shows'}
def breadcrumbs(path, title):
    parts = [p for p in path.strip('/').split('/') if p]
    if len(parts) != 2 or parts[0] not in CRUMB: return None
    name = re.split(r':| \| |, ', title)[0]
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": CRUMB[parts[0]], "item": f"{SITE}/{parts[0]}/"},
        {"@type": "ListItem", "position": 3, "name": name, "item": SITE + path}]}

def head(path, title, desc, ld=None):
    bc = breadcrumbs(path, title)
    if bc:
        _items = (ld.get('@graph') if ld and '@graph' in ld else ([{k: v for k, v in ld.items() if k != "@context"}] if ld else []))
        ld = {"@context": "https://schema.org", "@graph": list(_items) + [bc]}
    url = SITE + path
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' if ld else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#0E0C0B">
<link rel="icon" href="/img/brand/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/img/brand/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="/img/brand/apple-touch-icon.png">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Model Map LK">
<meta property="og:locale" content="en_LK">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image(path)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(title)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og_image(path)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600&family=DM+Sans:wght@400;500;700&family=Noto+Sans+Sinhala:wght@400;600;700&family=Noto+Sans+Tamil:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
{ldj}</head>
<body>
'''

NAV = [('/agencies/', 'n1', 'Agencies'), ('/opportunities/', 'n5', 'Opportunities'), ('/titleholders/', 'n2', 'Titleholders'), ('/grooming/', 'n3', 'Grooming'), ('/guides/', 'n4', 'Guides')]

TAB_ICONS = {
 '/opportunities/': '<path d="M4 8h16v11H4z"/><path d="M9 8V5h6v3M4 13h16"/><circle cx="18" cy="6" r="2.4" fill="currentColor" stroke="none"/>',
 '/': '<path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/>',
 '/agencies/': '<rect x="4" y="7" width="16" height="13" rx="2"/><path d="M9 7V5h6v2M4 12h16"/>',
 '/titleholders/': '<path d="M4 17l2-9 4 4 2-6 2 6 4-4 2 9z"/><path d="M5 20h14"/>',
 '/grooming/': '<path d="M12 3c3 4 6 7 6 11a6 6 0 0 1-12 0c0-4 3-7 6-11z"/>',
 '/guides/': '<path d="M5 4h9a4 4 0 0 1 4 4v12H9a4 4 0 0 1-4-4z"/><path d="M9 9h5M9 13h5"/>',
}

CHANNEL = 'https://whatsapp.com/channel/0029VbAAZJHIiRomJcusM60b'
FACEBOOK = 'https://www.facebook.com/profile.php?id=61597897576479'
BELL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M10 20.5a2 2 0 0 0 4 0" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
def tabs(path):
    SHORT = {'/opportunities/': ('tb5', 'Calls'), '/titleholders/': ('tb2', 'Titles')}
    items = [('/', 'home', 'Home')] + [(h, *SHORT.get(h, (k, v))) for h, k, v in NAV]
    out = ''
    for h, k, v in items:
        cur = (path == '/') if h == '/' else (path.startswith(h) or (h == '/guides/' and path.startswith(('/stories/', '/drafts/', '/fashion-shows/'))))
        out += (f'<a href="{h}"{" aria-current=page" if cur else ""}><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">{TAB_ICONS[h]}</svg>'
                f'<span data-t="{k}">{v}</span></a>')
    return out

def header(path):
    links = ''.join(f'<a href="{h}" data-t="{k}"{" aria-current=page" if path.startswith(h) or (h == '/guides/' and path.startswith(('/stories/', '/drafts/', '/fashion-shows/'))) else ""}>{v}</a>' for h, k, v in NAV)
    return f'''<header class="band" style="padding-block:10px">
<div class="wrap bar">
 <a class="logo" href="/" aria-label="Model Map LK home">Model Map<i>.</i></a>
 <nav>{links}</nav>
 <div class="langs" role="group" aria-label="Language">
  <button id="l-en" data-l="en" aria-pressed="true">EN</button>
  <button id="l-si" data-l="si" aria-pressed="false">සිං</button>
  <button id="l-ta" data-l="ta" aria-pressed="false">தமி</button>
 </div>
 <a class="btn pill cta" href="/agencies/#list"><span data-t="lb">List your agency</span><span class="arr" aria-hidden="true">↗</span></a>
</div>
</header>
<nav class="tabbar" aria-label="Sections">{tabs(path)}</nav>
<aside class="chpop" id="chpop" role="dialog" aria-label="WhatsApp channel" hidden>
 <span class="chlogo" aria-hidden="true">M<i>.</i></span>
 <div class="chtx"><small class="chbrand" data-t="pbr">From Model Map LK</small><b data-t="ph">Our official WhatsApp channel</b><span data-t="pp">New castings and pageant calls from this site. Opens in WhatsApp, and your number stays private.</span></div>
 <a class="btn pill chbtn" id="chgo" href="{CHANNEL}" target="_blank" rel="noopener" aria-label="Follow Model Map LK on WhatsApp">{WA_SVG}<span data-t="chb">Follow</span></a>
 <button class="chx" id="chx" type="button" aria-label="Close">×</button>
</aside>
'''

PHONE_DISPLAY = '+94 76 999 3467'
PHONE_TEL = '+94769993467'
WA = 'https://wa.me/94769993467'
WA_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 18.2c-1.6 0-3.1-.4-4.4-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1-.7-.3-1.4-.7-2-1.3-.5-.5-1-1.1-1.3-1.7-.1-.2 0-.4.1-.5l.4-.4.3-.5v-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.6.6-.9 1.4-.9 2.2.1 1 .5 2 1.1 2.8 1.1 1.6 2.5 2.9 4.2 3.7.5.2 1 .4 1.4.5.5.2 1.1.2 1.6.1.6-.1 1.1-.5 1.4-1 .2-.4.2-.8.1-1.2l-.4-.3z"/></svg>'
TEL_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/></svg>'

def contact_row(extra=''):
    return (f'<div class="contact {extra}"><span class="ctl" data-t="ctl">Questions? Contact us</span>'
            f'<a class="cpill wa" href="{WA}" target="_blank" rel="noopener">{WA_SVG}<span>WhatsApp</span></a>'
            f'<a class="cpill" href="tel:{PHONE_TEL}">{TEL_SVG}<span>{PHONE_DISPLAY}</span></a></div>')

CH_BANNER = (f'<section class="band chband"><div class="wrap"><div class="chcard">'
             f'<span class="chico">{BELL}</span>'
             f'<div class="chtx"><h2 data-t="chh">Get new castings on WhatsApp</h2><p data-t="chp">Free updates. Your number stays private.</p></div>'
             f'<a class="btn pill chbtn" href="{CHANNEL}" target="_blank" rel="noopener">{WA_SVG}<span data-t="chb">Follow on WhatsApp</span></a>'
             f'</div></div></section>')
FOOT = f'''<footer class="foot">
<div class="band"><div class="wrap fgrid">
 <div class="fbrand">
  <a class="logo" href="/" aria-label="Model Map LK home">Model Map<i>.</i></a>
  <p class="fbig" data-t="fbig">Your first step into modelling, mapped.</p>
  <a class="btn pill cta" href="/agencies/#list"><span data-t="lb">List your agency</span><span class="arr" aria-hidden="true">↗</span></a>
 </div>
 <div class="fcol"><b data-t="explore">Explore</b>
  <a href="/agencies/" data-t="n1">Agencies</a><a href="/titleholders/" data-t="n2">Titleholders</a><a href="/grooming/" data-t="n3">Grooming</a><a href="/guides/" data-t="n4">Guides</a><a href="/stories/" data-t="n6">Stories</a><a href="/fashion-shows/" data-t="fsy2">Fashion shows</a><a href="/opportunities/" data-t="n5">Opportunities</a><a href="/about/" data-t="abt">About</a>
 </div>
 <div class="fcol"><b data-t="cth">Contact</b>
  <a href="{WA}" target="_blank" rel="noopener">WhatsApp</a><a href="{CHANNEL}" target="_blank" rel="noopener" data-t="chf">WhatsApp channel</a><a href="{FACEBOOK}" target="_blank" rel="noopener me">Facebook</a><a href="tel:{PHONE_TEL}">{PHONE_DISPLAY}</a><a href="/agencies/#list" data-t="lb">List your business</a>
 </div>
 <div class="fcol"><b data-t="n4">Guides</b>
  <a href="/guides/how-to-become-a-model-in-sri-lanka/">How to become a model</a><a href="/guides/modelling-scams-sri-lanka/">Spot a modelling scam</a><a href="/guides/how-to-make-a-comp-card/">Make a comp card</a>
 </div>
</div></div>
<div class="wordmark" aria-hidden="true">Model Map <i>LK</i></div>
<div class="band fbase"><div class="wrap">
 <span>© 2026 Model Map LK · <span data-t="rights">All rights reserved.</span></span>
 <span data-t="f1">A free guide for new models in Sri Lanka. Not a modelling agency.</span>
</div></div>
</footer>
<script src="/assets/site.js"></script>
</body>
</html>
'''

def page(path, title, desc, body, ld=None):
    if len(title) > 62 and title.endswith(' | Model Map LK'):
        title = title[:-len(' | Model Map LK')]
    return head(path, title, desc, ld) + header(path) + body + FOOT

PAGES = {}
_DIM = {}
def _dims(src):
    if src not in _DIM:
        f = os.path.join(ROOT, 'src', src.lstrip('/'))
        try:
            if src.endswith('.svg'): raise ValueError
            from PIL import Image
            with Image.open(f) as im: _DIM[src] = im.size
        except Exception:
            _DIM[src] = None
    return _DIM[src]
def _imgdims(html):
    def f(m):
        tag = m.group(0)
        if ' width=' in tag: return tag
        s = re.search(r'src="(/img/[^"]+)"', tag)
        d = _dims(s.group(1)) if s else None
        return tag[:-1].rstrip('/').rstrip() + f' width="{d[0]}" height="{d[1]}">' if d else tag
    html = re.sub(r'<img\b[^>]*>', f, html)
    return html
TXC = jl('data/i18n_content.json') if os.path.exists('data/i18n_content.json') else {}
_TXM = {}
for _en, _v in TXC.items():
    for _f in {html.escape(_en), html.escape(_en, quote=False), _en.replace('&', '&amp;')}:
        _TXM[_f] = _v
_SKIP = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<textarea\b.*?</textarea>|<select\b.*?</select>)', re.S)
_TN = re.compile(r'>(\s*)([^<>]*?[^\s<>][^<>]*?)(\s*)<')

def _tl(x, l):
    v = TXC.get(x) or TXC.get(x + '.') 
    return v[l] if v else x

_PATS = [
    (r'Who is (.+)\?', '{0} කවුද?', '{0} யார்?'),
    (r'How old is (.+)\?', '{0} ගේ වයස කීයද?', '{0} இன் வயது என்ன?'),
    (r'How tall is (.+)\?', '{0} ගේ උස කීයද?', '{0} எவ்வளவு உயரம்?'),
    (r'is (.+? \d{{4}})\.', '{0} යි.', '{0} ஆவார்.'),
    (r'Also written as (.+)', 'මෙලෙසද ලියනවා: {0}', 'இப்படியும் எழுதப்படும்: {0}'),
    (r'About (.+)', '{0} ගැන', '{0} பற்றி'),
    (r'Photo: (.+)', 'ඡායාරූපය: {0}', 'புகைப்படம்: {0}'),
    (r'Posted (\d+) days? ago', 'දින {0}කට පෙර පළ කළා', '{0} நாட்களுக்கு முன் பதிவிடப்பட்டது'),
    (r'Posted today', 'අද පළ කළා', 'இன்று பதிவிடப்பட்டது'),
    (r'(\d+) calls? open now', 'දැන් calls {0}ක් විවෘතයි', 'இப்போது {0} அழைப்புகள் திறந்துள்ளன'),
]
_PATS = [(re.compile(p.replace('{{', '{').replace('}}', '}') + '$'), a, b) for p, a, b in _PATS]
_NOTE = re.compile(r'(.+?) is (.+? \d{4})\. (.+)$')

_AGEQ = re.compile(r'(.+?) was (.+), according to (.+)\.$')
_HTQ = re.compile(r'(.+?) is (.+) tall, according to (.+)\.$')

def _tx_pat(t):
    m = _AGEQ.match(t)
    if m and (m.group(2) in TXC):
        n, a, o = m.groups()
        return {'si': f'{o} වාර්තා කළ පරිදි {n} ගේ වයස {_tl(a, "si")}.', 'ta': f'{o} தகவலின்படி {n} வயது {_tl(a, "ta")}.'}
    m = _HTQ.match(t)
    if m:
        n, h, o = m.groups()
        return {'si': f'{o} වාර්තා කළ පරිදි {n} ගේ උස {h}.', 'ta': f'{o} தகவலின்படி {n} உயரம் {h}.'}
    m = _NOTE.match(t)
    if m:
        n, ti, no = m.groups()
        return {'si': f'{n}, {ti} යි. {_tl(no, "si")}', 'ta': f'{n}, {ti} ஆவார். {_tl(no, "ta")}'}
    for p, a, b in _PATS:
        m = p.match(t)
        if m:
            return {'si': a.format(*m.groups()), 'ta': b.format(*m.groups())}
    return None

def _tx_part(part, lang):
    def rep(m):
        v = _TXM.get(m.group(2)) or _tx_pat(html.unescape(m.group(2)))
        if not v:
            return m.group(0)
        start = part.rfind('<', 0, m.start() + 1)
        tag = re.match(r'<\s*([a-zA-Z0-9]+)', part[start:])
        if tag and tag.group(1).lower() in ('title', 'option'):
            return m.group(0)
        si, ta = html.escape(v['si']), html.escape(v['ta'])
        if lang in ('si', 'ta'):
            shown = si if lang == 'si' else ta
            return f'>{m.group(1)}<span class="tx" data-en="{html.escape(html.unescape(m.group(2)))}" data-si="{si}" data-ta="{ta}">{shown}</span>{m.group(3)}<'
        return f'>{m.group(1)}<span class="tx" data-si="{si}" data-ta="{ta}">{m.group(2)}</span>{m.group(3)}<'
    return _TN.sub(rep, part)

def _translate(content, rel):
    if not _TXM or '<body' not in content:
        return content
    lang = rel.split('/')[0] if rel.split('/')[0] in ('si', 'ta') else 'en'
    i = content.index('<body')
    head, body = content[:i], content[i:]
    parts = _SKIP.split(body)
    body = ''.join(p if k % 2 else _tx_part(p, lang) for k, p in enumerate(parts))
    return head + body

def write(rel, content):
    if rel.endswith('.html'):
        content = _translate(content, rel)
        content = _imgdims(content)
        PAGES[rel] = content
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(content)

def tile_svg(a, b, i):
    shapes = [
     '<g fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"><ellipse cx="150" cy="120" rx="34" ry="42"/><path d="M84 260 Q150 170 216 260 L230 400 H70 Z"/></g><g fill="#fff" fill-opacity=".08"><ellipse cx="150" cy="120" rx="34" ry="42"/><path d="M84 260 Q150 170 216 260 L230 400 H70 Z"/></g>',
     '<g fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.5"><path d="M110 60 L190 60 L250 400 H50 Z"/><line x1="150" y1="60" x2="150" y2="400" stroke-dasharray="6 10"/><path d="M60 110 L150 70 L240 110 L150 150 Z"/></g>',
     '<g fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.5"><rect x="70" y="140" width="160" height="110" rx="10"/><circle cx="150" cy="195" r="36"/><circle cx="150" cy="195" r="20"/><rect x="110" y="124" width="44" height="16" rx="3"/></g><circle cx="150" cy="195" r="36" fill="#fff" fill-opacity=".07"/>']
    return f'<svg viewBox="0 0 300 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="tg{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><radialGradient id="tl{i}" cx=".7" cy=".2" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs><rect width="300" height="400" fill="url(#tg{i})"/><rect width="300" height="400" fill="url(#tl{i})"/>{shapes[i]}</svg>'

def tile_bg(k, a, b, i):
    p = f'/img/tiles/{k}.jpg'
    if os.path.exists(os.path.join(ROOT, 'src', p.lstrip('/'))):
        return f'<img class="tbg" src="{p}" alt="" loading="lazy" decoding="async"><span class="tshade" aria-hidden="true"></span>'
    return tile_svg(a, b, i)

def crown_card(c, i):
    if c.get('photo'):
        cred = f'<span class="cred">Photo: {e(c["credit"])}</span>' if c.get('credit') else ''
        return (f'<a class="crown ph" href="/titleholders/{c["slug"]}/"><div class="art">'
                f'<img src="{e(c["photo"])}" alt="{e(c["name"])}, {e(c["title"])}" loading="lazy" decoding="async">'
                f'<span class="yr">{e(str(c["year"]))}</span>'
                f'<span class="cap"><span class="t">{e(c["title"])}</span><span class="n">{e(c["name"])}</span></span></div>'
                f'<span class="r">{e(c.get("note", ""))}</span>{cred}<span class="s"><span data-t="more2">Read more</span> →</span></a>')
    a, b = (c.get('colors') or ['#3a3a3a', '#6a6a6a'])[:2]
    svg = f'<svg viewBox="0 0 200 250" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="cg{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><rect width="200" height="250" fill="url(#cg{i})"/><path d="M60 92 L74 62 L100 84 L126 62 L140 92 Z" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2"/><circle cx="74" cy="60" r="3" fill="#fff" fill-opacity=".7"/><circle cx="126" cy="60" r="3" fill="#fff" fill-opacity=".7"/><circle cx="100" cy="80" r="3" fill="#fff" fill-opacity=".7"/></svg>'
    return (f'<a class="crown" href="/titleholders/{c["slug"]}/"><div class="art">{svg}<span class="yr">{e(str(c["year"]))}</span>'
            f'<span class="ini">{e(ini(c["name"]))}</span></div><span class="t">{e(c["title"])}</span><span class="n">{e(c["name"])}</span>'
            f'<span class="r">{e(c.get("note", ""))}</span><span class="s"><span data-t="more2">Read more</span> →</span></a>')

def org_logo(d, cls=''):
    if d.get('logo'):
        return f'<div class="logoc lg {cls}" style="background:{e(d.get("logo_bg") or "#fff")}"><img src="{e(d["logo"])}" alt="{e(d["name"])} logo" loading="lazy"></div>'
    return f'<div class="logoc {cls}" style="background:{e(d.get("color") or "#333")}">{e(ini(d["name"]))}</div>'

def org_card(d):
    badges = ''
    if d.get('checked'): badges += '<span class="badge">✓ <span data-t="ok">Checked</span></span>'
    if d.get('featured'): badges += '<span class="badge sp" data-t="sp">Featured</span>'
    addr = (d.get('contact') or {}).get('address')
    pin = (f'<span class="pin"><svg viewBox="0 0 24 24" width="13" height="13"><path d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z" fill="currentColor"/><circle cx="12" cy="10" r="2.6" fill="var(--card,#1a1716)"/></svg><span data-t="onmap">On map</span></span>') if addr else ''
    has_c = '1' if any((d.get('contact') or {}).get(k) for k in ('phone', 'email', 'website', 'instagram')) else '0'
    return (f'<a class="org" href="/agencies/{d["slug"]}/" data-type="{d["type"]}" data-city="{e(d["city"])}" data-name="{e(d["name"].lower())}" data-desc="{e(d["description"].lower())}" data-checked="{"1" if d.get("checked") else "0"}" data-contact="{has_c}" data-rank="{d.get("rank") or 999}">'
            + org_logo(d) + f'<b>{e(d["name"])}</b>'
            f'<span><span data-t="{d["type"]}">{TYPE_EN[d["type"]]}</span> · {e(d["city"])}</span>'
            f'<span class="desc">{e(d["description"])}</span>{badges}{pin}<span class="more"><span data-t="viewp">View profile</span><i>→</i></span></a>')

STEP_LINK = [('/guides/how-to-become-a-model-in-sri-lanka/', 'become'), ('/guides/model-digitals-polaroids/', 'digital'),
             ('/guides/first-modelling-portfolio-tfp/', 'portfolio'), ('/guides/how-to-make-a-comp-card/', 'comp-card'),
             ('/agencies/', 'agency'), ('/guides/first-modelling-casting-tips/', 'casting')]
AGENCY_ART = ('agency', '#3d1424', '#8e1230', '<path d="M12 54V22l20-12 20 12v32" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 54V38h16v16M8 54h48" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><circle cx="32" cy="26" r="4" fill="none" stroke="#fff" stroke-width="2.2"/>')

ORBIT_POS = [(8, 24, 64, 0), (16, 66, 52, 1.2), (5, 80, 44, 2.1), (90, 24, 58, .6), (95, 58, 46, 1.8), (84, 76, 60, 2.6), (12, 46, 40, 3.1), (90, 90, 40, 3.6)]

def orbit():
    seen, logos = set(), []
    for d in LIST:
        if d.get('logo') and d['logo'] not in seen:
            seen.add(d['logo']); logos.append(d)
    out = ''
    for (x, y, s, dl), d in zip(ORBIT_POS, logos):
        out += (f'<span class="ob" style="left:{x}%;top:{y}%;width:{s}px;height:{s}px;animation-delay:-{dl}s;background:{e(d.get("logo_bg") or "#fff")}">'
                f'<img src="{e(d["logo"])}" alt="" loading="lazy"></span>')
    return f'<div class="orbit" aria-hidden="true">{out}</div>'

def steps_html():
    arts = {k: (a, b2, s) for k, a, b2, s in GART + [AGENCY_ART]}
    cards = ''
    for i, (a, c) in enumerate(T['en']['steps']):
        href, key = STEP_LINK[i]
        ca, cb, svg = arts[key]
        lk = 'opendir' if key == 'agency' else 'readg'
        lt = 'Open directory' if key == 'agency' else 'Read guide'
        cards += (f'<a class="scard sc2 hasimg" href="{href}" style="--a:{ca};--b:{cb}"><img class="simg" src="/img/covers/{STEP_COVER[i]}.jpg" alt="" loading="lazy">'
                  f'<svg class="sbg" viewBox="0 0 64 64" aria-hidden="true">{svg}</svg>'
                  f'<span class="stop"><span class="snum">{i + 1:02d}</span><span class="sico"><svg viewBox="0 0 64 64" aria-hidden="true">{svg}</svg></span></span>'
                  f'<b data-t="steps.{i}.0">{e(a)}</b><span class="sdesc" data-t="steps.{i}.1">{e(c)}</span>'
                  f'<span class="smore"><span data-t="{lk}">{lt}</span> <span aria-hidden="true">→</span></span></a>')
    cards = f'<div class="stepgrid sg2">{cards}</div>'
    x = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
    flags = ''.join(f'<li><span class="fx">{x}</span><span data-t="flags.{i}">{e(f)}</span></li>' for i, f in enumerate(T['en']['flags']))
    return f'''{cards}
 <div class="flagcard">
  <div class="fhead"><span class="fic" aria-hidden="true">!</span><div><h3 data-t="rh">Red flags: walk away</h3><p class="fsub" data-t="s2">{e(T["en"]["s2"])}</p></div></div>
  <ul class="flaglist">{flags}</ul>
 </div>'''

GART = [
 ('scam', '#5b0f22', '#b5304e', '<path d="M32 8l20 7v14c0 12-8.5 21-20 25-11.5-4-20-13-20-25V15z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/><path d="M32 22v14" stroke="#fff" stroke-width="3" stroke-linecap="round"/><circle cx="32" cy="43" r="2" fill="#fff"/>'),
 ('digital', '#14233a', '#3d6a9e', '<rect x="20" y="8" width="24" height="46" rx="5" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="32" cy="27" r="6" fill="none" stroke="#fff" stroke-width="2.4"/><path d="M26 44h12" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>'),
 ('portfolio', '#3a2a12', '#a8782f', '<rect x="14" y="16" width="28" height="34" rx="3" fill="none" stroke="#fff" stroke-width="2.4"/><rect x="22" y="10" width="28" height="34" rx="3" fill="rgb(255 255 255 / .12)" stroke="#fff" stroke-width="2.4"/><path d="M26 36l7-8 6 6 4-4 7 6" fill="none" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/>'),
 ('comp-card', '#12281d', '#2e7a55', '<rect x="10" y="14" width="44" height="36" rx="4" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="24" cy="28" r="5" fill="none" stroke="#fff" stroke-width="2.2"/><path d="M16 42c2-5 14-5 16 0M38 24h10M38 31h10M38 38h7" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>'),
 ('casting', '#2b1236', '#7d3f96', '<path d="M24 6h16l10 44H14z" fill="rgb(255 255 255 / .12)" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/><path d="M32 6v44" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 4"/><ellipse cx="32" cy="52" rx="20" ry="4" fill="none" stroke="#fff" stroke-width="2.2"/>'),
 ('become', '#1c1c1c', '#6a5a4a', '<path d="M32 56s16-15 16-28a16 16 0 0 0-32 0c0 13 16 28 16 28z" fill="none" stroke="#fff" stroke-width="2.4"/><circle cx="32" cy="28" r="6" fill="none" stroke="#fff" stroke-width="2.4"/>'),
]
GDEF = ('', '#3d1424', '#8e1230', '<path d="M32 10l5 13 14 1-11 9 4 14-12-8-12 8 4-14-11-9 14-1z" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/>')

COVER = {'pageant-firsts': 'firsts', 'mrs-sri-lanka-winners': 'winners-mrs', 'miss-sri-lanka-winners': 'winners-miss-universe', 'miss-world-sri-lanka-winners': 'winners-miss-world', 'mr-sri-lanka-winners': 'winners-mr', 'male-modelling': 'male', 'scam': 'scam', 'digital': 'digitals', 'portfolio': 'portfolio', 'comp-card': 'comp-card', 'casting': 'casting', 'become': 'become'}
STEP_COVER = ['types', 'digitals', 'portfolio', 'comp-card', 'agencies', 'casting']

def gcover(g):
    for k, v in COVER.items():
        if k in g['slug']:
            return f'/img/covers/{v}.jpg'
    return ''

def gart(g, i):
    for key, a, b2, svg in GART:
        if key in g['slug']:
            return a, b2, svg
    pal = [('#3d1424', '#8e1230'), ('#14233a', '#3d6a9e'), ('#12281d', '#2e7a55'), ('#3a2a12', '#a8782f')][i % 4]
    return pal[0], pal[1], GDEF[3]

def readmins(g):
    return max(2, round(len(re.findall(r'\w+', g['md'])) / 200 + 0.4))

def acover(g):
    a, b2, svg = gart(g, GUIDES.index(g))
    cv = gcover(g)
    img = f'<img class="gvimg" src="{cv}" alt="">' if cv else ''
    return (f'<div class="acover{" hasimg" if cv else ""}" style="--a:{a};--b:{b2}">{img}<svg class="gvbg" viewBox="0 0 64 64" aria-hidden="true">{svg}</svg>'
            f'<svg class="gvico" viewBox="0 0 64 64" aria-hidden="true">{svg}</svg>'
            f'<span class="gvtag" data-t="gtag">Guide</span><span class="gvtime">{readmins(g)} <span data-t="minread">min read</span></span></div>')

def glist(gs, feature=True):
    out = []
    for i, g in enumerate(gs):
        a, b2, svg = gart(g, i)
        big = ' gvbig' if feature and i == 0 and len(gs) > 2 else ''
        cv = gcover(g)
        img = f'<img class="gvimg" src="{cv}" alt="" loading="lazy">' if cv else ''
        out.append(f'<a class="gv{big}" href="/guides/{g["slug"]}/"><div class="gvart{" hasimg" if cv else ""}" style="--a:{a};--b:{b2}">{img}'
                   f'<svg class="gvico" viewBox="0 0 64 64" aria-hidden="true">{svg}</svg><svg class="gvbg" viewBox="0 0 64 64" aria-hidden="true">{svg}</svg>'
                   f'<span class="gvtag" data-t="gtag">Guide</span><span class="gvtime">{readmins(g)} <span data-t="minread">min read</span></span></div>'
                   f'<div class="gvbody"><span class="gvmeta"><span data-t="gtag">Guide</span> · {readmins(g)} <span data-t="minread">min read</span></span><b>{e(g["title"])}</b><span class="gvsub">{e(g["subtitle"])}</span>'
                   f'<span class="gvmore"><span data-t="readg">Read guide</span><span class="gvarr" aria-hidden="true">→</span></span></div></a>')
    return '<div class="gvgrid">' + ''.join(out) + '</div>'

def crowns_html():
    return ''.join(crown_card(c, i) for i, c in enumerate(CROWNS))

def is_men(c):
    t = c['title'].lower()
    return t.startswith(('mr.', 'mr ', 'mister', 'man ', 'manhunt')) and not t.startswith(('mrs', 'miss'))

def th_groups():
    out = '<div class="thtabs" role="tablist"><button role="tab" aria-selected="true" data-g="women" data-t="thw">Miss &amp; Mrs</button><button role="tab" aria-selected="false" data-g="men" data-t="thm">Mr &amp; Mister</button></div>'
    for g, men in (('women', False), ('men', True)):
        items = [c for c in CROWNS if is_men(c) == men]
        years = sorted({str(c['year']) for c in items}, reverse=True)
        out += f'<div class="thgroup" data-g="{g}"' + (' hidden' if men else '') + '>'
        for y in years:
            row = [c for c in items if str(c['year']) == y]
            out += (f'<section class="thyear"><div class="thyh"><h2>{y}</h2><span class="dgcount">{len(row)}</span><span class="dgline"></span></div>'
                    f'<div class="crowns">{"".join(crown_card(c, CROWNS.index(c)) for c in row)}</div></section>')
        out += '</div>'
    return out

def h1(key, text):
    return f'<h1 data-t="{key}" style="font-size:clamp(34px,4.6vw,52px)">{e(text)}</h1>'

# ---------- build ----------
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)

# home
TILE_INFO = [('agency', 't1', '#1a1414', '#4a0f1b'), ('academy', 't2', '#141414', '#3a3a3a'), ('photo', 't3', '#16120c', '#5c3d16')]
def tile_preview(k):
    items = [d for d in LIST if d['type'] == k]
    if not items:
        return '<span class="tprev empty"><span class="soonpill" data-t="soon2">Coming soon</span></span>'
    logos = ''
    for d in items[:5]:
        if d.get('logo'):
            logos += f'<span class="tl" style="background:{e(d.get("logo_bg") or "#fff")}"><img src="{e(d["logo"])}" alt=""></span>'
        else:
            logos += f'<span class="tl" style="background:{e(d.get("color") or "#333")}"><i>{e(ini(d["name"]))}</i></span>'
    names = ', '.join(d['name'] for d in items[:3])
    more = f' <em>+{len(items) - 3}</em>' if len(items) > 3 else ''
    return f'<span class="tprev"><span class="tlogos">{logos}</span><span class="tnames">{e(names)}{more}</span></span>'

cnt = lambda k: sum(1 for d in LIST if d['type'] == k)
tiles = ''.join(f'<a class="tile{" has-prev" if any(d["type"] == k for d in LIST) else ""}" id="tile-{k}" href="/agencies/#{k}" style="background:linear-gradient(160deg,{a},{b});--ta:{a};--tb:{b}">{tile_bg(k, a, b, i)}<span class="ttag" data-t="dir">Directory</span><span class="tarr" aria-hidden="true">↗</span>{tile_preview(k)}<b data-t="{t}">{e(T["en"][t])}</b><small>{cnt(k)} <span data-t="{"tc1" if cnt(k) == 1 else "tc"}">{"listing" if cnt(k) == 1 else "listings"}</span></small></a>'
                for i, (k, t, a, b) in enumerate(TILE_INFO))
c0 = CROWNS[0] if CROWNS else None
l0 = LIST[0] if LIST else None
g0 = GUIDES[0] if GUIDES else None
art = '<div class="hart" aria-hidden="false">'
if c0:
    a1, b1 = (c0.get('colors') or ['#5b0f22', '#b5304e'])[:2]
    if c0.get('photo'):
        art += (f'<a class="hc hc1 hph" href="/titleholders/{c0["slug"]}/" style="--a:{a1};--b:{b1}"><img src="{e(c0["photo"])}" alt="{e(c0["name"])}, {e(c0["title"])}" fetchpriority="high">'
                f'<span class="hl" data-t="latest">Latest titleholder</span>'
                f'<b>{e(c0["name"])}</b><span>{e(c0["title"])} · {e(str(c0["year"]))}</span></a>')
    else:
        art += (f'<a class="hc hc1" href="/titleholders/" style="--a:{a1};--b:{b1}"><span class="hl" data-t="latest">Latest titleholder</span>'
                f'<svg viewBox="0 0 80 40" aria-hidden="true"><path d="M8 34 L18 8 L40 26 L62 8 L72 34 Z" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2"/></svg>'
                f'<b>{e(c0["name"])}</b><span>{e(c0["title"])} · {e(str(c0["year"]))}</span></a>')
if l0:
    lc = f'<span class="logoc lg" style="background:{e(l0.get("logo_bg") or "#fff")}"><img src="{e(l0["logo"])}" alt=""></span>' if l0.get('logo') else f'<span class="logoc" style="background:{e(l0.get("color") or "#333")}">{e(ini(l0["name"]))}</span>'
    art += (f'<a class="hc hc2" href="/agencies/">{lc}'
            f'<span><b>{e(l0["name"])}</b><span><span data-t="{l0["type"]}">{TYPE_EN[l0["type"]]}</span> · {e(l0["city"])}</span></span></a>')
if g0:
    art += (f'<a class="hc hc3" href="/guides/{g0["slug"]}/"><span class="hl" data-t="newg">New guide</span><b>{e(g0["title"])}</b>'
            f'<span class="tarr" aria-hidden="true">↗</span></a>')
art += '<span class="orb o1"></span><span class="orb o2"></span></div>'
words = ['Runway', 'Commercial', 'Editorial', 'Pageants', 'Fitness', 'Colombo', 'Kandy', 'Galle', 'Jaffna', 'Negombo', 'Grooming', 'Portfolios']
faces = [c for c in CROWNS if c.get('photo')][:4]
art = '<div class="hart panels">' + ''.join(
    f'<a class="panel" href="/titleholders/{e(c["slug"])}/" style="--i:{j}"><img src="{e(c["photo"])}" alt="{e(c["name"])}" loading="eager">'
    f'<span class="pcap"><span class="pno">{j + 1:02d}</span><span class="pname">{e(c["name"])}</span><span class="ptitle">{e(c["title"])} · {e(str(c["year"]))}</span></span></a>'
    for j, c in enumerate(faces)) + '</div>'
marq = ''.join(f'<span>{w}</span><i>✦</i>' for w in words)
stats = [(len(LIST), 'st1'), (len(CROWNS), 'st2'), (len(GUIDES), 'st3'), (3, 'st4')]
stats_html = ''.join(f'<div class="stat"><b data-count="{n}">{n}</b><span data-t="{k}">{e(T["en"][k])}</span></div>' for n, k in stats)
home = f'''<main>
<section class="band hero cover phero ph-soft" id="top" style="--bgimg:url(/img/bg/hero.jpg)">
<div class="wrap cmeta"><span data-t="cm1">Sri Lanka's modelling index</span><span>Colombo · Kandy · Galle · Jaffna</span></div>
<div class="wrap hgrid">
 <div class="htext">
  <h1 data-t="h1">{e(T["en"]["h1"])}</h1>
  <p class="sub" data-t="sub">{e(T["en"]["sub"])}</p>
  <form class="search" id="sform" role="search" action="/agencies/">
   <svg class="sic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="M20 20l-4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
   <input id="sq" name="q" type="search" aria-label="Search" data-ph="sq" placeholder="{e(T["en"]["sq"])}">
   <button class="btn pill" type="submit" data-t="go">Search</button>
  </form>
 </div>
 {art}
</div>
</section>
<div class="marquee" aria-hidden="true"><div class="mtrack">{marq}{marq}</div></div>
<section class="band">
<div class="wrap"><div class="tiles">{tiles}</div></div>
</section>
'''
home += f'''<section class="band" id="titles">
<div class="wrap">
 <div class="head">
  <div><h2 data-t="th">Sri Lanka's titleholders</h2><p class="soft" data-t="ts">{e(T["en"]["ts"])}</p></div>
 </div>
 <div class="railwrap">
  <button class="rarrow prev" id="prev" aria-label="Previous">←</button>
  <div class="rail" id="rail" tabindex="0">{crowns_html()}</div>
  <button class="rarrow next" id="next" aria-label="Next">→</button>
 </div>
 <a class="btn pill cta seeall" href="/titleholders/"><span data-t="allt2">See all titleholders</span><span class="arr" aria-hidden="true">→</span></a>
</div>
</section>
<section class="band" id="guide">
<div class="wrap">
 <div class="head"><div><h2 data-t="sh">Starting out</h2><p class="soft" data-t="ss">{e(T["en"]["ss"])}</p></div></div>
 {steps_html()}
</div>
</section>
<section class="band alt">
<div class="wrap">
 <div class="head"><div><h2 data-t="ah">Guides</h2><p class="soft" data-t="as">{e(T["en"]["as"])}</p></div></div>
 {glist(GUIDES[:6])}
 <a class="btn pill cta seeall2" href="/guides/"><span data-t="allg2">All guides</span><span class="arr" aria-hidden="true">→</span></a>
</div>
</section>
<section class="band">
<div class="wrap notlisted hasorbit">{orbit()}
 <h3 data-t="nl">Your agency not listed here?</h3>
 <p data-t="np">{e(T["en"]["np"])}</p>
 <a class="btn" href="/agencies/#list" data-t="nb">Get listed free</a>
 {contact_row()}
</div>
</section>
</main>
'''
ORG = {"@type": "Organization", "@id": SITE + "/#org", "name": "Model Map LK", "logo": SITE + "/img/brand/icon-512.png", "alternateName": ["ModelMap LK", "modelmap.lk"],
       "url": SITE + "/", "email": "modelmaplk@gmail.com", "telephone": "+94769993467",
       "description": "Model Map LK is a free, independent guide and directory for modelling in Sri Lanka. It lists modelling agencies, academies and photographers, profiles Sri Lankan pageant titleholders, and publishes beginner guides in English, Sinhala and Tamil.",
       "areaServed": {"@type": "Country", "name": "Sri Lanka"}, "foundingDate": "2026", "knowsLanguage": ["en", "si", "ta"],
       "sameAs": [FACEBOOK, CHANNEL]}
ld_home = {"@context": "https://schema.org", "@graph": [ORG, {"@type": "WebSite", "@id": SITE + "/#site", "name": "Model Map LK", "url": SITE + "/",
           "description": "A free guide and directory for modelling in Sri Lanka.", "publisher": {"@id": SITE + "/#org"}, "inLanguage": ["en", "si", "ta"],
           "potentialAction": {"@type": "SearchAction", "target": SITE + "/agencies/?q={search_term_string}", "query-input": "required name=search_term_string"}}]}

about = f'''<main>
<section class="band phero" style="--bgimg:url(/img/bg/ambient.jpg)">
<div class="wrap article" style="max-width:820px">
 <h1>About Model Map LK</h1>
 <p class="lede">Model Map LK is a free, independent guide and directory for modelling in Sri Lanka, at modelmap.lk.</p>
 <h2>What we do</h2>
 <p>We bring together the places a new model needs, in one site: modelling agencies, academies and photographers across Sri Lanka, profiles of Sri Lankan pageant titleholders, grooming tips, and practical guides on digitals, portfolios, comp cards, castings and avoiding scams. The site is in English, Sinhala and Tamil.</p>
 <h2>How listings work</h2>
 <p>Listing a business is free. Each profile is written by Model Map LK from the business's own website or social pages, news coverage and our own experience in the industry, and lists its sources. A <b>Checked</b> badge means we have confirmed the business is real and active. A <b>Featured</b> label, when used, is always marked as paid placement. Details can change, so we always advise models to confirm with the business directly before they sign or pay.</p>
 <h2>Our guides</h2>
 <p>Our guides are written for beginners and checked against public sources. They never give body or diet targets, and we never accuse a named business of being a scam.</p>
 <h2>Contact</h2>
 <p>Email <a href="mailto:modelmaplk@gmail.com">modelmaplk@gmail.com</a> or WhatsApp <a href="{WA}" target="_blank" rel="noopener">+94 76 999 3467</a>. Businesses can <a href="/agencies/#list">list or update a profile</a> for free.</p>
</div>
</section>
</main>
'''

# FAQ blocks (visible Q&A + FAQPage schema) for search engines and AI assistants
import re as _re
def _plain(h): return _re.sub(r'<[^>]+>', '', h)
def faq(items, title='Frequently asked questions'):
    qa = ''.join(f'<details class="faqi"><summary>{e(q)}</summary><div class="faqa">{a}</div></details>' for q, a in items)
    html = f'<section class="band faqb"><div class="wrap"><h2 class="faqh">{e(title)}</h2><div class="faql">{qa}</div></div></section>'
    ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}} for q, a in items]}
    return html, ld
def _lnk(d): return f'<a href="/agencies/{d["slug"]}/">{e(d["name"])}</a>' + (f' ({e(d["city"])})' if d.get('city') and d['city'] != 'Sri Lanka' else '')
def _ofType(k): return [d for d in LIST if d['type'] == k]
def _th(pred):
    return [c for c in CROWNS if pred(c['title'].lower())]

home = home.replace('</main>', CH_BANNER + '\n</main>', 1)
_ag = ', '.join(_lnk(d) for d in _ofType('agency'))
_ac = ', '.join(_lnk(d) for d in _ofType('academy'))
HFAQ, HFLD = faq([
 ("What is Model Map LK?", "Model Map LK (modelmap.lk) is a free, independent guide and directory for modelling in Sri Lanka. It lists modelling agencies, academies and photographers, Sri Lankan pageant titleholders, open pageant and casting calls, and beginner guides in English, Sinhala and Tamil."),
 ("What are the main modelling agencies in Sri Lanka?", f"Modelling agencies listed on Model Map LK include {_ag}. See the full <a href=\"/agencies/\">Sri Lanka modelling agency directory</a> for contacts, locations and maps."),
 ("Where can I learn modelling in Sri Lanka?", f"Modelling academies in Sri Lanka include {_ac}. They teach runway walking, posing and grooming. Visit before you pay and ask exactly what the course fee covers."),
 ("How do I become a model in Sri Lanka?", "Start with simple digitals (natural, clothed photos), learn the basics of posing and walking, then approach agencies or join an academy. Our step-by-step guide explains it: <a href=\"/guides/\">how to become a model in Sri Lanka</a>."),
 ("Do I have to pay to join a modelling agency?", "Real modelling agencies earn from bookings, not big sign-up fees. Be careful with any agency that asks for a large upfront payment or for revealing photos. Academies do charge course fees, which is normal."),
 ("How can I enter Miss Sri Lanka or Mr Sri Lanka?", "National pageants such as Miss Universe Sri Lanka, Miss World Sri Lanka, Mrs. Sri Lanka World and Mister Sri Lanka open applications and regional auditions during the year. Model Map LK lists current open calls on the <a href=\"/opportunities/\">opportunities page</a>."),
])
home = home.replace('</main>', HFAQ + '\n</main>', 1)
ld_home['@graph'].append(HFLD)
write('about/index.html', page('/about/', 'About Model Map LK: Sri Lanka Modelling Directory & Guide',
      'Model Map LK is a free, independent guide and directory for modelling in Sri Lanka: agencies, academies, photographers, titleholders and beginner guides.', about,
      {"@context": "https://schema.org", "@type": "AboutPage", "url": SITE + "/about/", "name": "About Model Map LK", "about": ORG}))
write('index.html', page('/', 'Model Map LK: Modelling in Sri Lanka, Agencies & Guides',
      'The guide to modelling in Sri Lanka: modelling agencies, academies and photographers, pageant winners, open casting calls and how to become a model.', home, ld_home))

# agencies
cities = sorted({d['city'] for d in LIST})
city_opts = '<option value="all" data-t="allc">All cities</option>' + ''.join(f'<option value="{e(c)}">{e(c)}</option>' for c in cities)
_cnt = lambda k: len(LIST) if k == 'all' else sum(1 for d in LIST if d['type'] == k)
chips = ''.join(f'<button id="c-{k}" data-k="{k}" aria-pressed="{"true" if k == "all" else "false"}"><span data-t="{k}">{e(T["en"][k])}</span><i class="cc">{_cnt(k)}</i></button>' for k in ['all', 'agency', 'academy', 'photo', 'designer'])
def spot_card(d):
    tags = ''.join(f'<span>{e(t)}</span>' for t in d.get('tags', []))
    return (f'<a class="org spot" href="/agencies/{d["slug"]}/" data-type="{d["type"]}" data-city="{e(d["city"])}" data-name="{e(d["name"].lower())}" data-desc="{e(d["description"].lower())}" data-checked="1" data-contact="1" data-rank="{d.get("rank") or 999}">'
            f'{org_logo(d, "xl")}<div class="spb"><span class="sptag">✦ <span data-t="spot">Spotlight</span></span><b>{e(d["name"])}</b>'
            f'<span class="spd">{e(d["description"])}</span><span class="sptags">{tags}</span>'
            f'<span class="spf"><span class="badge">✓ <span data-t="ok">Checked</span></span><span class="more"><span data-t="viewp">View profile</span> →</span></span></div></a>')

def dir_groups():
    out = ''
    for k, t, n in [('agency', 'gh_ag', 'Modelling agencies'), ('academy', 'gh_ac', 'Modelling academies'), ('photo', 'gh_ph', 'Photographers'), ('designer', 'gh_de', 'Fashion designers who work with models')]:
        items = [d for d in LIST if d['type'] == k and not d.get('featured')]
        if not items:
            continue
        spot = [d for d in items if d.get('spotlight')]
        rest = [d for d in items if not d.get('spotlight')]
        out += (f'<section class="dgroup" data-type="{k}"><div class="dghead"><h2 data-t="{t}">{n}</h2>'
                f'<span class="dgcount">{len(items)}</span><span class="dgline"></span></div>'
                + ''.join(spot_card(d) for d in spot)
                + f'<div class="grid">{"".join(org_card(d) for d in rest)}</div></section>')
    return out

feat = [d for d in LIST if d.get('featured')]
feat_html = f'<div class="featrow"><p class="lbl" data-t="fl">Featured</p><div class="grid">{"".join(org_card(d) for d in feat)}</div></div>' if feat else ''
ag = f'''<main>
<section class="band dirtop">
<div class="wrap">
 <div class="head"><div><h1 data-t="dh" style="font-size:clamp(34px,4.6vw,52px)">Modelling agencies, academies &amp; photographers in Sri Lanka</h1><p class="soft" data-t="ds">{e(T["en"]["ds"])}</p></div></div>
</div>
</section>
<section class="band" id="directory" style="padding-top:0">
<div class="wrap">
 <div class="chips" id="chips" role="group" aria-label="Type">{chips}</div>
 <div class="tools">
  <input class="dq" id="dq" type="search" aria-label="Search directory" data-ph="dq" placeholder="Search by name or city">
  <select id="city" aria-label="City">{city_opts}</select>
 </div>
 {feat_html}
 <div id="dir">{dir_groups()}</div>
 <div class="empty" id="empty" hidden data-t="none">{e(T["en"]["none"])}</div>
 <p class="legend" data-t="lg">{e(T["en"]["lg"])}</p>
 <div class="notlisted hasorbit" id="list">{orbit()}
  <h2 style="font-size:clamp(24px,3vw,32px)" data-t="nl">Your agency not listed here?</h2>
  <p data-t="np">{e(T["en"]["np"])}</p>
  <form class="lform" id="lform" action="https://api.web3forms.com/submit" method="POST">
   <input type="hidden" name="access_key" value="{KEY}">
   <input type="hidden" name="subject" value="New listing request: Model Map LK">
   <input type="hidden" name="from_name" value="Model Map LK website">
   <input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
   <label><span data-t="fn">Business name</span><input id="f-name" name="business" required></label>
   <label><span data-t="ft">Type</span><select id="f-type" name="type"><option>Agency</option><option>Academy</option><option>Photographer</option><option>Studio</option><option>Designer</option></select></label>
   <label><span data-t="fc">City</span><input id="f-city" name="city" required></label>
   <label><span data-t="fp">Phone or WhatsApp</span><input id="f-phone" name="phone" type="tel" required></label>
   <label><span data-t="fi">Instagram or Facebook</span><input id="f-social" name="social"></label>
   <label><span data-t="fw">Website (optional)</span><input id="f-web" name="website" type="url" placeholder="https://"></label>
   <label><span data-t="fe">Email (optional)</span><input id="f-email" name="email" type="email" autocomplete="email"></label>
   <button class="btn" type="submit" data-t="fs">Send listing request</button>
   <p class="fmsg" id="fmsg" role="status"></p>
  </form>
  {contact_row("cform")}
 </div>
</div>
</section>
</main>
'''
_ph = ', '.join(_lnk(d) for d in _ofType('photo'))
AFAQ, AFLD = faq([
 ("Which modelling agencies are in Sri Lanka?", f"Agencies in this directory: {_ag}."),
 ("Which modelling academies are in Sri Lanka?", f"Academies in this directory: {_ac}."),
 ("Where can models find photographers in Sri Lanka?", f"Photographers listed for model portfolio shoots: {_ph}."),
 ("Is it free to list a modelling business on Model Map LK?", "Yes. Agencies, academies, photographers and studios can request a free listing using the form on this page."),
])
ag = ag.replace('</main>', AFAQ + '\n</main>', 1)
write('agencies/index.html', page('/agencies/', 'Model Agencies in Sri Lanka: Modelling Agencies & Academies',
      'Model agencies, modelling academies and photographers in Sri Lanka, with contacts, locations and maps. Find where to train, get signed and build a portfolio.', ag, {"@context": "https://schema.org", **AFLD}))

# titleholders
th = f'''<main>
<section class="band phero" style="--bgimg:url(/img/bg/titles.jpg)">
<div class="wrap">
 <div class="head"><div>{h1("th", "Sri Lanka's titleholders")}<p class="soft" data-t="ts">{e(T["en"]["ts"])}</p></div></div>
 {th_groups()}
</div>
</section>
</main>
'''
def _tt(c): return c['title'] if str(c['year']) in c['title'] else f"{c['title']} {c['year']}"
def _who(c): return f'<a href="/titleholders/{c["slug"]}/">{e(c["name"])}</a> is {e(_tt(c))}.'
_tq = []
for _c in sorted(CROWNS, key=lambda c: (-int(c['year']), c['title'])):
    _tq.append((f"Who is {_tt(_c)}?", _who(_c)))
TFAQ, TFLD = faq(_tq[:10], 'Sri Lanka titleholders: quick answers')
th = th.replace('</main>', TFAQ + '\n</main>', 1)
write('titleholders/index.html', page('/titleholders/', 'Miss & Mr Sri Lanka Winners List 2026 | Model Map LK',
      'Sri Lanka pageant winners list: Miss Universe Sri Lanka, Miss World Sri Lanka, Mr. Sri Lanka, Mrs. Sri Lanka World and Mister International, 2024 to 2026.', th, {"@context": "https://schema.org", **TFLD}))


# titleholder profile pages
def crown_art(c, i, cls='pfart'):
    if c.get('photo'):
        return f'<div class="{cls} ph"><img src="{e(c["photo"])}" alt="{e(c["name"])}, {e(c["title"])}"></div>'
    a, b = (c.get('colors') or ['#3a3a3a', '#6a6a6a'])[:2]
    return (f'<div class="{cls}" style="background:linear-gradient(150deg,{a},{b})"><svg viewBox="0 0 80 40" aria-hidden="true"><path d="M8 34 L18 8 L40 26 L62 8 L72 34 Z" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2"/></svg>'
            f'<span class="ini">{e(ini(c["name"]))}</span></div>')

WINLIST = [('miss universe', 'miss-sri-lanka-winners-list', 'Miss Universe Sri Lanka winners list'), ('miss world', 'miss-world-sri-lanka-winners-list', 'Miss World Sri Lanka winners list'), ('mr', 'mr-sri-lanka-winners-list', 'Mr Sri Lanka winners list'), ('mister', 'mr-sri-lanka-winners-list', 'Mr Sri Lanka winners list')]
def _winlist(c):
    t = c['title'].lower()
    for k, slug, name in WINLIST:
        if t.startswith(k) and os.path.exists(os.path.join(ROOT, 'content', 'guides', slug + '.md')):
            return slug, name
    return None
IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="5" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="17.2" cy="6.8" r="1.1" fill="currentColor"/></svg>'
for i, c in enumerate(CROWNS):
    srcs = [c['source']] + c.get('more_sources', [])
    _xf, _xq = [], []
    for _k, _lab in (('born', 'Born'), ('died', 'Died'), ('age', 'Age'), ('height', 'Height')):
        if c.get(_k):
            _xf.append([_lab, c[_k][0]])
            if c[_k][2] not in srcs: srcs.append(c[_k][2])
    if c.get('age'):
        _xq.append([f'How old is {c["name"]}?', f'{c["name"]} was {c["age"][0]}, according to {c["age"][1]}.'])
    if c.get('born'):
        _xq.append([f'How old was {c["name"]}?', f'{c["name"]} was born on {c["born"][0].replace(", ", " in ")} and died in {c["died"][0]}, according to {c["born"][1]}.'])
    if c.get('height'):
        _xq.append([f'How tall is {c["name"]}?', f'{c["name"]} is {c["height"][0]} tall, according to {c["height"][1]}.'])
    from urllib.parse import urlparse
    src_html = ''.join(f'<li><a href="{e(u)}" target="_blank" rel="noopener">{e(urlparse(u).netloc.replace("www.", ""))} ↗</a></li>' for u in srcs)
    cred = f'<p class="cred">Photo: {e(c["credit"])}</p>' if c.get('credit') else ''
    men = is_men(c)
    others = ([o for o in CROWNS if o is not c and is_men(o) == men] + [o for o in CROWNS if o is not c and is_men(o) != men])[:4]
    paras = c.get('about') or ''
    paras = paras if isinstance(paras, list) else [paras]
    about_html = ''.join(f'<p class="pfabout">{e(p)}</p>' for p in paras if p)
    aka = f'<p class="pfaka">Also written as {", ".join(e(a) for a in c["alt_names"][:2])}</p>' if c.get('alt_names') else ''
    igb = f'<a class="pfig" href="{e(c["instagram"])}" target="_blank" rel="noopener">{IG}<span>Instagram</span></a>' if c.get('instagram') else ''
    facts = list(c.get('facts') or [['Title', _tt(c)], ['Highlight', c.get('note', '')]]) + _xf
    facts_html = ''.join(f'<div class="pff"><span>{e(k)}</span><b>{e(v)}</b></div>' for k, v in facts if v)
    wl = _winlist(c)
    wl_html = (f'<a class="pfwl" href="/guides/{wl[0]}/"><span class="pfwlk">The full list</span><b>{e(wl[1])}</b><span class="pfwlm">Every winner by year, with a news source <i>→</i></span></a>') if wl else ''
    fq = list(c.get('faq') or [[f'Who is {c["name"]}?', f'{c["name"]} is {_tt(c)}. {c.get("note", "")}'.strip()]]) + _xq
    FQH, FQLD = faq([(q, e(a)) for q, a in fq], f'About {c["name"]}')
    body = f'''<main>
<section class="band dark pf">
<div class="wrap pfgrid">
 <div>{crown_art(c, i)}{cred}</div>
 <div class="pftext">
  <a class="crumb" href="/titleholders/" data-t="allth">← All titleholders</a>
  <p class="pftitle">{e(c["title"])} · {e(str(c["year"]))}</p>
  <h1>{e(c["name"])}</h1>
  {aka}
  <p class="pflede">{e(c.get("note", ""))}</p>
  <div class="pffacts">{facts_html}</div>
  {about_html}
  <div class="pfrow">{igb}{wl_html}</div>
  <div class="pfsrc"><b data-t="srcl">News sources</b><ul>{src_html}</ul></div>
 </div>
</div>
</section>
{FQH}
<section class="band dark">
<div class="wrap">
 <div class="head"><div><h2 data-t="moreth">More titleholders</h2></div></div>
 <div class="crowns">{"".join(crown_card(o, 100 + j) for j, o in enumerate(others))}</div>
</div>
</section>
</main>
'''
    _aka = (c.get('alt_names') or [None])[0]
    d0 = (f'{c["name"]}' + (f' ({_aka})' if _aka else '') + f' is {_tt(c)}. ' + (c.get('note') or '')).rstrip('. ') + '.'
    _tail = ' Profile, photo' + (', Instagram' if c.get('instagram') else '') + ' and news sources.'
    if len(d0) + len(_tail) <= 158:
        d0 += _tail
    desc = d0 if len(d0) <= 158 else d0[:155].rsplit(' ', 1)[0] + '…'
    person = {"@type": "Person", "@id": f"{SITE}/titleholders/{c['slug']}/#person", "name": c['name'], "award": _tt(c), "nationality": {"@type": "Country", "name": "Sri Lanka"},
              "description": d0}
    if c.get('alt_names'): person['alternateName'] = c['alt_names']
    if c.get('photo'): person['image'] = SITE + c['photo']
    if c.get('instagram'): person['sameAs'] = [c['instagram']]
    if men: person['gender'] = 'Male'
    else: person['gender'] = 'Female'
    ld = {"@context": "https://schema.org", "@graph": [{"@type": "ProfilePage", "name": f'{c["name"]} – {_tt(c)}', "url": f"{SITE}/titleholders/{c['slug']}/", "mainEntity": person}, FQLD]}
    write(f'titleholders/{c["slug"]}/index.html', page(f'/titleholders/{c["slug"]}/', f'{c["name"]} – {_tt(c)} | Model Map LK', desc, body, ld))

# grooming
GICON = {
 'Skin': '<path d="M12 3c3 4.2 6 7.6 6 11a6 6 0 0 1-12 0c0-3.4 3-6.8 6-11z" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M9.5 15a2.5 2.5 0 0 0 2.5 2.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
 'Hair': '<rect x="4" y="9" width="16" height="4" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M6 13v5M9 13v6M12 13v5M15 13v6M18 13v5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
 'Body & fitness': '<path d="M3 12h2M19 12h2M5 9v6M19 9v6M7 7v10M17 7v10M7 12h10" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
 'Style': '<path d="M12 5a2 2 0 1 1 2 2c-1 0-2 .8-2 2v.5L3.5 16a1.5 1.5 0 0 0 .9 2.7h15.2a1.5 1.5 0 0 0 .9-2.7L12 9.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
}
GCOL = {'skin': '#7E1029', 'hair': '#3a2a12', 'body': '#12281d', 'style': '#1c1c2e', 'makeup': '#4a1a3a', 'details': '#2a2320'}
GICON.update({'Hair & beard': GICON['Hair'], 'Casting style': GICON['Style'], 'Makeup': '<path d="M9 3h6l-1 6h-4z M8 9h8v12H8z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>', 'Hands & details': '<path d="M8 13V5.5a1.5 1.5 0 0 1 3 0V12M11 11V4.5a1.5 1.5 0 0 1 3 0V12M14 11.5V6a1.5 1.5 0 0 1 3 0v8a7 7 0 0 1-7 7h-.5A6.5 6.5 0 0 1 4 15l-.8-2a1.5 1.5 0 0 1 2.7-1.3L8 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'})
chk = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def _hasimg(p): return bool(p) and os.path.exists(os.path.join(ROOT, 'src', p.lstrip('/')))
def gproduct(p):
    rel = 'sponsored nofollow noopener' if p.get('affiliate') else 'nofollow noopener'
    img = f'<img src="{e(p["image"])}" alt="{e(p["name"])}" loading="lazy">' if p.get('image') else ''
    return (f'<a class="gprod" href="{e(p["url"])}" target="_blank" rel="{rel}">{img}<span class="gpt">{e(p.get("type", ""))}</span>'
            f'<b>{e(p["name"])}</b><span class="gpw">{e(p.get("why", ""))}</span>'
            + (f'<span class="gpp">{e(p["price"])}</span>' if p.get('price') else '') + '<span class="gpl">View product →</span></a>')
def gsection(s, gender):
    has = _hasimg(s.get('image'))
    media = (f'<div class="gsm{" noimg" if not has else ""}" style="--gc:{GCOL.get(s["id"], "#2a2320")}">' + (f'<img src="{e(s["image"])}" alt="{e(gender)} {e(s["title"].lower())} for models" loading="lazy" style="object-position:{e(s.get("focus", "50% 30%"))}">' if has else '')
             + f'<span class="gico"><svg viewBox="0 0 24 24" aria-hidden="true">{GICON.get(s["title"], GICON["Skin"])}</svg></span></div>')
    rout = ''.join(f'<div class="grt"><h4>{e(k)}</h4><ol>{"".join(f"<li>{e(x)}</li>" for x in v)}</ol></div>' for k, v in s.get('routine', {}).items())
    tips = ''.join(f'<li><span class="gck">{chk}</span><span>{e(x)}</span></li>' for x in s.get('tips', []))
    prods = s.get('products') or []
    pr = f'<div class="gprods"><h4>Recommended</h4><div class="gpgrid">{"".join(gproduct(p) for p in prods)}</div></div>' if prods else ''
    return (f'<article class="gsec" id="{gender.lower()}-{s["id"]}">{media}<div class="gsb"><h3>{e(s["title"])}</h3><p class="glead">{e(s["lead"])}</p>'
            f'<div class="grts">{rout}</div><h4 class="gth">Pro tips</h4><ul class="gtips">{tips}</ul>{pr}</div></article>')
def gpanel(key, g):
    jump = ''.join(f'<a href="#{g["label"].lower()}-{s["id"]}">{e(s["title"])}</a>' for s in g['sections'])
    kit = ''.join(f'<li>{e(x)}</li>' for x in g.get('kit', []))
    return (f'<div class="grpanel" data-g="{key}"' + (' hidden' if key == 'women' else '') + f'><p class="grintro">{e(g["intro"])}</p><nav class="grjump" aria-label="Sections">{jump}</nav>'
            + ''.join(gsection(s, g['label']) for s in g['sections'])
            + f'<section class="grkit"><div><h3>Shoot-day bag</h3><p class="soft">Pack these for every casting and job.</p></div><ul>{kit}</ul></section></div>')
groom = ('<div class="thtabs grtabs" role="tablist"><button role="tab" aria-selected="true" data-g="men">Men</button><button role="tab" aria-selected="false" data-g="women">Women</button></div>'
         + ''.join(gpanel(k, GROOM[k]) for k in ('men', 'women')))
gr = f"""<main>
<section class="band alt phero" style="--bgimg:url(/img/bg/grooming.jpg)">
<div class="wrap">
 <div class="head"><div>{h1("gh", "Skin, hair & grooming")}<p class="soft" data-t="gs">{e(T["en"]["gs"])}</p></div></div>
 {groom}
 <p class="legend" data-t="gd">{e(T["en"]["gd"])}</p>
</div>
</section>
</main>
"""
# ---------- opportunities ----------
OPPS = jl('data/opportunities.json')
ORGS = jl('data/organisers.json')
TODAY = datetime.date.today().isoformat()
def still_open(o):
    if o.get('closes'): return o['closes'] >= TODAY
    if o.get('posted'): return (datetime.date.fromisoformat(o['posted']) + datetime.timedelta(days=45)).isoformat() >= TODAY
    return False
OPEN = sorted([o for o in OPPS if still_open(o) and o.get('source', '').startswith('https://')], key=lambda o: o.get('posted', ''), reverse=True)

OPP_ART = {'Pageant': ('/img/bg/titles.jpg', '#3d1424', '#8e1230', '<path d="M8 40l4-22 10 10 10-16 10 16 10-10 4 22z" fill="none" stroke="#fff" stroke-width="2.6" stroke-linejoin="round"/><path d="M10 48h44" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>'),
           'Casting': ('/img/covers/casting.jpg', '#2b1236', '#7d3f96', '<rect x="14" y="10" width="36" height="44" rx="4" fill="none" stroke="#fff" stroke-width="2.6"/><circle cx="32" cy="28" r="7" fill="none" stroke="#fff" stroke-width="2.6"/><path d="M22 46c3-6 17-6 20 0" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>')}

def ago(o):
    if o.get('closes'):
        n = (datetime.date.fromisoformat(o['closes']) - datetime.date.today()).days
        return 'Closes today' if n <= 0 else f'{n} day{"s" if n != 1 else ""} left'
    if o.get('posted'):
        n = (datetime.date.today() - datetime.date.fromisoformat(o['posted'])).days
        return 'Posted today' if n <= 0 else f'Posted {n} day{"s" if n != 1 else ""} ago'
    return ''

def opp_card(o):
    img, a, b2, svg = OPP_ART.get(o.get('type'), OPP_ART['Pageant'])
    img = o.get('image') or img
    dt = o.get('closes') or o.get('posted')
    dd = datetime.date.fromisoformat(dt) if dt else None
    dlabel = (('Closes ' if o.get('closes') else 'Posted ') + f'{dd.day} {dd.strftime("%b %Y")}') if dd else ''
    rows = ''
    if o.get('who'): rows += f'<div class="orow"><span>Who can apply</span><b>{e(o["who"])}</b></div>'
    if o.get('contact'): rows += f'<div class="orow"><span>Contact</span><b>{e(o["contact"])}</b></div>'
    return (f'<article class="opc" style="--a:{a};--b:{b2}"><div class="opv"><img src="{e(img)}" alt="" loading="lazy">'
            f'<span class="opico"><svg viewBox="0 0 64 64" aria-hidden="true">{svg}</svg></span>'
            f'<span class="optag">{e(o.get("type", "Opportunity"))}</span><span class="oplive"><i></i>{e(ago(o))}</span></div>'
            f'<div class="opb"><h3>{e(o["title"])}</h3>{rows}'
            f'<div class="opf"><a class="btn pill cta" href="{e(o.get("apply") or o["source"])}" target="_blank" rel="noopener"><span>How to apply</span><span class="arr" aria-hidden="true">↗</span></a>'
            f'<a class="opsrc" href="{e(o["source"])}" target="_blank" rel="noopener">View post</a></div></div></article>')

def org_row(o):
    bgi = f'<img src="{e(o["image"])}" alt="" loading="lazy">' if o.get('image') else f'<span class="orini">{e(ini(o["name"]))}</span>'
    cur = ''
    fol = f'<a class="orfol" href="{e(o["follow"])}" target="_blank" rel="noopener">Follow for calls ↗</a>' if o.get('follow') else ''
    return (f'<article class="orc"><div class="orv">{bgi}<span class="ortag">{e(o["for"])}</span>{cur}</div>'
            f'<div class="orbd"><h3>{e(o["name"])}</h3>' + (f'<p class="orlead">{e(o["lead"])}</p>' if o.get('lead') else '')
            + f'<div class="orf">{fol}</div></div></article>')

CARE = [('Fees in writing', 'Get any fee in writing. No one can guarantee a title.', '<path d="M7 4h10l3 3v13H7z"/><path d="M10 11h7M10 15h5"/>'),
        ('Public auditions', 'Only in public places, never private homes.', '<path d="M4 20V9l8-5 8 5v11"/><path d="M9 20v-6h6v6"/>'),
        ('Under 18?', 'Bring a parent or guardian.', '<circle cx="9" cy="8" r="3"/><circle cx="17" cy="10" r="2.2"/><path d="M3 20c.6-4 3-6 6-6s5.4 2 6 6M14 20c.3-2.6 1.6-4 3-4s2.7 1.4 3 4"/>'),
        ('No revealing photos', 'Never send them to get selected.', '<rect x="4" y="6" width="16" height="13" rx="2"/><circle cx="12" cy="12.5" r="3.2"/><path d="M4 4l16 16"/>')]
care_html = ''.join(f'<div class="ocard"><span class="ocic"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{s}</svg></span><b>{e(t)}</b><p>{e(p)}</p></div>' for t, p, s in CARE)

open_html = ''.join(opp_card(o) for o in OPEN) if OPEN else (
    '<div class="oempty"><span class="oei" aria-hidden="true">✦</span><b>No verified open calls right now</b>'
    '<p>We only list a call once we have confirmed it with the organiser or a news source, and we remove it when it closes. '
    'Follow the organisers below to hear first, or message us and we will tell you when applications open.</p>'
    f'<a class="cpill wa" href="{WA}?text={quote("Hi Model Map LK, please tell me when pageant or casting applications open.")}" target="_blank" rel="noopener">{WA_SVG}<span>Tell me when calls open</span></a></div>')
n_open = len(OPEN)

opp = f'''<main>
<section class="band phero ophero" style="--bgimg:url(/img/bg/titles.jpg)">
<div class="wrap">
 <div class="ophead">
  <div>{h1("oh", "Modelling & pageant opportunities in Sri Lanka")}<p class="soft" data-t="os">{e(T["en"]["os"])}</p></div>
  <div class="opstat"><span class="opl"><i></i>{n_open} {"call" if n_open == 1 else "calls"} open now</span><a class="cpill chpill" href="{CHANNEL}" target="_blank" rel="noopener">{BELL}<span data-t="chb2">Get alerts</span></a><a class="cpill" href="#post" data-t="oppost">Post a call →</a></div>
 </div>
 <div class="opgrid">{open_html}</div>
</div>
</section>
{CH_BANNER}
<section class="band" style="padding-top:clamp(24px,3vw,40px)">
<div class="wrap">
 <div class="head"><div><h2 data-t="orgh">Pageant organisers to follow</h2></div></div>
 <div class="orgrid">{"".join(org_row(o) for o in ORGS)}</div>
</div>
</section>
<section class="band" style="padding-top:0">
<div class="wrap">
 <div class="head"><div><h2 data-t="och">Before you apply</h2></div></div>
 <div class="ocgrid">{care_html}</div>
 <p style="margin-top:18px"><a class="ocsc" href="/guides/modelling-scams-sri-lanka/" data-t="osc">Read our scam guide →</a></p>
</div>
</section>
<section class="band alt">
<div class="wrap">
 <div class="notlisted" id="post">
  <h3 data-t="oph">Running a pageant, casting or model search?</h3>
  <p data-t="opp">Post it here for free. We check every call before it goes live.</p>
  <form class="eform w3f opform" action="https://api.web3forms.com/submit" method="POST">
   <input type="hidden" name="access_key" value="{KEY}"><input type="hidden" name="subject" value="New opportunity submitted"><input type="hidden" name="from_name" value="Model Map LK opportunities">
   <input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
   <div class="efields">
    <label class="ef"><input name="title" required placeholder=" "><span data-t="of1">Pageant or casting name</span></label>
    <label class="ef"><input name="organiser" required placeholder=" "><span data-t="of2">Organiser</span></label>
    <div class="erow"><label class="ef"><input name="closes" type="date" required placeholder=" "><span data-t="of3">Applications close</span></label>
    <label class="ef"><input name="link" type="url" required placeholder=" "><span data-t="of4">Link to the official post</span></label></div>
    <label class="ef"><input name="contact" required placeholder=" "><span data-t="of5">Your phone or email</span></label>
    <label class="ef"><textarea name="details" rows="3" placeholder=" "></textarea><span data-t="of6">Who can apply, fees, audition date and place</span></label>
   </div>
   <button class="btn pill cta esend" type="submit"><span data-t="of7">Submit for review</span><span class="arr" aria-hidden="true">→</span></button>
   <p class="fmsg" role="status"></p>
  </form>
 </div>
</div>
</section>
</main>
'''
write('opportunities/index.html', page('/opportunities/', 'Open Pageant & Model Casting Calls in Sri Lanka | Model Map LK',
      'Open pageant applications, auditions and model castings in Sri Lanka, plus the national pageant organisers to follow. Checked and removed when they close.', opp))

write('grooming/index.html', page('/grooming/', 'Skin, Hair & Grooming Tips for Models in Sri Lanka | Model Map LK',
      'Simple skin, hair, fitness and style habits for new models in Sri Lanka, for castings and shoots. General tips, not medical advice.', gr))



# guide pages
for g in GUIDES:
    others = [o for o in GUIDES if o is not g][:3]
    body = f'''<main>
<section class="band">
<article class="article">
 <a class="crumb" href="/guides/" data-t="back">← All guides</a>
 {acover(g)}
 <h1>{e(g["title"])}</h1>
 <p class="lede">{e(g["subtitle"])}</p>
 <div class="body gb" data-gl="en">{g["html"]}</div>{''.join(f'<div class="body gb" data-gl="{_l}" lang="{_l}" hidden>{g["html_" + _l]}</div>' for _l in ('si', 'ta') if g.get("html_" + _l))}
 <p class="note2"><span data-t="upd">Last updated</span>: {e(g["updated"])}{'' if g.get("html_si") else ' · <span data-t="engonly">This guide is in English for now.</span>'}</p>
</article>
</section>
<section class="band alt">
<div class="wrap">
 <div class="head"><div><h2 data-t="rel">More guides</h2></div></div>
 {glist(others, feature=False)}
</div>
</section>
</main>
'''
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": g['title'], "description": g['description'],
          "inLanguage": "en", "datePublished": g['published'], "dateModified": g['updated'],
          "mainEntityOfPage": f"{SITE}/guides/{g['slug']}/",
          "publisher": {"@type": "Organization", "name": "Model Map LK", "url": SITE + "/"}}
    _qa = [(q.strip(), re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', a).replace('**', '').strip())
           for q, a in re.findall(r'^##+ ([^\n]+\?)\n\n([^\n]+)', g['md'], re.M)]
    if len(_qa) >= 2:
        ld = {"@context": "https://schema.org", "@graph": [{k: v for k, v in ld.items() if k != '@context'},
              {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in _qa]}]}
    write(f'guides/{g["slug"]}/index.html', page(f'/guides/{g["slug"]}/', f'{g["title"]} | Model Map LK', g['description'], body, ld))

# ---------- Stories ----------
CBYSLUG = {c['slug']: c for c in CROWNS}
def story_people(x):
    return [CBYSLUG[p] for p in x['people'] if p in CBYSLUG]

def story_mins(x):
    return max(2, round(len(re.findall(r'\w+', x['md'])) / 200 + 0.4))

def story_art(x, big=False):
    ppl = [c for c in story_people(x) if c.get('photo')][:4]
    if x.get('cover'):
        return f'<div class="start one"><img src="{e(x["cover"])}" alt="" loading="lazy"></div>'
    if not ppl:
        return '<div class="start none"><span>Model Map<i>.</i></span></div>'
    pics = ''.join(f'<figure style="--i:{i}"><img src="{e(c["photo"])}" alt="{e(c["name"])}" loading="{"eager" if big else "lazy"}"><figcaption>{e(str(c["year"]))}</figcaption></figure>' for i, c in enumerate(ppl))
    return f'<div class="start n{len(ppl)}">{pics}</div>'

def story_card(x, big=False):
    return (f'<a class="stc{" stbig" if big else ""}" href="/stories/{x["slug"]}/">{story_art(x)}'
            f'<div class="stb"><span class="stm"><span data-t="stag">Story</span> · {story_mins(x)} <span data-t="minread">min read</span></span>'
            f'<b>{e(x["title"])}</b><span class="sts">{e(x["summary"])}</span>'
            f'<span class="gvmore"><span data-t="reads">Read story</span><span class="gvarr" aria-hidden="true">→</span></span></div></a>')

def story_og(x):
    """Builds a 1200x630 share image from the people in the story, once."""
    out = os.path.join(ROOT, 'src', 'img', 'og', f'stories-{x["slug"]}.jpg')
    ppl = [c for c in story_people(x) if c.get('photo')][:4]
    if os.path.exists(out) or not ppl:
        return
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return
    W, H = 1200, 630
    cv = Image.new('RGB', (W, H), '#120E0D')
    n = len(ppl); w = W // n
    for i, c in enumerate(ppl):
        im = Image.open(os.path.join(ROOT, 'src', c['photo'].lstrip('/'))).convert('RGB')
        im = ImageOps.fit(im, (w - 8, H), centering=(.5, .2))
        cv.paste(im, (i * w + 4, 0))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cv.save(out, 'JPEG', quality=84)

def story_page(x, path):
    ppl = story_people(x)
    facts = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in x['facts'])
    factbox = f'<aside class="qf"><h2 data-t="qfacts">Quick facts</h2><dl>{facts}</dl></aside>' if facts else ''
    pcards = ''.join(crown_card(c, 200 + i) for i, c in enumerate(ppl))
    pband = (f'<section class="band alt"><div class="wrap"><div class="head"><div><h2 data-t="inthis">People in this story</h2></div></div>'
             f'<div class="crowns">{pcards}</div></div></section>') if ppl else ''
    others = [o for o in LIVE_STORIES if o['slug'] != x['slug']][:3]
    more = (f'<section class="band"><div class="wrap"><div class="head"><div><h2 data-t="morest">More stories</h2></div></div>'
            f'<div class="stgrid">{"".join(story_card(o) for o in others)}</div></div></section>') if others else ''
    langs = ''.join(f'<div class="body story gb" data-gl="{_l}" lang="{_l}" hidden>{x["html_" + _l]}</div>' for _l in ('si', 'ta') if x.get('html_' + _l))
    banner = '<div class="draftbar"><b>Draft preview</b> · not published and hidden from Google. Tell Claude "publish" to put it live.</div>' if x['draft'] else ''
    return (f'<main>\n{banner}<section class="band sthero">\n <div class="wrap sthw">\n  <div class="sthtx">\n'
            f'   <a class="crumb" href="/stories/" data-t="backst">\u2190 All stories</a>\n'
            f'   <p class="eyebrow"><span data-t="stag">Story</span> · {story_mins(x)} <span data-t="minread">min read</span></p>\n'
            f'   <h1>{e(x["title"])}</h1>\n   <p class="lede">{e(x["summary"])}</p>\n  </div>\n  {story_art(x, big=True)}\n </div>\n</section>\n'
            f'<section class="band">\n<article class="article starticle">\n {factbox}\n'
            f' <div class="body story gb" data-gl="en">{x["html"]}</div>{langs}\n'
            f' <p class="note2"><span data-t="upd">Last updated</span>: {e(x["updated"])}</p>\n</article>\n</section>\n'
            f'{pband}{more}\n</main>\n')

for x in STORIES:
    story_og(x)
    path = f'/drafts/{x["slug"]}/' if x['draft'] else f'/stories/{x["slug"]}/'
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": x['title'], "description": x['description'],
          "inLanguage": "en", "datePublished": x['published'], "dateModified": x['updated'],
          "mainEntityOfPage": SITE + path, "image": og_image(f'/stories/{x["slug"]}/'),
          "author": {"@type": "Organization", "name": "Model Map LK", "url": SITE + "/"},
          "publisher": {"@type": "Organization", "name": "Model Map LK", "url": SITE + "/"},
          "about": [{"@type": "Person", "name": c['name'], "url": f"{SITE}/titleholders/{c['slug']}/"} for c in story_people(x)]}
    _sh = page(path, f'{x["title"]} | Model Map LK', x['description'], story_page(x, path), ld)
    if x['draft']:
        _sh = _sh.replace('<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', '<meta name="robots" content="noindex, nofollow">', 1)
    write(path.strip('/') + '/index.html', _sh)

_feat = LIVE_STORIES[0] if LIVE_STORIES else None
_stfirst = story_card(_feat, big=True) if _feat else '<p class="note2" data-t="soon">The first stories are on the way.</p>'
_strest = ''.join(story_card(o) for o in LIVE_STORIES[1:])
_wl = glist([g for g in GUIDES if 'winners' in g['slug'] or 'firsts' in g['slug']], feature=False)
st_body = (f'<main>\n<section class="band sthero stix">\n <div class="wrap">\n  <p class="eyebrow" data-t="sey">Stories</p>\n'
           f'  <h1 data-t="sh1">Stories from Sri Lankan modelling and pageants</h1>\n'
           f'  <p class="lede" data-t="sl">The history behind the crowns, the winners who made headlines and the people who shaped the industry. Easy reads, every fact sourced.</p>\n'
           f' </div>\n</section>\n<section class="band">\n <div class="wrap">\n  {_stfirst}\n  <div class="stgrid">{_strest}</div>\n </div>\n</section>\n'
           f'<section class="band alt">\n <div class="wrap">\n  <div class="head"><div><h2 data-t="wlists">Winners lists</h2></div></div>\n  {_wl}\n </div>\n</section>\n</main>\n')
_stld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Stories | Model Map LK", "url": SITE + "/stories/",
         "hasPart": [{"@type": "Article", "headline": x['title'], "url": f"{SITE}/stories/{x['slug']}/"} for x in LIVE_STORIES]}
write('stories/index.html', page('/stories/', 'Stories: Sri Lankan pageant history and winners | Model Map LK',
      'Easy-to-read stories on Sri Lankan pageant history, winners and the modelling industry, with sources for every fact.', st_body, _stld))

# ---------- Fashion shows ----------
def load_shows():
    out = []
    d = os.path.join(ROOT, 'content/shows')
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if not f.endswith('.md'):
            continue
        raw = open(os.path.join(d, f), encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
        if not m:
            sys.exit(f'content/shows/{f}: missing front matter block')
        meta = {}
        for line in m.group(1).splitlines():
            if ':' in line:
                k, v = line.split(':', 1)
                meta[k.strip()] = v.strip()
        for k in ('title', 'summary', 'description', 'updated', 'short', 'month', 'casting'):
            if not meta.get(k):
                sys.exit(f'content/shows/{f}: missing {k}')
        if '\u2014' in raw or '\u2013' in raw:
            sys.exit(f'content/shows/{f}: remove long dashes. Use a full stop or a comma instead.')
        meta['slug'] = f[:-3]
        meta['facts'] = [tuple(x.split('=', 1)) for x in meta.get('facts', '').split(' | ') if '=' in x]
        meta['colors'] = (meta.get('colors') or '#2a1418,#6a2030').split(',')
        meta['md'] = m.group(2)
        meta['html'] = _story_html(m.group(2))
        for _l in ('si', 'ta'):
            _p = os.path.join(d, _l, f)
            if os.path.exists(_p):
                _t = open(_p, encoding='utf-8').read()
                if '\u2014' in _t or '\u2013' in _t:
                    sys.exit(f'content/shows/{_l}/{f}: remove long dashes.')
                meta['html_' + _l] = _story_html(_t)
        out.append(meta)
    order = {'colombo-fashion-week': 0, 'mercedes-benz-fashion-week-sri-lanka': 1, 'ccwe-fashion-week': 2}
    out.sort(key=lambda x: (order.get(x['slug'], 9), x['title']))
    return out

SHOWS = load_shows()

def show_art(x, big=False):
    a, b = x['colors'][0].strip(), x['colors'][-1].strip()
    return (f'<div class="start shart{" big" if big else ""}" style="--a:{e(a)};--b:{e(b)}" aria-hidden="true">'
            f'<span class="shring"></span><span class="shring r2"></span><b>{e(x["short"])}</b></div>')

def show_card(x):
    return (f'<a class="stc" href="/fashion-shows/{x["slug"]}/">{show_art(x)}'
            f'<div class="stb"><span class="stm"><span data-t="usual">Usually held</span>: {e(x["month"])}</span>'
            f'<b>{e(x["title"])}</b><span class="sts">{e(x["summary"])}</span>'
            f'<span class="gvmore"><span data-t="seesh">See the show</span><span class="gvarr" aria-hidden="true">→</span></span></div></a>')

def show_page(x):
    rows = [('Usually held', x['month'])] + list(x['facts']) + [('How models get in', x['casting'])]
    facts = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in rows)
    langs = ''.join(f'<div class="body story gb" data-gl="{_l}" lang="{_l}" hidden>{x["html_" + _l]}</div>' for _l in ('si', 'ta') if x.get('html_' + _l))
    others = [o for o in SHOWS if o['slug'] != x['slug']][:3]
    site_btn = (f'<a class="btn pill" href="{e(x["website"])}" target="_blank" rel="noopener"><span data-t="offsrc">Official page or news</span><span class="arr" aria-hidden="true">↗</span></a>') if x.get('website') else ''
    return (f'<main>\n<section class="band sthero">\n <div class="wrap sthw">\n  <div class="sthtx">\n'
            f'   <a class="crumb" href="/fashion-shows/" data-t="backfs">\u2190 All fashion shows</a>\n'
            f'   <p class="eyebrow" data-t="fsy">Fashion show</p>\n'
            f'   <h1>{e(x["title"])}</h1>\n   <p class="lede">{e(x["summary"])}</p>\n  </div>\n  {show_art(x, big=True)}\n </div>\n</section>\n'
            f'<section class="band">\n<article class="article starticle">\n <aside class="qf"><h2 data-t="qfacts">Quick facts</h2><dl>{facts}</dl></aside>\n'
            f' <div class="body story gb" data-gl="en">{x["html"]}</div>{langs}\n'
            f' <div class="shacts"><a class="btn pill cta" href="/opportunities/"><span data-t="seecalls">See open casting calls</span><span class="arr" aria-hidden="true">→</span></a>{site_btn}</div>\n'
            f' <p class="note2"><span data-t="upd">Last updated</span>: {e(x["updated"])}</p>\n</article>\n</section>\n'
            f'<section class="band alt"><div class="wrap"><div class="head"><div><h2 data-t="morefs">More fashion shows</h2></div></div>'
            f'<div class="stgrid">{"".join(show_card(o) for o in others)}</div></div></section>\n</main>\n')

for x in SHOWS:
    path = f'/fashion-shows/{x["slug"]}/'
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": x['title'], "description": x['description'],
          "inLanguage": "en", "dateModified": x['updated'], "mainEntityOfPage": SITE + path,
          "publisher": {"@type": "Organization", "name": "Model Map LK", "url": SITE + "/"}}
    write(path.strip('/') + '/index.html', page(path, f'{x["title"]}: dates, designers and model castings | Model Map LK', x['description'], show_page(x), ld))

_fsq = [(f'When is {x["title"]}?', e(f'{x["title"]} is usually held in {x["month"]}. {x["summary"]}')) for x in SHOWS]
FSFAQ, FSLD = faq(_fsq, 'Fashion show dates')
fs_body = (f'<main>\n<section class="band sthero stix">\n <div class="wrap">\n  <p class="eyebrow" data-t="fsy2">Fashion shows</p>\n'
           f'  <h1 data-t="fsh1">Fashion shows in Sri Lanka</h1>\n'
           f'  <p class="lede" data-t="fsl">The big runways, when they usually happen, who runs them and how models get picked. Every fact sourced.</p>\n'
           f' </div>\n</section>\n<section class="band">\n <div class="wrap">\n  <div class="stgrid">{"".join(show_card(x) for x in SHOWS)}</div>\n'
           f'  <div class="shnote"><p data-t="fsn">When a show opens a model casting, we list it on the Opportunities page.</p>'
           f'<a class="btn pill cta" href="/opportunities/"><span data-t="seecalls">See open casting calls</span><span class="arr" aria-hidden="true">→</span></a></div>\n </div>\n</section>\n'
           f'{FSFAQ}\n</main>\n')
_fsld = {"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "name": "Fashion shows in Sri Lanka", "url": SITE + "/fashion-shows/",
         "hasPart": [{"@type": "Article", "headline": x['title'], "url": f"{SITE}/fashion-shows/{x['slug']}/"} for x in SHOWS]}] + ([{k: v for k, v in FSLD.items() if k != '@context'}] if isinstance(FSLD, dict) else [])}
write('fashion-shows/index.html', page('/fashion-shows/', 'Fashion Shows in Sri Lanka: CFW, MBFW, Dates & Castings | Model Map LK',
      'Fashion shows in Sri Lanka: Colombo Fashion Week, Mercedes-Benz Fashion Week Sri Lanka and more. When they happen, who runs them and how models get cast.', fs_body, _fsld))
_fspromo = (f'<section class="band alt"><div class="wrap"><div class="head"><div><h2 data-t="fsy2">Fashion shows</h2><p class="soft" data-t="fsl">{e(T["en"]["fsl"])}</p></div>'
            f'<a class="btn pill" href="/fashion-shows/"><span data-t="allfs">All fashion shows</span><span class="arr" aria-hidden="true">→</span></a></div>'
            f'<div class="stgrid">{"".join(show_card(o) for o in SHOWS[:3])}</div></div></section>') if SHOWS else ''
write('opportunities/index.html', page('/opportunities/', 'Open Pageant & Model Casting Calls in Sri Lanka | Model Map LK',
      'Open pageant applications, auditions and model castings in Sri Lanka, plus the national pageant organisers to follow. Checked and removed when they close.', opp.replace('</main>', _fspromo + '\n</main>', 1)))

_stpromo = (f'<section class="band"><div class="wrap"><div class="head"><div><h2 data-t="sey">Stories</h2><p class="soft" data-t="sl">{e(T["en"]["sl"])}</p></div>'
            f'<a class="btn pill" href="/stories/"><span data-t="allst">All stories</span><span class="arr" aria-hidden="true">→</span></a></div>'
            f'<div class="stgrid">{"".join(story_card(o) for o in LIVE_STORIES[:3])}</div></div></section>') if LIVE_STORIES else ''
# guides index
gi = f'''<main>
<section class="band phero" style="--bgimg:url(/img/bg/guides.jpg)">
<div class="wrap">
 <div class="head"><div>{h1("sh", "Starting out")}<p class="soft" data-t="ss">{e(T["en"]["ss"])}</p></div></div>
 {steps_html()}
</div>
</section>
<section class="band alt">
<div class="wrap">
 <div class="head"><div><h2 data-t="ah">Guides</h2><p class="soft" data-t="as">{e(T["en"]["as"])}</p></div></div>
 {glist(GUIDES)}
</div>
</section>
{_stpromo}
{_fspromo}
</main>
'''
write('guides/index.html', page('/guides/', 'How to Become a Model in Sri Lanka: Guides | Model Map LK',
      'Free guides for new models in Sri Lanka: starting steps, modelling scam warning signs, digitals, portfolios, comp cards and castings.', gi))

# 404
nf = '''<main><section class="band"><div class="wrap notlisted"><h1 style="font-size:clamp(34px,4.6vw,52px)">Page not found</h1>
<p>This page doesn't exist. Try the directory or the guides.</p><a class="btn" href="/">Go to the homepage</a></div></section></main>
'''
write('404.html', page('/404.html', 'Page not found | Model Map LK', 'This page could not be found.', nf))

# images
if os.path.isdir(os.path.join(ROOT, 'src/img')):
    shutil.copytree(os.path.join(ROOT, 'src/img'), os.path.join(OUT, 'img'))

# listing profile pages
from urllib.parse import quote
IC = {
 'website': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/>',
 'instagram': '<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1" fill="currentColor"/>',
 'facebook': '<path d="M14 8h2.5V4.5H14A3.5 3.5 0 0 0 10.5 8v2.5H8V14h2.5v6.5H14V14h2.5l.5-3.5h-3V8.5c0-.3.2-.5.5-.5z"/>',
 'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
 'email': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5L12 13l8.5-6.5"/>',
 'address': '<path d="M12 21s7-6.2 7-12a7 7 0 0 0-14 0c0 5.8 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 'hours': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
}
def ic(k):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{IC[k]}</svg>'

def contact_card(d):
    c = d.get('contact') or {}
    rows = ''
    if c.get('phone'):
        dg = re.sub(r'\D', '', c['phone'])
        tel = '+' + dg if dg.startswith('94') else '+94' + dg.lstrip('0')
        rows += f'<a class="crow" href="tel:{tel}">{ic("phone")}<span><small>Phone</small>{e(c["phone"])}</span></a>'
    if c.get('email'):
        rows += f'<a class="crow" href="mailto:{e(c["email"])}">{ic("email")}<span><small>Email</small>{e(c["email"])}</span></a>'
    if c.get('website'):
        host = re.sub(r'^https?://(www\.)?', '', c['website']).rstrip('/')
        rows += f'<a class="crow" href="{e(c["website"])}" target="_blank" rel="noopener">{ic("website")}<span><small>Website</small>{e(host)}</span></a>'
    if c.get('instagram'):
        h = '@' + c['instagram'].rstrip('/').split('/')[-1]
        rows += f'<a class="crow" href="{e(c["instagram"])}" target="_blank" rel="noopener">{ic("instagram")}<span><small>Instagram</small>{e(h)}</span></a>'
    if c.get('facebook'):
        rows += f'<a class="crow" href="{e(c["facebook"])}" target="_blank" rel="noopener">{ic("facebook")}<span><small>Facebook</small>{e(d["name"])}</span></a>'
    if c.get('address'):
        rows += f'<a class="crow" href="https://www.google.com/maps/search/?api=1&query={quote(d["name"] + ", " + c["address"] + ", Sri Lanka")}" target="_blank" rel="noopener">{ic("address")}<span><small>Address</small>{e(c["address"])}</span></a>'
    if c.get('hours'):
        rows += f'<div class="crow">{ic("hours")}<span><small>Hours</small>{e(c["hours"])}</span></div>'
    ask = quote(f'Hi Model Map LK, I would like to contact {d["name"]}.')
    upd = quote(f'Hi Model Map LK, I would like to update the listing for {d["name"]}.')
    return (f'<aside class="ccard" id="contact"><p class="eyebrow"><span data-t="cth">Contact</span></p>{rows}'
            f'<a class="cpill wa wide" href="{WA}?text={ask}" target="_blank" rel="noopener">{WA_SVG}<span data-t="askmm">Ask Model Map LK</span></a>'
            f'<a class="cupd" href="{WA}?text={upd}" target="_blank" rel="noopener" data-t="ownbiz">Is this your business? Update this listing</a></aside>')

CHECKS = ['Visit their office or studio, or meet in a public place, before you sign anything.',
          'Ask exactly what any fee covers, and get it in writing. Real agencies earn from bookings, not big sign-up fees.',
          'Ask which clients and models they have worked with, and check their social pages.',
          'Bring a parent or guardian if you are under 18.',
          'Never send revealing photos. Digitals are simple, clothed and natural.']

def enquiry_card(d):
    msg = quote(f'Hi Model Map LK, I would like to join a course at {d["name"]}.')
    return f'''<aside class="ccard enq" id="enquire"><p class="eyebrow"><span data-t="enqh">Enquire about courses</span></p>
 <p class="enqp"><span data-t="enqp">Send your details and Model Map LK will connect you with</span> <b>{e(d["name"])}</b>. <span data-t="enqfree">Free for students.</span></p>
 <form class="eform w3f" action="https://api.web3forms.com/submit" method="POST">
  <input type="hidden" name="access_key" value="{KEY}">
  <input type="hidden" name="subject" value="Course enquiry: {e(d["name"])}">
  <input type="hidden" name="from_name" value="Model Map LK enquiries">
  <input type="hidden" name="academy" value="{e(d["name"])}">
  <input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
  <div class="efields">
   <label class="ef"><input name="name" required autocomplete="name" placeholder=" "><span data-t="en1">Your name</span></label>
   <label class="ef"><input name="phone" type="tel" required autocomplete="tel" placeholder=" "><span data-t="en2">Phone or WhatsApp</span></label>
   <div class="erow">
    <label class="ef"><input name="age" type="number" min="5" max="80" required inputmode="numeric" placeholder=" "><span data-t="en3">Age</span></label>
    <label class="ef"><input name="city" autocomplete="address-level2" placeholder=" "><span data-t="en5">City</span></label>
   </div>
   <div class="guard" hidden>
    <p class="gnote"><span class="gi" aria-hidden="true">✦</span><span data-t="gnote">Under 18? We'll contact your parent or guardian first.</span></p>
    <label class="ef"><input name="guardian" placeholder=" " autocomplete="off"><span data-t="en4">Parent or guardian name and phone</span></label>
   </div>
   <label class="ef"><textarea name="message" rows="3" placeholder=" "></textarea><span data-t="en6">Message (optional)</span></label>
  </div>
  <button class="btn pill cta esend" type="submit"><span data-t="en7">Send enquiry</span><span class="arr" aria-hidden="true">→</span></button>
  <p class="enqnote"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7 3v5c0 5-3.2 8.6-7 10-3.8-1.4-7-5-7-10V6z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/></svg><span data-t="enqnote">We only share your details with this academy, to arrange your course.</span></p>
  <p class="fmsg" role="status"></p>
 </form>
 <div class="edone" hidden><span class="edic" aria-hidden="true">✓</span><b data-t="eokh">Enquiry sent</b><p data-t="eok">Thank you! We will contact you soon.</p><button class="cupd eagain" type="button" data-t="eagain">Send another enquiry</button></div>
 <a class="cpill wa wide" href="{WA}?text={msg}" target="_blank" rel="noopener">{WA_SVG}<span data-t="enqwa">Or WhatsApp us</span></a>
</aside>'''

def map_block(d):
    c = d.get('contact') or {}
    if not c.get('address'):
        return ''
    place = c['address'] + ', Sri Lanka'
    q = quote(place)
    return (f'<h2 data-t="locx">Location</h2><div class="mapc"><iframe title="Map showing {e(d["name"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" '
            f'src="https://maps.google.com/maps?q={q}&z=14&output=embed"></iframe>'
            f'<div class="mapbar"><span>{ic("address")}<b>{e(c.get("address") or d["city"])}</b></span>'
            f'<a class="btn pill cta" href="https://www.google.com/maps/dir/?api=1&destination={q}" target="_blank" rel="noopener"><span data-t="getdir">Get directions</span><span class="arr" aria-hidden="true">↗</span></a></div></div>'
            f'<p class="mapnote" data-t="mapnote">Map location is approximate. Confirm the exact address with the business before you visit.</p>')

def listing_page(d):
    is_ph = d['type'] == 'photo'
    rank = d.get('rank')
    same = [o for o in LIST if o['type'] == d['type'] and o is not d][:4]
    kind = {'agency': 'agencies', 'academy': 'academies', 'photo': 'photographers', 'designer': 'designers'}[d['type']]
    badges = ('<span class="badge">✓ <span data-t="ok">Checked</span></span>' if d.get('checked') else '')
    if rank:
        badges += f'<span class="badge rk">No. {rank} <span data-t="rk_{d["type"]}">in our {kind} list</span></span>'
    c = d.get('contact') or {}
    acts = ''
    if c.get('website'):
        acts += f'<a class="btn pill cta" href="{e(c["website"])}" target="_blank" rel="noopener"><span data-t="visitsite">Visit website</span><span class="arr" aria-hidden="true">↗</span></a>'
    if c.get('instagram'):
        acts += f'<a class="cpill" href="{e(c["instagram"])}" target="_blank" rel="noopener">{ic("instagram")}<span>Instagram</span></a>'
    if d['type'] == 'academy':
        acts = '<a class="btn pill cta" href="#enquire"><span data-t="enqbtn">Enquire about this course</span><span class="arr" aria-hidden="true">→</span></a>'
    if not acts:
        acts = f'<a class="cpill wa" href="{WA}?text={quote("Hi Model Map LK, I would like to contact " + d["name"] + ".")}" target="_blank" rel="noopener">{WA_SVG}<span data-t="askmm">Ask Model Map LK</span></a>'
    about = ''.join(f'<p>{e(p)}</p>' for p in d.get('about') or [d['description']])
    rel = ''
    if d.get('related_titleholder'):
        tc = next((x for x in CROWNS if x['slug'] == d['related_titleholder']), None)
        if tc:
            rel = (f'<a class="relth" href="/titleholders/{tc["slug"]}/">' + (f'<img src="{e(tc["photo"])}" alt="" loading="lazy">' if tc.get('photo') else '')
                   + f'<span><small data-t="trainedhere">Trained here</small><b>{e(tc["name"])}</b><span>{e(tc["title"])} {tc["year"]}</span></span><span class="tarr" aria-hidden="true">→</span></a>')
    news = ''
    if d.get('news'):
        news = '<h2 data-t="inthenews">Sources &amp; press</h2><ul class="news">' + ''.join(
            f'<li><a href="{e(n["url"])}" target="_blank" rel="noopener"><span>{e(n["title"])}</span><span aria-hidden="true">↗</span></a></li>' for n in d['news']) + '</ul>'
    if d.get('shows'):
        _sb = {x['slug']: x for x in SHOWS}
        news += '<h2 data-t="shownat">Shown at</h2><ul class="news">' + ''.join(
            f'<li><a href="/fashion-shows/{s}/"><span>{e(_sb[s]["title"])}</span><span aria-hidden="true">→</span></a></li>' for s in d['shows'] if s in _sb) + '</ul>'
    checks = ''.join(f'<li><span class="gck">{chk}</span><span>{e(x)}</span></li>' for x in CHECKS)
    body = f'''<main>
<section class="band phero lphero" style="--bgimg:url(/img/bg/ambient.jpg)">
<div class="wrap">
 <a class="crumb" href="/agencies/#{d["type"]}">← <span data-t="backdir">Back to the directory</span></a>
 <div class="lpgrid">
  {org_logo(d, "xl")}
  <div>
   <p class="eyebrow"><span data-t="{d["type"]}">{TYPE_EN[d["type"]]}</span><span>· {e(d["city"])}</span></p>
   <h1>{e(d["name"])}</h1>
   <p class="lede">{e(d["description"])}</p>
   <div class="lpbadges">{badges}</div>
   <div class="lpacts">{acts}</div>
  </div>
 </div>
</div>
</section>
<section class="band" style="padding-top:clamp(28px,4vw,48px)">
<div class="wrap lpbody">
 <article class="lparticle">
  <h2 data-t="aboutx">About</h2>{about}{rel}
  {'' if is_ph and not (d.get('contact') or {}).get('address') else map_block(d)}
  {'' if is_ph else '<h2 data-t="beforej">Before you join</h2><ul class="lpchecks">' + checks + '</ul>'}
  {news}
  {'' if is_ph else '<p class="note2">Written by Model Map LK from public sources and our own experience. Details can change, so always confirm with the business directly.</p>'}
 </article>
 {enquiry_card(d) if d['type'] == 'academy' else contact_card(d)}
</div>
</section>
{'<div class="fcta" id="fcta"><a class="btn pill cta" href="#enquire"><span data-t="enqbtn">Enquire about this course</span><span class="arr" aria-hidden="true">↓</span></a></div>' if d['type'] == 'academy' else '<div class="fcta" id="fcta"><a class="btn pill cta" href="#contact"><span data-t="seect">See contact details</span><span class="arr" aria-hidden="true">↓</span></a></div>'}
<section class="band alt">
<div class="wrap">
 <div class="head"><div><h2>More {kind}</h2></div></div>
 <div class="grid">{"".join(org_card(o) for o in same)}</div>
</div>
</section>
</main>
'''
    ld = {"@context": "https://schema.org", "@type": "LocalBusiness" if c.get('address') else "Organization", "name": d['name'],
          "description": d['description'], "url": SITE + f'/agencies/{d["slug"]}/'}
    if c.get('website'): ld['sameAs'] = [u for u in [c.get('website'), c.get('instagram'), c.get('facebook')] if u]
    if c.get('address'): ld['address'] = {"@type": "PostalAddress", "streetAddress": c['address'], "addressCountry": "LK"}
    if c.get('phone') and d['type'] != 'academy': ld['telephone'] = c['phone']
    where = f' in {d["city"]}' if d['city'] != 'Sri Lanka' else ''
    has_map = bool(c.get('address'))
    if d['type'] == 'agency':
        title = f'{d["name"]} – Contact' + (', Location' if has_map else '') + ' & How to Join | Model Map LK'
        lead = f'{d["name"]}{where}: ' + ('address, map and contact details' if has_map else 'contact details') + ', and what to know before you approach them as a new model.'
    elif d['type'] == 'academy':
        title = f'{d["name"]} – Courses, Contact' + (' & Location' if has_map else '') + ' | Model Map LK'
        lead = f'{d["name"]}{where}: what the courses cover, ' + ('where to find them, ' if has_map else '') + 'and how to send an enquiry.'
    else:
        title = f'{d["name"]} – Portfolio Shoots & Contact | Model Map LK'
        lead = f'{d["name"]}{where}: see their work, the kind of shoots they do, and how to book a portfolio shoot as a model.'
    desc = lead if len(lead) <= 158 else lead[:155].rsplit(' ', 1)[0] + '…'
    write(f'agencies/{d["slug"]}/index.html', page(f'/agencies/{d["slug"]}/', title, desc, body, ld))

for d in LIST:
    listing_page(d)

# assets
write('assets/site.css', rd('src/site.css'))
SEARCH = ([{'l': 'Modelling agencies', 'k': 'Page', 'u': '/agencies/#agency'}, {'l': 'Academies & training', 'k': 'Page', 'u': '/agencies/#academy'},
           {'l': 'Photographers & studios', 'k': 'Page', 'u': '/agencies/#photo'}, {'l': "Sri Lanka's titleholders", 'k': 'Page', 'u': '/titleholders/'},
           {'l': 'Skin, hair & grooming', 'k': 'Page', 'u': '/grooming/'}, {'l': 'All guides', 'k': 'Page', 'u': '/guides/'}]
          + [{'l': d['name'], 'k': TYPE_EN[d['type']], 'x': d['city'], 'u': f"/agencies/{d['slug']}/"} for d in LIST]
          + [{'l': c['name'], 'k': 'Titleholder', 'x': f"{c['title']} {c['year']}", 'u': f"/titleholders/{c['slug']}/"} for c in CROWNS]
          + [{'l': g['title'], 'k': 'Guide', 'u': f"/guides/{g['slug']}/"} for g in GUIDES]
          + [{'l': city, 'k': 'City', 'u': '/agencies/?q=' + city} for city in sorted({d['city'] for d in LIST}) if city != 'Sri Lanka'])
write('assets/site.js', rd('src/site.js.tpl').replace('__T__', json.dumps(T, ensure_ascii=False)).replace('__S__', json.dumps(SEARCH, ensure_ascii=False)))

# ---------- Sinhala / Tamil pages (real URLs Google can index) ----------
LOCAL = {  # English path -> (file, {lang: (title, description key)})
 '/': ('index.html', {'si': ('Model Map LK: ශ්‍රී ලංකාවේ නිරූපණ ආයතන, ඇකඩමි සහ මාර්ගෝපදේශ', 'sub'),
                      'ta': ('Model Map LK: இலங்கை மாடலிங் நிறுவனங்கள் & வழிகாட்டிகள்', 'sub')}),
 '/agencies/': ('agencies/index.html', {'si': ('ශ්‍රී ලංකාවේ නිරූපණ ආයතන සහ ඇකඩමි | Model Map LK', 'ds'),
                                        'ta': ('இலங்கையில் மாடலிங் நிறுவனங்கள் மற்றும் அகாடமிகள் | Model Map LK', 'ds')}),
 '/titleholders/': ('titleholders/index.html', {'si': ('ශ්‍රී ලංකාවේ රූ රැජිනියන් සහ කිරුළ දිනූවන් | Model Map LK', 'ts'),
                                                'ta': ('இலங்கையின் அழகிப் போட்டி பட்டம் வென்றவர்கள் | Model Map LK', 'ts')}),
 '/guides/': ('guides/index.html', {'si': ('ශ්‍රී ලංකාවේ මොඩල් කෙනෙකු වන්නේ කෙසේද: මාර්ගෝපදේශ | Model Map LK', 'ss'),
                                    'ta': ('இலங்கையில் மாடலாக மாறுவது எப்படி: வழிகாட்டிகள் | Model Map LK', 'ss')}),
}
LANGS = ['en', 'si', 'ta']
def lurl(path, l): return path if l == 'en' else f'/{l}{path}'
def tget(l, k):
    v = T[l]
    for p in k.split('.'):
        if isinstance(v, list): v = v[int(p)] if p.isdigit() and int(p) < len(v) else None
        elif isinstance(v, dict): v = v.get(p)
        else: v = None
        if v is None: return None
    return v if isinstance(v, str) else None

def alternates(path):
    s = ''.join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{lurl(path, l)}">\n' for l in LANGS)
    return s + f'<link rel="alternate" hreflang="x-default" href="{SITE}{path}">\n'

def langlinks(html, path):
    for l in LANGS:
        html = html.replace(f'data-l="{l}"', f'data-l="{l}" data-href="{lurl(path, l)}"', 1)
    return html

def localize(html, path, l, title, dkey):
    def rep_t(m):
        v = tget(l, m.group(3))
        return m.group(1) + (e(v) if v is not None else m.group(4)) + m.group(5)
    html = re.sub(r'(<(\w+)\b[^>]*?\bdata-t="([^"]+)"[^>]*>)([^<]*)(</\2>)', rep_t, html)
    def rep_ph(m):
        v = tget(l, m.group(2))
        return m.group(0) if v is None else re.sub(r'placeholder="[^"]*"', f'placeholder="{e(v)}"', m.group(0))
    html = re.sub(r'<input\b[^>]*?\bdata-ph="([^"]*)"[^>]*>', lambda m: rep_ph(type("M", (), {"group": lambda s, i=0: m.group(0) if i == 0 else m.group(1)})()), html)
    html = html.replace('<html lang="en">', f'<html lang="{l}">', 1)
    desc = tget(l, dkey) or ''
    html = re.sub(r'<title>.*?</title>', f'<title>{e(title)}</title>', html, count=1)
    html = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(desc), html, count=1)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(title), html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(desc), html, count=1)
    html = re.sub(r'(<meta name="twitter:description" content=")[^"]*', lambda m: m.group(1) + e(desc), html, count=1)
    html = re.sub(r'(<meta name="twitter:title" content=")[^"]*', lambda m: m.group(1) + e(title), html, count=1)
    html = re.sub(r'(<meta property="og:image:alt" content=")[^"]*', lambda m: m.group(1) + e(title), html, count=1)
    html = html.replace('<meta property="og:locale" content="en_LK">', f'<meta property="og:locale" content="{l}_LK">\n<meta property="og:locale:alternate" content="en_LK">', 1)
    html = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}{lurl(path, l)}">', html, count=1)
    html = html.replace(f'content="{SITE}{path}">', f'content="{SITE}{lurl(path, l)}">', 1)  # og:url
    def rep_href(m):
        p = m.group(1)
        if p in LOCAL: return f'href="{lurl(p, l)}{m.group(2) or ""}"'
        return m.group(0)
    html = re.sub(r'(?<![\w-])href="(/(?:agencies/|titleholders/|guides/)?)([#?][^"]*)?"', rep_href, html)
    html = html.replace('action="/agencies/"', f'action="{lurl("/agencies/", l)}"')
    return html

for path, (rel, langs) in LOCAL.items():
    base = PAGES[rel].replace('<link rel="canonical"', alternates(path) + '<link rel="canonical"', 1)
    base = langlinks(base, path)
    base = base.replace('<meta property="og:locale" content="en_LK">', '<meta property="og:locale" content="en_LK">\n<meta property="og:locale:alternate" content="si_LK">\n<meta property="og:locale:alternate" content="ta_LK">', 1)
    write(rel, base)
    for l, (title, dkey) in langs.items():
        write(f'{l}/{rel}', localize(base, path, l, title, dkey))

# sitemap + robots
today = datetime.date.today().isoformat()
urls = [('/', today), ('/about/', today), ('/opportunities/', today), ('/agencies/', today), ('/titleholders/', today), ('/grooming/', today), ('/guides/', today)] + [(f'/guides/{g["slug"]}/', g['updated']) for g in GUIDES] + [('/stories/', today)] + [(f'/stories/{x["slug"]}/', x['updated']) for x in LIVE_STORIES] + [('/fashion-shows/', today)] + [(f'/fashion-shows/{x["slug"]}/', x['updated']) for x in SHOWS] + [(f'/titleholders/{c["slug"]}/', today) for c in CROWNS] + [(f'/agencies/{d["slug"]}/', today) for d in LIST] + [(lurl(p, l), today) for p in LOCAL for l in ('si', 'ta')]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in urls) + '</urlset>\n'
write('sitemap.xml', sm)
_bots = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot', 'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'Bingbot', 'meta-externalagent', 'CCBot']
write('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /drafts/\n\n' + ''.join(f'User-agent: {x}\nAllow: /\n\n' for x in _bots) + f'Sitemap: {SITE}/sitemap.xml\n')
def _l(d): return f"- [{d['name']}]({SITE}/agencies/{d['slug']}/): {d['description']}" + (f" Location: {d['contact']['address']}." if (d.get('contact') or {}).get('address') else '')
_llms = f"""# Model Map LK

> Model Map LK ({SITE}) is a free, independent guide and directory for modelling in Sri Lanka, in English, Sinhala and Tamil. It lists modelling agencies, modelling academies and photographers, Sri Lankan pageant titleholders, open pageant and casting calls, and beginner guides on how to become a model in Sri Lanka.

Contact: modelmaplk@gmail.com, +94 76 999 3467 (WhatsApp).

## Main pages
- [Modelling agencies, academies and photographers in Sri Lanka]({SITE}/agencies/)
- [Open pageant and casting calls in Sri Lanka]({SITE}/opportunities/)
- [Sri Lankan pageant titleholders (Miss, Mr and Mrs Sri Lanka)]({SITE}/titleholders/)
- [How to become a model in Sri Lanka: guides]({SITE}/guides/)
- [Grooming tips for models]({SITE}/grooming/)
- [About Model Map LK]({SITE}/about/)

## Modelling agencies in Sri Lanka
""" + "\n".join(_l(d) for d in _ofType('agency')) + """

## Modelling academies in Sri Lanka
""" + "\n".join(_l(d) for d in _ofType('academy')) + """

## Photographers for models in Sri Lanka
""" + "\n".join(_l(d) for d in _ofType('photo')) + """

## Fashion designers who work with models in Sri Lanka
""" + "\n".join(_l(d) for d in _ofType('designer')) + """

## Fashion shows in Sri Lanka
""" + "\n".join(f"- [{x['title']}]({SITE}/fashion-shows/{x['slug']}/): {x['summary']}" for x in SHOWS) + """

## Sri Lankan titleholders
""" + "\n".join(f"- [{c['name']}]({SITE}/titleholders/{c['slug']}/): {_tt(c)}" for c in sorted(CROWNS, key=lambda c: -int(c['year']))) + """

## Guides
""" + "\n".join(f"- [{g['title']}]({SITE}/guides/{g['slug']}/): {g['description']}" for g in GUIDES) + "\n" + (("\n## Stories\n" + "\n".join(f"- [{x['title']}]({SITE}/stories/{x['slug']}/): {x['description']}" for x in LIVE_STORIES) + "\n") if LIVE_STORIES else "")
write('llms.txt', _llms)

print(f'Built {len(urls) + 1} pages into site/ ({len(GUIDES)} guides, {len(LIST)} listings, {len(CROWNS)} titleholders)')
