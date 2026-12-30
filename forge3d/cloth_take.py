"""cloth_take.py <key> <kit of look 0> <1> <2> <3>: the pictures of cloth_kit.py become forge/art/<key>/<look>/ (y goes DOWN here, 0,0 = the middle).
The gold thread is kept once, in grey, cut into soft rows: the watch lights them one after the other and gives them the colour of the look."""
import json, os, sys
import numpy as np
from PIL import Image
import take
from take import lin, back, trim, shadow, save, ROOT

LOOKS = dict(sherwani=[dict(n='Ivory', ink='#ffe6bd', metal='#f0c987', body='#b01c42', tint='#ffcb56'), dict(n='Midnight', ink='#ffe6bd', metal='#f0c987', body='#e8dcc4', tint='#ffdf9c'),
                       dict(n='Wine', ink='#ffe6bd', metal='#f0c987', body='#e8dcc4', tint='#ffdf9c'), dict(n='Pale green', ink='#eef6f0', metal='#dfe8ee', body='#12835f', tint='#ffffff', silk=(.80, .89, .83), thread=(.96, .98, 1.))])
HANDS = dict(sherwani=[0, 1, 1, 3])                                                     # whose hands each look has
ROWS = dict(sherwani=[-195 + 63.75 * k for k in range(7)])                       # the middle of each row of the pattern
HOLE = dict(sherwani=(4, 112, 35, 12))                                                  # the plate of the date: no light on it


def small(*paths, k, weight=None):
    """pictures k times smaller, light added up as light; more than one: their mean"""
    t = 0
    for p in paths:
        a = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255; w = a[..., 3:] if weight is None else weight[..., None]; a = np.dstack([lin(a[..., :3]) * w, w]); H, W = a.shape[0] // k, a.shape[1] // k; t = t + a[:H * k, :W * k].reshape(H, k, W, k, 4).mean((1, 3)) / len(paths)
    return np.dstack([back(t[..., :3] / np.maximum(t[..., 3:], 1e-4)), t[..., 3]]).clip(0, 1)


pic = lambda a: Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8))
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def night_hand(a, metal, body, w=1.8):
    """a bright edge, and inside it the enamel, a little darker"""
    from scipy import ndimage as nd
    q = 8; H, W = a.shape[:2]; m = np.asarray(Image.fromarray(a[..., 3].astype(np.float32)).resize((W * q, H * q), Image.BICUBIC)); m = nd.gaussian_filter(m, q * .35) > .5; d = nd.distance_transform_edt(m) / q; e = np.clip((w + .15 - d) * 4, 0, 1)[..., None]
    c = rgb(metal) * e + rgb(body) * .68 * (1 - e); o = np.dstack([c * m[..., None], m]).reshape(H, q, W, q, 4).mean((1, 3)); return np.dstack([o[..., :3] / np.maximum(o[..., 3:], 1e-4), o[..., 3]])


def main(key, *dirs):
    K0 = json.load(open(os.path.join(dirs[0], 'kit.json'))); Y, X = np.mgrid[0:480, 0:480] - 239.5
    for n, src in enumerate(dirs):
        L = LOOKS[key][n]; k = json.load(open(os.path.join(src, 'kit.json')))['px'] // 480; d = os.path.join(ROOT, 'forge', 'art', key, str(n)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out = {}
        P = lambda f, m=n: os.path.join(dirs[m], f + '.png'); put = lambda name, im, x, y, q: save(im, d, name, q, out, x, y); base = small(P('base0'), k=k)[..., :3]
        M = np.asarray(Image.open(P('mask', 0)).convert('RGB'), np.float32) / 255; k0 = K0['px'] // 480; ms = M.reshape(480, k0, 480, k0, 3).mean((1, 3)); inside = np.clip(231.5 - np.hypot(X, Y), 0, 1)
        if 'silk' in L:                                                                  # silver in a pale silk is as light as the silk and cannot be seen: the thread takes its light from the glow, the silk goes a little deeper, the dark edge of the thread stays
            v, a = np.load(os.path.join(os.path.dirname(dirs[0]), 'glow.npy')).transpose(2, 0, 1)[..., None]; g = base @ np.array([.3, .59, .11], np.float32); t = a * np.clip(1 - 2 * ms[..., 1:2] - 2 * ms[..., 2:], 0, 1); q = inside[..., None] * (1 - np.clip(ms[..., :1], 0, 1)); m = np.clip(ms[..., :1] - ms[..., 2:], 0, 1)
            base = base * (1 - q + q * np.array(L['silk'], np.float32)); base = base * (1 - .5 * m) + .5 * m * g[..., None]; base = base * (1 - t) + t * v * .92 * np.clip(g / np.median(g[a[..., 0] > .6]), .84, 1.08)[..., None] * np.array(L['thread'], np.float32)
        put('base0', pic(base), -240, -240, 84)
        keep = (ms[..., 1] * 1. + np.clip(ms[..., 2] - ms[..., 1], 0, 1) * .5) * inside; put('night', pic(np.clip(base * 1.12, 0, 1) * keep[..., None]), -240, -240, 86)
        if n == 0:
            g = small(P('glow'), k=k0, weight=M[..., 0] + 1e-4); v = lin(g[..., :3]) @ np.array([.3, .59, .11], np.float32); a = np.clip(ms[..., 0] * 1.5 - .45, 0, 1) * inside; hx, hy, hw, hh = HOLE[key]; a[(np.abs(X - hx) < hw) & (np.abs(Y - hy) < hh)] = 0
            v = back(np.clip(v / np.percentile(v[a > .6], 90), 0, 1)); v = .30 + .70 * v; C = ROWS[key]; step = C[1] - C[0]
            for i, c in enumerate(C):
                u = np.clip((Y - c) / step, -1, 1); w = np.cos(u * np.pi / 2) ** 2
                if i == 0: w[Y < c] = 1
                if i == len(C) - 1: w[Y > c] = 1
                take.ALPHA = 70; im, x, y = trim(pic(np.dstack([v, v, v, a * w])), -240, -240); put(f'row{i}', im, x, y, 80); take.ALPHA = 100
            np.save(os.path.join(os.path.dirname(dirs[0]), 'glow.npy'), np.dstack([v, a]))
        h = HANDS[key][n]; box = json.load(open(os.path.join(dirs[h], 'kit.json')))['boxes']
        for part, dark in (('hour', (3.4, .50)), ('minute', (4.2, .45)), ('second', (3., .38)), ('cap', None)):
            at = box[part][0], -box[part][3]; ims = {part: small(*[P(f'second-{j}', h) for j in range(4)], k=k)} if part == 'second' else {part: small(P(part, h), k=k)} if part == 'cap' else {f'{part}{j}': small(P(f'{part}-{j}', h), k=k) for j in range(8)}
            first = next(iter(ims.values())); b = pic(first).getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); x, y = at[0] + b[0], at[1] + b[1]
            for name, a in ims.items(): put(name, pic(a).crop(b), x, y, 90)
            if dark: put(part + 'shade', *shadow(pic(first), *at, *dark), 60)
            if part in ('hour', 'minute'): put(part + 'night', pic(night_hand(first, L['metal'], L['body'])).crop(b), x, y, 90)
        json.dump(dict(name=key, look=n, wells=[], looks=L, boxes=box, art=out), open(os.path.join(d, 'art.json'), 'w')); print(key, n, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', {q: os.path.getsize(os.path.join(d, f'{q}.{v[4]}')) // 1024 for q, v in out.items()}, flush=True)


if __name__ == '__main__': main(*sys.argv[1:])
