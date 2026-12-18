#!/usr/bin/env python3
"""Resize store artwork into site/assets (run from anywhere; needs Pillow + cwebp).

Sources: ~/Desktop/prison escape/store/{play/icon-512.png, play/feature.png, raw/ios-*.png}
Screenshots use the caption-free raw scenes; captions are drawn in HTML per language.
"""
import os, subprocess, sys
from PIL import Image

STORE = '/Users/juno/Desktop/prison escape/store'
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(SITE, 'assets')
os.makedirs(A, exist_ok=True)
SHOTS = ['title', 'chase', 'boss10', 'yard', 'snow', 'smoke', 'sneak', 'chapters']


def webp(img, path, q=78):
    tmp = path + '.png'
    img.save(tmp)
    subprocess.run(['cwebp', '-quiet', '-q', str(q), '-m', '6', tmp, '-o', path], check=True)
    os.remove(tmp)


icon = Image.open(f'{STORE}/play/icon-512.png').convert('RGB')
icon.resize((192, 192), Image.LANCZOS).save(f'{A}/icon-192.png', optimize=True)
webp(icon.resize((192, 192), Image.LANCZOS), f'{A}/icon-192.webp', 82)
icon.resize((180, 180), Image.LANCZOS).save(f'{SITE}/apple-touch-icon.png', optimize=True)
icon.save(f'{SITE}/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)])

feat = Image.open(f'{STORE}/play/feature.png').convert('RGB')  # 1024x500
webp(feat, f'{A}/hero-1024.webp', 80)
webp(feat.resize((640, 313), Image.LANCZOS), f'{A}/hero-640.webp', 80)
# OG 1200x630: scale feature graphic to 630 high and centre-crop
s = feat.resize((1290, 630), Image.LANCZOS)
s.crop((45, 0, 1245, 630)).save(f'{A}/og.jpg', quality=84, optimize=True, progressive=True)

for i, name in enumerate(SHOTS, 1):
    im = Image.open(f'{STORE}/raw/ios-{name}.png').convert('RGB')  # 2868x1104
    for w in (760, 1440):
        h = round(im.height * w / im.width)
        webp(im.resize((w, h), Image.LANCZOS), f'{A}/shot-{i}-{w}.webp', 76)
print('ok')
