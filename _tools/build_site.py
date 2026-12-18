#!/usr/bin/env python3
"""Generate the landing page (index.html), /get/ and the display-font subset.

Inputs : ~/Desktop/prison escape/store/i18n-listing.json  (name, subtitle, promo, short, description × 32 languages)
         ~/Desktop/prison escape/store/captions.json      (screenshot captions × 32 languages)
         _tools/ui.json (button/footer labels), _tools/landing.html, _tools/get.html (templates)
Output : index.html, get/index.html, assets/bh.woff2
Run    : python3 _tools/build_site.py   (needs fonttools + brotli for the woff2 subset)
Jekyll (GitHub Pages legacy build) skips this _tools/ folder, so it is not published.
"""
import html, json, os, re

STORE = '/Users/juno/Desktop/prison escape/store'
FONT = '/Users/juno/Desktop/prison escape/PrisonEscape/public/fonts/BlackHanSans-Regular.ttf'
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(SITE, '_tools')
OLD_MAIL, MAIL = 'junooh939@gmail.com', 'support@prisonescape.app'
SHOTS = ['title', 'chase', 'boss10', 'yard', 'snow', 'smoke', 'sneak', 'chapters']
IOS = 'https://apps.apple.com/app/id6848747400'
PLAY = 'https://play.google.com/store/apps/details?id=com.mayacrew.prisonescape'

listing = json.load(open(f'{STORE}/i18n-listing.json'))
caps = json.load(open(f'{STORE}/captions.json'))
ui = json.load(open(f'{T}/ui.json'))
CODES = list(listing.keys())
assert len(CODES) == 32 and set(CODES) == set(caps) == set(ui), 'language sets differ'
e = html.escape


def parse(desc):
    """description → lead, how, sections[4], notes (■ heading / • bullets)."""
    desc = desc.replace(OLD_MAIL, MAIL)
    blocks = [b.strip() for b in desc.split('\n\n') if b.strip()]
    intro = [b for b in blocks if not b.startswith('■')]
    secs = []
    for b in blocks:
        if b.startswith('■'):
            lines = b.split('\n')
            items = [re.sub(r'^•\s*', '', x).strip() for x in lines[1:] if x.strip()]
            secs.append({'h': lines[0].lstrip('■').strip(), 'items': items})
    assert len(intro) == 2 and len(secs) == 5, (len(intro), len(secs))
    return intro[0], intro[1], secs[:4], secs[4]


data = {}
for l in CODES:
    v = listing[l]
    lead, how, sections, notes = parse(v['description'])
    data[l] = {
        'name': v['name'], 'subtitle': v['subtitle'], 'short': v['short'].replace(OLD_MAIL, MAIL),
        'promo': v['promo'].replace(OLD_MAIL, MAIL), 'lead': lead, 'how': how,
        'sections': sections, 'notes': notes, 'caps': [caps[l][s] for s in SHOTS], 'ui': ui[l],
    }
assert OLD_MAIL not in json.dumps(data, ensure_ascii=False)

# Languages whose display text Black Han Sans fully covers (it has ASCII + Hangul only)
from fontTools.ttLib import TTFont
cmap = TTFont(FONT).getBestCmap()


def disp_text(d):
    return d['name'] + d['subtitle'] + d['lead'] + ''.join(a + b for a, b in d['caps']) + \
        ''.join(s['h'] for s in d['sections'])


BH = [l for l in CODES if all(ord(c) in cmap or c.isspace() or c == '·' for c in disp_text(data[l]))]
print('display font for:', BH)
assert 'ko' in BH and 'en' in BH

# woff2 subset: printable ASCII + every Hangul syllable used in Korean display text
from fontTools import subset
hangul = sorted({c for c in disp_text(data['ko']) + data['ko']['short'] if 0xAC00 <= ord(c) <= 0xD7A3})
opts = subset.Options(); opts.flavor = 'woff2'; opts.layout_features = ['*']; opts.name_IDs = ['*']
sub = subset.Subsetter(opts)
sub.populate(unicodes=list(range(0x20, 0x7F)) + [ord(c) for c in hangul])
font = TTFont(FONT); sub.subset(font)
os.makedirs(f'{SITE}/assets', exist_ok=True)
font.flavor = 'woff2'; font.save(f'{SITE}/assets/bh.woff2')

# ---------- landing ----------
en = data['en']
ICONS = [
    '<path fill="currentColor" d="M12 5C6.5 5 2.4 8.6 1 12c1.4 3.4 5.5 7 11 7s9.6-3.6 11-7c-1.4-3.4-5.5-7-11-7Zm0 11a4 4 0 1 1 0-8 4 4 0 0 1 0 8Zm0-6a2 2 0 1 0 0 4 2 2 0 0 0 0-4Z"/>',
    '<path fill="currentColor" d="M12 2 3 11h5v4h8v-4h5L12 2Zm-4 15h8v2H8v-2Zm0 3h8v2H8v-2Z"/>',
    '<path fill="currentColor" d="M9 1h6v2H9V1Zm3 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18Zm1 9.4 3.8 2.3-1 1.7L11 14.2V8h2v5.4Z"/>',
    '<path fill="currentColor" d="m12 2 3 6.2 6.8.9-5 4.7 1.3 6.7L12 17.2l-6.1 3.3 1.3-6.7-5-4.7L9 8.2 12 2Z"/>',
]
DL = '<svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M11 3h2v9.2l3.3-3.3 1.4 1.4L12 16l-5.7-5.7 1.4-1.4 3.3 3.3V3ZM4 18h16v3H4v-3Z"/></svg>'


def li(s):
    s = e(s)
    return '<li>' + s.replace(MAIL, f'<a href="mailto:{MAIL}">{MAIL}</a>') + '</li>'


stores = (f'<a class="store store-ios" href="{IOS}">{DL}<span><small>{e(en["ui"]["apple"])}</small><b>App Store</b></span></a>'
          f'<a class="store store-play" href="{PLAY}">{DL}<span><small>{e(en["ui"]["google"])}</small><b>Google Play</b></span></a>')
shots = ''.join(
    f'<figure class="shot"><figcaption class="cap disp"><span class="a" data-t>{e(a)}</span> <span class="b" data-t>{e(b)}</span></figcaption>'
    f'<img src="/assets/shot-{i}-760.webp" srcset="/assets/shot-{i}-760.webp 760w, /assets/shot-{i}-1440.webp 1440w" '
    f'sizes="(min-width: 900px) 700px, 88vw" width="1440" height="554" alt="{e(a + " " + b)}" loading="lazy" decoding="async"></figure>'
    for i, (a, b) in enumerate(en['caps'], 1))
cards = ''.join(
    f'<div class="card"><div class="ch"><div class="ic"><svg width="26" height="26" viewBox="0 0 24 24" aria-hidden="true">{ICONS[i]}</svg></div>'
    f'<h3 class="disp" data-t>{e(s["h"])}</h3></div><ul data-t>{"".join(li(x) for x in s["items"])}</ul></div>'
    for i, s in enumerate(en['sections']))
notes = f'<h3>{e(en["notes"]["h"])}</h3><ul>{"".join(li(x) for x in en["notes"]["items"])}</ul>'
hreflang = '\n'.join(f'<link rel="alternate" hreflang="{l}" href="https://prisonescape.app/?lang={l}">' for l in CODES) + \
    '\n<link rel="alternate" hreflang="x-default" href="https://prisonescape.app/">'
options = ''.join(f'<option value="{l}" lang="{l}"{" selected" if l == "en" else ""}>{e(ui[l]["langName"])}</option>' for l in CODES)
langlinks = ''.join(f'<a href="/?lang={l}" hreflang="{l}" lang="{l}">{e(ui[l]["langName"])}</a>' for l in CODES)
jsonld = json.dumps({
    '@context': 'https://schema.org', '@type': 'MobileApplication',
    'name': en['name'], 'alternateName': data['ko']['name'], 'description': en['short'],
    'url': 'https://prisonescape.app/', 'image': 'https://prisonescape.app/assets/og.jpg',
    'applicationCategory': 'GameApplication', 'operatingSystem': 'iOS, Android',
    'inLanguage': CODES, 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
    'installUrl': [IOS, PLAY], 'sameAs': [IOS, PLAY],
    'publisher': {'@type': 'Organization', 'name': 'MAYACREW Inc.', 'alternateName': '주식회사 마야크루', 'email': MAIL},
}, ensure_ascii=False)
blob = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

page = open(f'{T}/landing.html', encoding='utf-8').read()
for k, v in {
    'TITLE': e(f'{en["name"]} – {en["subtitle"]}'), 'DESC': e(en['short']), 'HREFLANG': hreflang,
    'JSONLD': jsonld.replace('</', '<\\/'), 'CODES': json.dumps(CODES), 'BHCODES': json.dumps(BH),
    'NAME': e(en['name']), 'SUBTITLE': e(en['subtitle']), 'SHORT': e(en['short']), 'PROMO': e(en['promo']),
    'LEAD': e(en['lead']), 'HOW': e(en['how']), 'STORES': stores, 'SHOTS': shots, 'CARDS': cards, 'NOTES': notes,
    'PRIVACY_SHORT': e(en['ui']['privacyShort']), 'PRIVACY': e(en['ui']['privacy']), 'TERMS': e(en['ui']['terms']),
    'SUPPORT': e(en['ui']['support']), 'LANG_OPTIONS': options, 'LANG_LINKS': langlinks, 'DATA': blob,
}.items():
    assert f'%%{k}%%' in page, k
    page = page.replace(f'%%{k}%%', v)
assert '%%' not in page
open(f'{SITE}/index.html', 'w', encoding='utf-8').write(page)

# ---------- /get/ ----------
names = {l: data[l]['name'] for l in CODES}
g = open(f'{T}/get.html', encoding='utf-8').read()
g = g.replace('%%NAMES%%', json.dumps(names, ensure_ascii=False)).replace('%%CODES%%', json.dumps(CODES))
assert '%%' not in g
os.makedirs(f'{SITE}/get', exist_ok=True)
open(f'{SITE}/get/index.html', 'w', encoding='utf-8').write(g)
print('index.html', len(page.encode()), 'bytes; bh.woff2', os.path.getsize(f'{SITE}/assets/bh.woff2'), 'bytes;', len(hangul), 'hangul')
