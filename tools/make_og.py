"""Builds social share images (1200x630) in src/img/og/. Run: python3 tools/make_og.py"""
import json, os, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
ROOT = os.path.join(os.path.dirname(__file__), '..')
IMG = os.path.join(ROOT, 'src', 'img'); OUT = os.path.join(IMG, 'og'); os.makedirs(OUT, exist_ok=True)
W, H = 1200, 630
SERIF = '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'; SERIF_I = '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F = lambda p, s: ImageFont.truetype(p, s)
INK, BG, ACC, GOLD = '#17110F', '#F7F3EE', '#8E1230', '#E9D6A8'

def fit(im, w, h, fy=.2):
    r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l = (im.width - w) // 2; t = int((im.height - h) * fy); return im.crop((l, t, l + w, t + h))

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def brand(d, x, y, dark=True):
    f = F(SERIF, 34); c = '#fff' if dark else INK
    d.text((x, y), 'Model Map', font=f, fill=c); d.text((x + d.textlength('Model Map ', font=f), y), 'LK', font=F(SERIF_I, 34), fill=GOLD if dark else ACC)

def card(key, img, title, kicker, fy=.2, img_w=520):
    c = Image.new('RGB', (W, H), '#120E0D'); d = ImageDraw.Draw(c)
    if img is not None:
        p = fit(img, img_w, H, fy); c.paste(p, (W - img_w, 0))
        g = ImageOps.mirror(Image.linear_gradient('L').rotate(90).resize((180, H))); c.paste(Image.new('RGB', (180, H), '#120E0D'), (W - img_w, 0), g)
    brand(d, 64, 56)
    d.text((64, 200), kicker.upper(), font=F(SANS_B, 20), fill=GOLD)
    tw = W - img_w - 120 if img is not None else W - 128
    size = 66
    while True:
        f = F(SERIF, size); lines = wrap(d, title, f, tw)
        if len(lines) <= 3 or size <= 40: break
        size -= 4
    y = 240
    for ln in lines[:4]: d.text((64, y), ln, font=f, fill='#fff'); y += int(size * 1.12)
    d.text((64, H - 78), 'modelmap.lk', font=F(SANS, 24), fill='#b8aca4')
    d.line((64, H - 96, 140, H - 96), fill=ACC, width=3)
    c.save(os.path.join(OUT, key + '.jpg'), 'JPEG', quality=82, optimize=True, progressive=True)

def logo_img(d):
    s = 520; bgc = Image.new('RGB', (520, H), d.get('logo_bg') or d.get('color') or '#333')
    if d.get('logo'):
        lg = Image.open(os.path.join(IMG, d['logo'].replace('/img/', ''))).convert('RGB')
        lg = ImageOps.fit(lg, (380, 380)); m = Image.new('L', (380, 380), 0); ImageDraw.Draw(m).ellipse((0, 0, 379, 379), fill=255)
        bgc.paste(lg, (70, 125), m)
    else:
        dd = ImageDraw.Draw(bgc); ini = ''.join(w[0] for w in d['name'].split()[:2]).upper()
        dd.text((260, 315), ini, font=F(SERIF, 160), fill='#fff', anchor='mm')
    return bgc

jl = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
L = jl('data/listings.json'); C = jl('data/titleholders.json')
ph = lambda rel: Image.open(os.path.join(IMG, rel.replace('/img/', ''))).convert('RGB')
TYPE = {'agency': 'Agency', 'academy': 'Academy', 'photo': 'Photographer'}

card('home', ph('/img/titleholders/nimhara-sasindi.jpg'), 'The home of modelling in Sri Lanka', 'Agencies · Titleholders · Guides')
card('agencies', ph('/img/covers/agencies.jpg'), 'Modelling agencies & academies in Sri Lanka', 'The directory', .5, 560)
card('titleholders', ph('/img/titleholders/nishadi-ekanayake.jpg'), "Sri Lanka's titleholders", 'Pageants')
card('guides', ph('/img/covers/types.jpg'), 'How to become a model in Sri Lanka', 'Free guides', .3, 560)
card('grooming', ph('/img/grooming/style.jpg'), 'Skin, hair & grooming for models', 'Grooming', .2)
for c in C:
    slug = c.get('slug') or re.sub(r'[^a-z0-9]+', '-', c['name'].lower()).strip('-')
    card('titleholders-' + slug, ph(c['photo']) if c.get('photo') else None, c['name'], f"{c['title']} {c['year']}", .12)
for d in L:
    slug = re.sub(r'[^a-z0-9]+', '-', d['name'].lower()).strip('-')
    card('agencies-' + slug, logo_img(d), d['name'], f"{TYPE[d['type']]} · {d['city']}")
COV = {'scam': 'scam', 'digital': 'digitals', 'portfolio': 'portfolio', 'comp-card': 'comp-card', 'casting': 'casting', 'become': 'become'}
for f in sorted(os.listdir(os.path.join(ROOT, 'content', 'guides'))):
    if not f.endswith('.md'): continue
    slug = f[:-3]; txt = open(os.path.join(ROOT, 'content', 'guides', f), encoding='utf-8').read()
    m = re.search(r'^title:\s*"?(.+?)"?\s*$', txt, re.M); title = m.group(1) if m else slug
    cv = next((v for k, v in COV.items() if k in slug), None)
    card('guides-' + slug, ph(f'/img/covers/{cv}.jpg') if cv else None, title, 'Guide', .3, 560)
print('og images:', len(os.listdir(OUT)))
