"""Builds the guide/step cover images in src/img/covers/ from photos already on the site.
Run: python3 tools/make_covers.py"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageEnhance
import random, os
R = os.path.join(os.path.dirname(__file__), '..', 'src', 'img')
OUT = os.path.join(R, 'covers'); os.makedirs(OUT, exist_ok=True)
W, H = 1200, 800
SERIF = '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'
SERIF_I = '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SANS_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
F = lambda p, s: ImageFont.truetype(p, s)
def ph(rel): return Image.open(os.path.join(R, rel)).convert('RGB')
TH = {k: f'titleholders/{k}.jpg' for k in ['nimhara-sasindi','nishadi-ekanayake','megha-sooriyaarachchi','akesh-munasinghe','vishmitha-divyanja','anudi-gunasekara','sabina-yousaf','lihasha-lindsay-white']}
G = {k: f'grooming/{k}.jpg' for k in ['skin','hair','body','style']}

def fit(im, w, h, fy=.25):
    r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    l = (im.width - w) // 2; t = int((im.height - h) * fy); return im.crop((l, t, l + w, t + h))

def bg(c1, c2, src=None, blur=40, op=.35):
    base = Image.new('RGB', (W, H), c1)
    g = Image.linear_gradient('L').rotate(-35, expand=True).resize((W, H))
    base = Image.composite(Image.new('RGB', (W, H), c2), base, g)
    if src:
        b = fit(ph(src), W, H).filter(ImageFilter.GaussianBlur(blur))
        base = Image.blend(base, b, op)
    return base

def shadow_paste(canvas, card, xy, angle=0, rad=26, off=(0, 18), alpha=110):
    card = card.convert('RGBA').rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', (card.width + 120, card.height + 120), (0, 0, 0, 0))
    m = card.split()[3].point(lambda v: alpha if v else 0)
    sh.paste((0, 0, 0, 255), (60, 60), m)
    sh = sh.filter(ImageFilter.GaussianBlur(rad))
    canvas.paste(sh, (xy[0] - 60 + off[0], xy[1] - 60 + off[1]), sh)
    canvas.paste(card, xy, card)

def polaroid(src, w, h, label=None, fy=.2, fs=30):
    p = Image.new('RGB', (w + 28, h + 86), '#fbf8f3'); p.paste(fit(ph(src), w, h, fy), (14, 14))
    if label:
        d = ImageDraw.Draw(p); d.text((22, h + 30), label, font=F(SERIF_I, fs), fill='#3a302c')
    return p

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    o = im.convert('RGBA'); o.putalpha(m); return o

def save(im, name):
    im.convert('RGB').save(os.path.join(OUT, name + '.jpg'), 'JPEG', quality=82, optimize=True, progressive=True); print(name)

# 1. types of modelling: four labelled panels
def types():
    c = bg('#1c1715', '#3a2c26')
    items = [(TH['megha-sooriyaarachchi'], 'Runway'), (G['body'], 'Fitness'), (TH['nishadi-ekanayake'], 'Commercial'), (G['style'], 'Editorial')]
    pw, phh, gap = 262, 600, 22; x0 = (W - (4 * pw + 3 * gap)) // 2
    for i, (s, t) in enumerate(items):
        p = fit(ph(s), pw, phh, .15)
        grad = Image.linear_gradient('L').resize((pw, phh)); p = Image.composite(Image.new('RGB', (pw, phh), '#0d0908'), p, grad.point(lambda v: int(v * .8)))
        d = ImageDraw.Draw(p); d.text((22, phh - 64), t, font=F(SERIF, 40), fill='#fff')
        d.line((22, phh - 14, 70, phh - 14), fill='#E9D6A8', width=2)
        shadow_paste(c, rounded(p, 22), (x0 + i * (pw + gap), 100 + (30 if i % 2 else 0)))
    save(c, 'types')

# 2. digitals: two clean polaroids on a soft background
def digitals():
    c = bg('#e9e2d8', '#cdbfb0', G['skin'], 50, .25)
    shadow_paste(c, polaroid(G['skin'], 330, 410, 'front · no make-up', .25), (250, 120), 6)
    shadow_paste(c, polaroid(TH['akesh-munasinghe'], 330, 410, 'natural light', .12), (640, 150), -5)
    save(c, 'digitals')

# 3. portfolio: contact sheet / photo book
def portfolio():
    c = bg('#2a1f14', '#7a5a2b')
    sheet = Image.new('RGB', (980, 640), '#121010'); d = ImageDraw.Draw(sheet)
    srcs = [G['style'], TH['nimhara-sasindi'], G['body'], TH['megha-sooriyaarachchi'], G['skin'], TH['sabina-yousaf'], G['hair'], TH['vishmitha-divyanja']]
    cw, ch = 220, 280
    for i, s in enumerate(srcs):
        x = 28 + (i % 4) * (cw + 18); y = 30 + (i // 4) * (ch + 22)
        sheet.paste(fit(ph(s), cw, ch, .15), (x, y))
        d.text((x, y + ch + 2), f'{i + 1:02d}', font=F(SANS, 13), fill='#c9a96a')
    shadow_paste(c, rounded(sheet, 10), (110, 90), -2)
    save(c, 'portfolio')

# 4. comp card mock-up (no made-up measurements)
def compcard():
    c = bg('#13281d', '#2e6b4c')
    front = Image.new('RGB', (420, 600), '#f6f1ea'); front.paste(fit(ph(G['style']), 380, 470, .1), (20, 20))
    d = ImageDraw.Draw(front); d.text((22, 506), 'YOUR NAME', font=F(SANS_B, 30), fill='#17110f'); d.text((22, 548), 'Model · Colombo', font=F(SERIF_I, 26), fill='#6e6460')
    back = Image.new('RGB', (420, 600), '#f6f1ea'); d = ImageDraw.Draw(back)
    for i, s in enumerate([G['body'], G['skin'], G['hair'], TH['akesh-munasinghe']]):
        back.paste(fit(ph(s), 182, 212, .15), (20 + (i % 2) * 198, 20 + (i // 2) * 228))
    labels = ['Height', 'Chest', 'Waist', 'Shoes', 'Hair', 'Eyes']
    for i, t in enumerate(labels):
        x = 22 + (i % 3) * 132; y = 482 + (i // 3) * 50
        d.text((x, y), t.upper(), font=F(SANS_B, 14), fill='#8e1230'); d.line((x, y + 34, x + 110, y + 34), fill='#c9bdb1', width=1)
    shadow_paste(c, front, (215, 105), 4); shadow_paste(c, back, (585, 95), -3)
    save(c, 'comp-card')

# 5. casting: polaroid board
def casting():
    c = bg('#2a1530', '#6b3a80', G['hair'], 50, .2)
    random.seed(7)
    srcs = [(TH['anudi-gunasekara'], 'No. 12'), (G['style'], 'No. 13'), (TH['lihasha-lindsay-white'], 'No. 14'), (TH['vishmitha-divyanja'], 'No. 15'), (G['skin'], 'No. 16')]
    pos = [(70, 130), (300, 70), (530, 140), (760, 80), (980, 150)]
    for (s, t), (x, y) in zip(srcs, pos):
        shadow_paste(c, polaroid(s, 200, 250, t, .15), (x - 20, y), random.uniform(-7, 7))
    save(c, 'casting')

# 6. become a model: three portrait strips, rising
def become():
    c = bg('#1a1513', '#4a3c30')
    for i, s in enumerate([TH['lihasha-lindsay-white'], TH['nimhara-sasindi'], TH['akesh-munasinghe']]):
        p = fit(ph(s), 300, 560 + i * 40, .12)
        shadow_paste(c, rounded(p, 24), (130 + i * 330, 160 - i * 40))
    d = ImageDraw.Draw(c)
    for i in range(3):
        d.text((150 + i * 330, 740 - 0), f'Step {i + 1}', font=F(SERIF_I, 30), fill='#E9D6A8')
    save(c, 'become')

# 7. scams: darkened, blurred photo behind a warning card
def scam():
    c = fit(ph(G['style']), W, H).filter(ImageFilter.GaussianBlur(10)); c = ImageEnhance.Brightness(c).enhance(.35)
    tint = Image.new('RGB', (W, H), '#5b0f22'); c = Image.blend(c, tint, .45)
    card = Image.new('RGB', (620, 360), '#fbf8f3'); d = ImageDraw.Draw(card)
    d.ellipse((40, 40, 120, 120), fill='#8e1230'); d.text((70, 48), '!', font=F(SANS_B, 52), fill='#fff')
    d.text((150, 52), 'Registration fee:', font=F(SANS, 26), fill='#6e6460'); d.text((150, 86), 'Rs 75,000 today', font=F(SANS_B, 32), fill='#17110f')
    for i, t in enumerate(['"Guaranteed work"', '"Send private photos"', '"Meet at night"']):
        d.text((48, 170 + i * 52), '✕', font=F(SANS_B, 28), fill='#b5304e'); d.text((92, 170 + i * 52), t, font=F(SERIF_I, 32), fill='#3a302c')
    shadow_paste(c, rounded(card, 26), (290, 220), -3, alpha=160)
    save(c, 'scam')

# 8. agencies: logo wall
def agencies():
    c = bg('#3d1424', '#8e1230')
    logos = sorted(set(f for f in os.listdir(os.path.join(R, 'logos'))))
    n = len(logos); cols = 4; s = 190
    for i, f in enumerate(logos):
        im = ImageOps.fit(Image.open(os.path.join(R, 'logos', f)).convert('RGB'), (s, s))
        m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).ellipse((0, 0, s - 1, s - 1), fill=255)
        o = im.convert('RGBA'); o.putalpha(m)
        x = 150 + (i % cols) * 240 + (60 if (i // cols) % 2 else 0); y = 150 + (i // cols) * 290
        shadow_paste(c, o, (x, y))
    save(c, 'agencies')

# 9-12. winners lists and male modelling: fanned year-labelled polaroids
def T(k): return f'titleholders/{k}.jpg'
def fan(name, c1, c2, items, label):
    c = bg(c1, c2, T(items[0][0]), blur=50, op=.32)
    n = len(items); pw, phh = (300, 380) if n <= 3 else (240, 320)
    step = 380 if n == 2 else (W - 160 - pw) // max(1, n - 1); x0 = (W - (pw + 28 + step * (n - 1))) // 2; angles = [-7, 3, -3, 6][:n] if n > 2 else [-5, 5]
    for i, (k, yr) in enumerate(items):
        p = polaroid(T(k), pw, phh, yr, .12, 30 if n <= 3 else 24)
        y = 200 + (30 if i % 2 else 0) - (20 if n <= 3 and i == 1 else 0)
        shadow_paste(c, p, (x0 + i * step, y), angles[i], alpha=150)
    d = ImageDraw.Draw(c)
    pass
    save(c, name)

def winners_mu(): fan('winners-miss-universe', '#1a2236', '#3d5a8e', [('nimhara-sasindi', '2026'), ('lihasha-lindsay-white', '2025')], 'Miss Universe Sri Lanka')
def winners_mw(): fan('winners-miss-world', '#12241b', '#2e6b4c', [('shwetha-liyanaduwa', '2026'), ('prathibha-liyanaarachchi', '2025'), ('anudi-gunasekara', '2024')], 'Miss World Sri Lanka')
def winners_mrs(): fan('winners-mrs', '#2a1410', '#8a4a2f', [('nishadi-ekanayake', '2026'), ('sabina-yousaf', '2025')], 'Mrs. Sri Lanka World')
def firsts(): fan('firsts', '#1a1414', '#6a2a1a', [('maureen-hingert', '1955'), ('christina-peiris', '2017'), ('megha-sooriyaarachchi', '2024'), ('shane-wijesooriya', '2026')], 'Sri Lanka pageant firsts')
def winners_mr(): fan('winners-mr', '#2a1f10', '#8a6326', [('akesh-munasinghe', 'Mr. Sri Lanka'), ('shane-wijesooriya', 'Mister International'), ('shenal-adithya', 'Mister Global'), ('megha-sooriyaarachchi', 'Mr. World')], 'Mr Sri Lanka titleholders')
def male():
    c = bg('#241216', '#7a1a30', T('shane-wijesooriya'), blur=50, op=.3)
    for i, k in enumerate(['shenal-adithya', 'shane-wijesooriya', 'akesh-munasinghe']):
        p = fit(ph(T(k)), 300, 540 + (40 if i == 1 else 0), .1)
        shadow_paste(c, rounded(p, 24), (130 + i * 330, 170 - (40 if i == 1 else 0)))

    save(c, 'male')

import sys
ALL = {'types': types, 'digitals': digitals, 'portfolio': portfolio, 'comp-card': compcard, 'casting': casting, 'become': become, 'scam': scam, 'agencies': agencies,
       'winners-miss-universe': winners_mu, 'winners-miss-world': winners_mw, 'winners-mr': winners_mr, 'winners-mrs': winners_mrs, 'firsts': firsts, 'male': male}
for k in (sys.argv[1:] or ALL):
    ALL[k]()
