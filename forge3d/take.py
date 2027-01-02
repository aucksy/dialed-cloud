"""take.py <key> <kit folder of look 0> <look 1> ...: the pictures of kit.py become the art of a face: forge/art/<key>/<look>/*.webp + art.json (y goes DOWN here, 0,0 = the middle).
Half the size, light added up as light; hands get a soft shadow and a view for the night."""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
back = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)


def half(*paths):
    """one picture, half as large; more than one: the mean of all"""
    t = 0
    for p in paths:
        a = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255; a = np.dstack([lin(a[..., :3]) * a[..., 3:], a[..., 3]]); h, w = a.shape[0] // 2, a.shape[1] // 2; t = t + a[:h * 2, :w * 2].reshape(h, 2, w, 2, 4).mean((1, 3)) / len(paths)
    c = back(t[..., :3] / np.maximum(t[..., 3:], 1e-4)); d = np.dstack([c, t[..., 3]]); return Image.fromarray((np.clip(d, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


def flat(im):
    o = Image.new('RGB', im.size); o.paste(im, mask=im.getchannel('A')); return o


def trim(im, x, y):
    b = im.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox() or (0, 0, 1, 1); return im.crop(b), x + b[0], y + b[1]


def shadow(im, x, y, blur, dark):
    m = int(blur * 3); a = Image.new('L', (im.width + 2 * m, im.height + 2 * m)); a.paste(im.getchannel('A'), (m, m)); a = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * dark)); o = Image.new('RGBA', a.size); o.putalpha(a); return trim(o, x - m, y - m)


def crush(im, lo=.10, gain=1.0):
    """lights off: what is almost black becomes black, so the screen saves power"""
    a = np.asarray(flat(im), np.float32) / 255; v = a.max(2, keepdims=True); k = np.clip((v - lo) / np.maximum(v, 1e-4), 0, 1) * gain; return Image.fromarray((np.clip(a * k, 0, 1) * 255).astype(np.uint8))


def outline(im, color, w=1.0):
    """a hand of the night: black, with a thin bright edge"""
    a = np.asarray(im.getchannel('A').resize((im.width * 4, im.height * 4), Image.BICUBIC), np.float32) / 255; from scipy import ndimage as nd; d = nd.distance_transform_edt(a > .5) / 4; e = np.clip((w + .3 - d) * 3, 0, 1) * (a > .5)
    c = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; o = np.dstack([c[None, None] * e[..., None] * np.ones((*a.shape, 1)), a]); return Image.fromarray((o * 255).astype(np.uint8), 'RGBA').resize(im.size, Image.LANCZOS)


lum = lambda c: (int(c[1:3], 16) * .3 + int(c[3:5], 16) * .59 + int(c[5:7], 16) * .11) / 255
light = lambda c, to='#ece6d8': c if lum(c) > .42 else to                               # an ink that can be read on black


def reink(im, to):
    """a print for the night: dark ink becomes light ink, colours stay (a little lighter)"""
    a = np.asarray(im, np.float32) / 255; c, v = a[..., :3], a[..., :3].max(2, keepdims=True); grey = np.clip(1 - (v - a[..., :3].min(2, keepdims=True)) / np.maximum(v, .02) * 1.0, 0, 1); dark = np.clip((.62 - v) * 6, 0, 1); t = np.array([int(to[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    k = np.maximum(dark, np.clip(grey - .6, 0, 1) * (v < .7)); o = c * (1 - k) + t * k; o = np.where(k < .5, o * np.clip(.86 / np.maximum(v, .1), 1, 1.8), o); return Image.fromarray((np.clip(np.dstack([o, a[..., 3]]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')


METALS = dict(gold='#ecc987', steel='#e2e6ea', rose='#eeb79d', pale='#f3dfb6', blue='#7fb0ff')
def night_ink(K):
    L = K['looks']; k = L.get('ink') or L.get('K') or L.get('metal') or '#ece6d8'; k = L.get('metal', k) if 'c' in L else k; return light(METALS.get(k, k))


def flood(im, color):
    o = Image.new('RGBA', im.size, color + 'ff'); o.putalpha(im.getchannel('A')); return o


def quiet(K, P):
    """at rest, a watch without glow paint: black, its print in light ink, its hour marks, a thin ring round each small dial"""
    from PIL import ImageDraw
    ink = night_ink(K); o = np.zeros((480, 480, 3), np.float32)
    def lay(im, k): nonlocal o; a = np.asarray(im, np.float32) / 255; m = a[..., 3:] * k; o = o * (1 - a[..., 3:]) + a[..., :3] * m
    if os.path.exists(P('print-dial')): lay(reink(Image.open(P('print-dial')).convert('RGBA').resize((480, 480), Image.LANCZOS), ink), .44)
    r = Image.new('L', (1920, 1920)); d = ImageDraw.Draw(r)
    for w in K['wells']: x, y, q = (w['x'] + 240) * 4, (w['y'] + 240) * 4, (w['r'] + 2) * 4; d.ellipse((x - q, y - q, x + q, y + q), outline=255, width=4)
    m = Image.new('RGBA', (480, 480), ink + 'ff'); m.putalpha(r.resize((480, 480), Image.LANCZOS)); lay(m, .30); lay(half(P('marks')), .80); return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8))


ALPHA = 100      # how exact the edges of a picture are kept: a field of small things needs less (wow_take)


def save(im, folder, name, q, out, x, y):
    p = os.path.join(folder, name + '.webp'); im.save(p, quality=q, method=6, alpha_quality=ALPHA); b = open(p, 'rb').read(); i = b.find(b'ALPH')
    if b[12:16] == b'VP8X' and i > 0 and b[i + 8] >> 2 & 3 in (1, 2) and b[24:27] != b[27:30]: os.remove(p); im.save(os.path.join(folder, name + '.png'), optimize=True); out[name] = [x, y, im.width, im.height, 'png']; return   # face.sideways()
    out[name] = [x, y, im.width, im.height, 'webp']


def take(key, folders, q=88, side=82, glow=()):
    for look, src in enumerate(folders):
        K = json.load(open(os.path.join(src, 'kit.json'))); d = os.path.join(ROOT, 'forge', 'art', key, str(look)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out = {}; P = lambda n: os.path.join(src, n + '.png'); see = 'floor0.png' in os.listdir(src)
        put = lambda name, im, x, y, q=q: save(im, d, name, q, out, x, y); bases = [half(P(f'base{n}')) for n in (0, 1, 2)]
        for n, im in enumerate(bases): put(f'base{n}', im if see else flat(im), -240, -240, side if n else q)
        if see: [put(f'floor{n}', flat(half(P(f'floor{n}'))), -240, -240, side if n else q) for n in (0, 1, 2) if look == 0]
        if see:                                                                     # the shadow of the bridge in its own holes
            a = np.asarray(bases[0].getchannel('A'), np.float32) / 255; from scipy import ndimage as nd; h = np.maximum(nd.shift(nd.gaussian_filter(a, 4.5), (6, 5), order=1), .55 * nd.gaussian_filter(a, 2.2)) * .72; im = Image.new('RGBA', (480, 480)); im.putalpha(Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8))); put('under', im, -240, -240, 70)
        lume = K['lume']; put('night', crush(half(P('night'))) if lume else quiet(K, P), -240, -240, 80); ink = night_ink(K)
        for part, (x0, y0, x1, y1) in K['boxes'].items():
            names = sorted(f[:-4] for f in os.listdir(src) if f.startswith(part + '-') and 'night' not in f); at = (x0, -y1)
            if part in ('second',) or part.startswith('wheel') or part == 'balance': ims = {part: half(*map(P, names))}
            elif not names: ims = {part: half(P(part))}
            else: ims = {n.replace('-', ''): half(P(n)) for n in names}
            box = None
            for n, im in ims.items():                                              # all lights of a hand have the same frame
                if box is None: _, a, b = trim(im, *at); c = im.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); box = c, a, b
                put(n, im.crop(box[0]), box[1], box[2], 90)
            first = next(iter(ims.values()))
            if part in ('hour', 'minute', 'second') or part.startswith(('needle', 'wheel', 'digit')) or part == 'balance':
                sh = shadow(first, *at, *dict(hour=(3.4, .55), minute=(4.2, .50), second=(3.0, .42), **{f'digit{d}': (2.6, .62) for d in '0123456789c'}).get(part, (1.6, .5))); put(part + 'shade', sh[0], sh[1], sh[2], 60)
            if part.startswith('needle'): put(part + 'rest', flood(first.crop(box[0]), light(K['wells'][int(part[6:])]['ink'])), box[1], box[2], 80)
            if part.startswith('digit'): put(part + 'night', outline(first, ink, 1.3), at[0], at[1], 85)
            if part in ('hour', 'minute'): im = half(P(part + '-night')) if lume else outline(first, ink); im = im.crop(box[0]); put(part + 'night', im, box[1], box[2], 90)
        for w in K['wells']:
            r = K['print'][w['floor']]; im = Image.open(os.path.join(src, f'print-{w["floor"]}.png')).resize((2 * round(r), 2 * round(r)), Image.LANCZOS); put('print' + w['floor'], im, -round(r), -round(r), 92); w.update(rink=light(w['ink']), rsoft=light(w['soft'], light(w['ink'])) if lum(w['soft']) < .2 else w['soft']); w['ink'] != w['rink'] and put('rest' + w['floor'], reink(im, w['rink']), -round(r), -round(r), 88)
            c = round(w['r']) - 1; m = Image.new('L', (c * 8, c * 8)); from PIL import ImageDraw; ImageDraw.Draw(m).ellipse((2, 2, c * 8 - 3, c * 8 - 3), fill=255); f = flat(bases[0]).crop((round(w['x']) + 240 - c, round(w['y']) + 240 - c, round(w['x']) + 240 + c, round(w['y']) + 240 + c)).convert('RGBA'); f.putalpha(m.resize(f.size, Image.LANCZOS)); put('floor' + w['floor'], f, -c, -c, 88)
        json.dump(dict(K, art=out), open(os.path.join(d, 'art.json'), 'w')); print(key, look, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', len(out), 'pictures', flush=True)


if __name__ == '__main__': take(sys.argv[1], sys.argv[2:])
