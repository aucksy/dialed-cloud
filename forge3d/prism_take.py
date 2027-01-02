"""prism_take.py <kit folder of look 0> <1> <2> <3>: the parts that wow_prism.py drew become the art of forge/prism.py (forge/art/prism/<look>/, y goes DOWN, 0,0 = the middle).

The light really moves on this face, so it is taken apart too: a bare plaster colour, over it the rainbows (each turns about its crystal), over them the SHADE of the folds and the rim
(one dark picture for each of five lamps, the same for all looks), the shadow of the crystals (it walks round them), and on top the crystals in three lamps."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from take import ROOT, flat, half, lin, outline, save, trim

LOOKS = [dict(n='Ivory', ink='#f3dcae', word='#6d5f50', edge='#fffaf0', line='#f3dcae'), dict(n='White', ink='#e4ecf4', word='#5b626c', edge='#ffffff', line='#e4ecf4'),
         dict(n='Rose', ink='#ffd0c0', word='#744f48', edge='#fff0ea', line='#ffd0c0'), dict(n='Blue grey', ink='#f0dcb0', word='#465263', edge='#f2f7ff', line='#dfe8f6')]
LAMP5, LAMP2 = (-50, -25, 0, 25, 50), (-40, 0, 40)
C = np.array([34, 38, 58], np.float32) / 255                                     # the colour of a shadow under a blue sky
px = lambda im: np.asarray(im.convert('RGB'), np.float32) / 255
Y, X = np.mgrid[0:480, 0:480] - 239.5; R = np.hypot(X, Y)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rgba = lambda c, al: Image.fromarray((np.clip(np.dstack([np.broadcast_to(c, (*al.shape, 3)), al]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)


def neutral(c):
    """Khronos PBR Neutral, the film of the pictures"""
    x = c.min(-1, keepdims=True); c = c - np.where(x < .08, x - 6.25 * x * x, .04); p = c.max(-1, keepdims=True); s = .76; d = 1 - s; q = 1 - d * d / (p + d - s)
    k = np.where(p < s, 1, q / np.maximum(p, 1e-6)); g = np.where(p < s, 0, 1 - 1 / (.15 * (p - q) + 1)); return c * k * (1 - g) + q * g


def noise(h, w, s, seed):
    n = nd.gaussian_filter(np.random.default_rng(seed).normal(0, 1, (h, w)), s, mode='wrap'); return n / n.std()


def beam(E, i, k=2):
    """one rainbow on the plaster of colour E. It starts at (0, 0) and goes down; red is on its right side. Gives the picture and its left upper corner"""
    x0, x1, y0, y1 = -58, 58, -4, 236; y, x = np.mgrid[y0 * k:y1 * k, x0 * k:x1 * k] / k + .5 / k; w1, w2 = noise(*y.shape, 14 * k, 71 + i) * .35, noise(*y.shape, 14 * k, 81 + i); s, q = y, -x; S = s + 2 * w2; w = 13 + .115 * np.maximum(s, 0); t = (q + w1) / (2 * w) + .5; ln = 150.
    spec = np.stack([np.exp(-((t - .20) / .17) ** 2) + .28 * np.exp(-((t - .97) / .10) ** 2), .92 * np.exp(-((t - .45) / .165) ** 2), 1.05 * np.exp(-((t - .74) / .175) ** 2)], -1)
    f = smooth(2, 34, S) * np.exp(-np.maximum(S - 26, 0) / (ln * .42)) * (1 - smooth(ln * .85, ln * 1.5, S)); stripes = 1 + .13 * np.sin(t * 34 + i * 2) + .07 * np.sin(t * 71 + 3 * i); env = smooth(-.12, .10, t) * (1 - smooth(.92, 1.14, t)); L = spec * (f * env * stripes)[..., None]
    L = L + (np.exp(-(q / 2.2) ** 2) * smooth(1, 8, s) * np.exp(-np.maximum(s - 6, 0) / 16) * .5)[..., None] * np.array([1., .95, .85]); L = np.clip(L * 1.0, 0, 1.15)
    P = lin(np.asarray(E, np.float64)) + .04; T = srgb(np.clip(neutral(P + L * 1.35 * 2 ** .38), 0, 1)); B = srgb(np.clip(neutral(P * np.ones_like(L)), 0, 1))
    D = T - B; al = np.max(np.where(D > 0, D / np.maximum(1 - B, 1e-3), -D / np.maximum(B, 1e-3)), -1); al = np.clip(np.maximum(al * 1.02, np.clip(np.abs(D).max(-1) * 3.2, 0, .92)), 0, 1); c = np.where(al[..., None] > .004, B + D / np.maximum(al[..., None], .004), T); im = rgba(np.clip(c, 0, 1), al)
    a = np.asarray(im, np.float32) / 255; a[..., :3] *= a[..., 3:]; a = a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, 4).mean((1, 3)); a[..., :3] /= np.maximum(a[..., 3:], 1e-4); return rgba(a[..., :3], a[..., 3]), x0, y0


def shade(D, E):
    """how much of the shadow colour C lies on the colour E to give the picture D"""
    v = E - C; return np.clip(((E - D) * v).sum(-1) / (v * v).sum(-1), 0, 1)


def needles():
    """the ridges of the twelve crystals, for the sparks that run through them, and their outline for the night (4 x finer)"""
    k = 4; g, n = Image.new('L', (480 * k, 480 * k)), Image.new('L', (480 * k, 480 * k)); dg, dn = ImageDraw.Draw(g), ImageDraw.Draw(n)
    for q in range(12):
        r0, w = (152, 6.4) if q % 3 else (144, 7.8); A = math.radians(q * 30); p = lambda x, r: ((240 + r * math.sin(A) + x * math.cos(A)) * k, (240 - r * math.cos(A) + x * math.sin(A)) * k); t = r0 + w * 3.4
        dg.polygon([p(0, r0), p(w, t), p(w, 212), p(-w, 212), p(-w, t)], fill=105)
        dg.polygon([p(0, r0), p(w * .34, t), p(w * .34, 212), p(-w * .52, 212), p(-w * .52, t)], fill=175)
        for a, b, c in ((-1, 2.6, 255), (-.52, 1.8, 255), (.34, 1.8, 255), (1, 2.6, 255)): dg.line([p(0, r0 + 1), p(a * w * .94, t), p(a * w * .94, 212)], fill=c, width=round(b * k), joint='curve')
        dg.polygon([p(w * 1.05, 211), p(w * 1.05, 222), p(-w * 1.05, 222), p(-w * 1.05, 211)], fill=50)
        v = w * .52; dn.line([p(0, r0), p(v, t), p(v, 213), p(-v, 213), p(-v, t), p(0, r0), p(v, t)], fill=205, width=round(1.15 * k), joint='curve'); dn.polygon([p(v * .9, 216.5), p(v * .9, 222), p(-v * .9, 222), p(-v * .9, 216.5)], fill=255)
    f = lambda m: np.asarray(m.resize((480, 480), Image.LANCZOS), np.float32) / 255; return f(g), f(n)


def take(folders):
    E0, ratio, ridge = None, {}, needles()
    for look, src in enumerate(folders):
        d = os.path.join(ROOT, 'forge', 'art', 'prism', str(look)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out, lk = {}, LOOKS[look]; pic = lambda n: half(os.path.join(src, n + '.png'))
        put = lambda name, im, x, y, q=88: save(im, d, name, q, out, x, y); K = json.load(open(os.path.join(src, 'kit.json')))['boxes']
        b0 = px(pic('base0')); ring = (R > 150) & (R < 214)
        if look == 0:
            E0 = np.array([np.percentile(b0[..., c][R < 226], 98.5) for c in range(3)])
            wire = .34 * np.exp(-((R - 142.4) / 2.6) ** 2)                      # the ring lies on the plaster: its thin shadow stays with it
            for n, a in enumerate(LAMP5):
                v = shade(px(pic(f'base{a}')), E0); ratio[a] = v; v = 1 - (1 - v) * (1 - wire); put(f'shade{n}', rgba(C, np.where(R > 240, 0, (v * 64).round() / 64)), -240, -240, 60)
            gh = shade(px(pic('ghost')), np.maximum(b0, C + .02)); gh = np.where((gh < .03) | (np.abs(R - 142) < 8), 0, np.minimum(gh, .47));      # below a crystal it is no darker than beside it: this shadow walks
            im, x, y = trim(rgba(C, nd.gaussian_filter(gh, .8)), -240, -240); put('glassshade', im, x, y, 50)
            put('ridge', rgba(np.ones(3), ridge[0]), -240, -240, 60)
        al = ratio[0][..., None]; ok = (al[..., 0] < .35) & (R < 226); E = np.array([np.median(((b0 - C * al) / (1 - al))[..., c][ok & ring]) for c in range(3)]); print(look, 'plaster', (E * 255).round())
        wide = np.where(ok[..., None], (b0 - C * al) / np.maximum(1 - al, .3), E); wide = np.clip(np.stack([nd.gaussian_filter(wide[..., c], 34) for c in range(3)], -1), E - .05, E + .05); put('plain', Image.fromarray((np.clip(wide, 0, 1) * 255 + .5).astype(np.uint8)), -240, -240, 88)
        for i in range(2): im, x, y = beam(E, i); im, x, y = trim(im, x, y); put(f'beam{i}', im, x, y, 88)
        deg = np.degrees(np.arctan2(X, -Y)) % 30; pip = np.clip(3.4 - np.abs(R - 218), 0, 1) * ((deg > 3.5) & (deg < 26.5))      # the minute points are two dots wide here: they need more gold than the picture gives them
        def gold(im):
            q = np.asarray(im, np.float32) / 255; v = q[..., :3]; q = np.dstack([v + (np.clip(v / np.maximum(v.max(-1, keepdims=True), .2) * .98, 0, 1) - v) * .62 * pip[..., None], np.where(pip > 0, np.clip(q[..., 3] * 1.25, 0, 1), q[..., 3])]); return Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
        def whole(im): o = Image.new('RGBA', (480, 480)); o.paste(im, (240 + K['glass'][0], 240 - K['glass'][3])); return o
        for n, a in enumerate(LAMP2): im, x, y = trim(gold(whole(pic(f'glass{a}'))), -240, -240); put(f'glass{n}', im, x, y, 80)
        for p in ('hour', 'minute'):
            at = (K[p][0], -K[p][3]); ims = [pic(f'{p}-{k}') for k in range(8)]; c = ims[0].getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); [put(f'{p}{k}', im.crop(c), at[0] + c[0], at[1] + c[1], 88) for k, im in enumerate(ims)]
            im, x, y = trim(outline(ims[0], lk['line'], 1.4), *at); put(p + 'night', im, x, y, 90)
        for p in ('second', 'cap'): im, x, y = trim(pic(p), K[p][0], -K[p][3]); put(p, im, x, y, 90)
        for p, blur, dark in (('hour0', 1.7, .50), ('minute0', 2.1, .46), ('second', 1.6, .30)):
            x, y, w, h, kind = out[p]; al = np.asarray(Image.open(os.path.join(d, f'{p}.{kind}')).getchannel('A'), np.float32) / 255; al = nd.gaussian_filter(np.pad(al, 8), blur) * dark; im, x, y = trim(rgba(C, al), x - 8, y - 8); put(p.rstrip('0') + 'shade', im, x, y, 50)
        ink = np.array([int(lk['line'][i:i + 2], 16) for i in (1, 3, 5)]) / 255; hue = (np.degrees(np.arctan2(X, -Y)) / 360) % 1; bow = np.stack([.62 + .38 * np.cos(6.2832 * (hue - h)) for h in (.02, .36, .68)], -1); thin = np.exp(-((R - 142.4) / .75) ** 2)
        put('night', Image.fromarray((np.clip(ink * ridge[1][..., None] * .62 + bow * thin[..., None] * .62, 0, 1) * 255).astype(np.uint8)), -240, -240, 90)
        json.dump(dict(name='prism', looks=lk, wells=[], spots={}, art=out), open(os.path.join(d, 'art.json'), 'w')); print(look, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', len(out), 'pictures', flush=True)


if __name__ == '__main__': take(sys.argv[1:])
