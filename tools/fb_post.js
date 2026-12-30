// Makes the Facebook post image for a story.
// Usage: node tools/fb_post.js <story-slug> [en|si|ta]
// Output: src/img/fb/<slug>.jpg (en) or src/img/fb/<slug>-<lang>.jpg, 1080x1350, served at https://modelmap.lk/img/fb/...
// Needs Playwright (preinstalled in the cloud workspace; otherwise `npm i playwright`).
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const ROOT = path.join(__dirname, '..');
const [slug, lang = 'en'] = process.argv.slice(2);
if (!slug) { console.error('usage: node tools/fb_post.js <story-slug> [en|si|ta]'); process.exit(1); }

const md = fs.readFileSync(path.join(ROOT, 'content/stories', slug + '.md'), 'utf8');
const fm = Object.fromEntries((md.match(/^---\n([\s\S]*?)\n---/) || [, ''])[1].split('\n').filter(l => l.includes(':')).map(l => [l.slice(0, l.indexOf(':')).trim(), l.slice(l.indexOf(':') + 1).trim()]));
const tx = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/i18n_content.json'), 'utf8'));
const t = s => (lang !== 'en' && tx[s] && tx[s][lang]) || s;
const crowns = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/titleholders.json'), 'utf8'));
const people = (fm.people || '').split(',').map(s => s.trim()).map(s => crowns.find(c => c.slug === s)).filter(c => c && c.photo).slice(0, 4);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const F = f => 'file://' + path.join(__dirname, 'fonts', f);
const label = { en: ['Story', 'Read the full story on'], si: ['කතාව', 'සම්පූර්ණ කතාව කියවන්න'], ta: ['கதை', 'முழுக் கதையைப் படிக்க'] }[lang];

const n = people.length, w = n >= 4 ? 300 : n === 3 ? 330 : 380;
const pics = people.map((c, i) => {
  const left = n === 1 ? 540 - w / 2 : 60 + i * ((960 - w) / Math.max(1, n - 1));
  const rot = n === 1 ? -2 : (i - (n - 1) / 2) * 4.5;
  return `<figure style="left:${left}px;width:${w}px;transform:rotate(${rot}deg);top:${i % 2 ? 120 : 90}px">
   <img src="file://${path.join(ROOT, 'src', c.photo)}"><figcaption>${esc(c.year)}</figcaption></figure>`;
}).join('');

const html = `<!doctype html><html lang="${lang}"><head><meta charset="utf-8"><style>
@font-face{font-family:Fr;font-weight:500;src:url(${F('fraunces-latin-500-normal.woff2')})}
@font-face{font-family:Fr;font-weight:600;src:url(${F('fraunces-latin-600-normal.woff2')})}
@font-face{font-family:Fr;font-style:italic;font-weight:500;src:url(${F('fraunces-latin-500-italic.woff2')})}
@font-face{font-family:DM;font-weight:400;src:url(${F('dm-sans-latin-400-normal.woff2')})}
@font-face{font-family:DM;font-weight:500;src:url(${F('dm-sans-latin-500-normal.woff2')})}
@font-face{font-family:DM;font-weight:700;src:url(${F('dm-sans-latin-700-normal.woff2')})}
@font-face{font-family:SI;font-weight:400;src:url(${F('noto-sans-sinhala-sinhala-400-normal.woff2')})}
@font-face{font-family:SI;font-weight:700;src:url(${F('noto-sans-sinhala-sinhala-700-normal.woff2')})}
@font-face{font-family:TA;font-weight:400;src:url(${F('noto-sans-tamil-tamil-400-normal.woff2')})}
@font-face{font-family:TA;font-weight:700;src:url(${F('noto-sans-tamil-tamil-700-normal.woff2')})}
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1350px;overflow:hidden;background:radial-gradient(120% 80% at 15% 0%,#4a1726 0%,#1c1012 45%,#0e0b0a 100%);color:#F7F1EA;font-family:DM,SI,TA,sans-serif;position:relative}
.brand{position:absolute;top:54px;left:64px;font:600 40px Fr,serif;letter-spacing:-.5px}.brand i{color:#E0607A;font-style:normal}
.tag{position:absolute;top:60px;right:64px;font:700 22px DM,SI,TA,sans-serif;letter-spacing:${lang === 'en' ? '.18em' : '.02em'};text-transform:uppercase;color:#E0607A;border:2px solid #E0607A;border-radius:999px;padding:10px 22px}
.stage{position:absolute;left:0;right:0;top:200px;height:620px}
figure{position:absolute;background:#fbf7f1;padding:12px 12px 58px;border-radius:6px;box-shadow:0 30px 60px -18px rgba(0,0,0,.7)}
figure img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 18%}
figcaption{position:absolute;left:20px;bottom:14px;font:italic 500 30px Fr,serif;color:#3a2e2a}
.tx{position:absolute;left:64px;right:64px;bottom:150px}
h1{font:600 ${lang === 'en' ? 72 : 60}px/1.08 Fr,SI,TA,serif;letter-spacing:-1px;margin-bottom:22px}
:lang(si) h1{font-family:Fr,SI,serif;font-weight:700}:lang(ta) h1{font-family:Fr,TA,serif;font-weight:700;font-size:54px}
p{font:400 31px/1.42 DM,SI,TA,sans-serif;color:#d9ccc3}
.foot{position:absolute;left:64px;right:64px;bottom:58px;display:flex;align-items:center;justify-content:space-between;font:500 26px DM,SI,TA,sans-serif;color:#c9bcb3}
.foot b{font:700 30px DM,sans-serif;color:#fff;background:#E0607A;padding:12px 26px;border-radius:999px}
</style></head><body>
<div class="brand">Model Map<i>.</i></div><div class="tag">${esc(label[0])}</div>
<div class="stage">${pics}</div>
<div class="tx"><h1>${esc(t(fm.title || ''))}</h1><p>${esc(t(fm.summary || ''))}</p></div>
<div class="foot"><span>${esc(label[1])}</span><b>modelmap.lk</b></div>
</body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  const tmp = path.join(__dirname, '.fb_post_tmp.html');
  fs.writeFileSync(tmp, html);
  await p.goto('file://' + tmp, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  const out = path.join(ROOT, 'src/img/fb', slug + (lang === 'en' ? '' : '-' + lang) + '.jpg');
  fs.mkdirSync(path.dirname(out), { recursive: true });
  await p.screenshot({ path: out, type: 'jpeg', quality: 88 });
  await b.close();
  fs.unlinkSync(tmp);
  console.log(out);
})();
