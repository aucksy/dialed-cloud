"""take6a.py corduroy|linen <kit of look 0> <1> <2> <3>: the pictures of kit6a.py become forge/art/<key>/<look>/ (y goes DOWN here, 0,0 = the middle)."""
import json, os, sys
import numpy as np
from PIL import Image
from cloth_take import small, pic, rgb, night_hand
from take import trim, shadow, save, ROOT

LOOKS = dict(
    corduroy=[dict(n='Rust', ink='#f6e3be', metal='#f3dcae', body='#a98f5c', line='#dd9258', top='#fff2d6', low='#b79a68'), dict(n='Bottle green', ink='#f6e3be', metal='#f3dcae', body='#a98f5c', line='#a9b765', top='#fff2d6', low='#b79a68'),
              dict(n='Navy', ink='#e8eef6', metal='#e6ecf4', body='#8b97a8', line='#93acd6', top='#ffffff', low='#9aa6b6'), dict(n='Aubergine', ink='#ffdccb', metal='#ffd3be', body='#b98573', line='#dc94a6', top='#fff0e8', low='#c08d7a')],
    linen=[dict(n='White', ink='#1d3a98', metal='#8fb0ff', body='#2f56d6', line='#5b82f0'), dict(n='Sand', ink='#8f2c12', metal='#ffb79a', body='#c4512c', line='#d9623a'),
           dict(n='Sky blue', ink='#f4f6fa', metal='#ffffff', body='#7fa6cf', line='#a9cdf0'), dict(n='Black', ink='#f0c26a', metal='#ffdc98', body='#b98a3a', line='#e2ab45')])
HANDS = dict(corduroy=[0, 0, 2, 3], linen=[0, 1, 2, 3])                             # whose hands each look has
SHADE = dict(corduroy=((2.2, .62), (3., .55)), linen=((2.0, .52), (2.6, .42)))       # soft, dark: the shadow of the hour hand and of the minute hand
BASE = dict(corduroy=93, linen=82)


def thread(im, d, name, out, x, y):
    """a thin bright thread: the common WebP takes a third of its colour away, so this one is kept without loss, in 160 colours"""
    q = im.convert('RGB').quantize(160, method=Image.Quantize.MEDIANCUT).convert('RGB'); q.putalpha(im.getchannel('A').point(lambda v: v & 0xf0 | v >> 4)); q.save(os.path.join(d, name + '.webp'), lossless=True, method=6); out[name] = [x, y, im.width, im.height, 'webp']


def main(key, *dirs):
    Y, X = np.mgrid[0:480, 0:480] - 239.5; R = np.hypot(X, Y)
    for n, src in enumerate(dirs):
        L = LOOKS[key][n]; k = Image.open(os.path.join(src, 'base.png')).width // 480; d = os.path.join(ROOT, 'forge', 'art', key, str(n)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out = {}
        P = lambda f, m=n: os.path.join(dirs[m], f + '.png'); put = lambda name, im, x, y, q: save(im, d, name, q, out, x, y); flat = lambda f: (lambda a: a[..., :3] * a[..., 3:])(small(P(f), k=k)); base, full, marks = flat('base'), flat('full'), flat('marks'); put('base0', pic(base), -240, -240, BASE[key])
        night = marks * 1.05
        if key == 'corduroy': put('full', pic(full), -240, -240, BASE[key])
        else:
            a = np.clip(10.4 - np.abs(R - 214.5), 0, 1)
            for i, side in enumerate((X > 0, X < 0)): im, x, y = trim(pic(np.dstack([full, a * side])), -240, -240); thread(im, d, f'seam{i}', out, x, y)
            q = np.minimum.reduce([np.hypot(X - 214.5 * np.sin(np.radians(6 * j)), Y + 214.5 * np.cos(np.radians(6 * j))) for j in range(60)]); m = np.clip(2.3 - q, 0, 1)[..., None]; night = night * (1 - m) + .62 * rgb(L['line']) * m
            put('patch', pic(np.dstack([small(P('patch'), k=k)[..., :3]])).crop((8, 6, 116, 34)), 0, 0, 92)
        put('night', pic(night), -240, -240, 86); h = HANDS[key][n]; box = json.load(open(os.path.join(dirs[h], 'kit.json')))['boxes']
        for part, dark in (('hour', SHADE[key][0]), ('minute', SHADE[key][1]), ('cap', None)):
            at = box[part][0], -box[part][3]; ims = {part: small(P(part, h), k=k)} if part == 'cap' else {f'{part}{j}': small(P(f'{part}-{j}', h), k=k) for j in range(8)}
            first = next(iter(ims.values())); b = pic(first).getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); x, y = at[0] + b[0], at[1] + b[1]
            for name, a in ims.items(): put(name, pic(a).crop(b), x, y, 90)
            if dark: put(part + 'shade', *shadow(pic(first), *at, *dark), 60); put(part + 'night', pic(night_hand(first, L['metal'], L['body'], 1.5)).crop(b), x, y, 90)
        json.dump(dict(name=key, look=n, wells=[], looks=L, boxes=box, art=out), open(os.path.join(d, 'art.json'), 'w')); print(key, n, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', {q: os.path.getsize(os.path.join(d, f'{q}.{v[4]}')) // 1024 for q, v in out.items()}, flush=True)


if __name__ == '__main__': main(*sys.argv[1:])
