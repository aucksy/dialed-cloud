"""ads.behind: another face behind the glass of a picture that is there already. No Blender: the metal, the strap and the light stay, only the dial changes.
python ads/behind.py <pictures> <film> [frames]     Old = ads/old/<film>.json (a story) or OLD_SIDES in shots.py; new = the film as it is now. Pictures with the same dial stay as they are."""
import json, math, os, sys, time
from functools import lru_cache
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(os.path.dirname(H), 'forge')]
import cv2
import numpy as np
import dials, shots
try: import story
except ImportError: story = None
W, HH = 1080, 1920


def tone(x):
    """What Blender does with light (Khronos PBR Neutral)."""
    m = np.maximum(x.min(-1, keepdims=True), 0); x = x - np.where(m < .08, m - 6.25 * m * m, .04)
    p = x.max(-1, keepdims=True); s, d = .76, .24
    q = 1 - d * d / np.maximum(p + d - s, 1e-6); k = 1 - 1 / (.15 * (p - q) + 1)
    return np.where(p < s, x, (x * (q / np.maximum(p, 1e-6))) * (1 - k) + q * k)


def untone(y):
    p = y.max(-1, keepdims=True); s, d = .76, .24
    q = np.minimum(p, .985); o = d * d / (1 - q) - d + s                     # the light parts, near enough
    y = np.where(p < s, y, y * (o / np.maximum(p, 1e-6)))
    m = np.maximum(y.min(-1, keepdims=True), 0); a = np.sqrt(m / 6.25); return y + np.where(m < .04, a - 6.25 * a * a, .04)


def rot(p): return tuple(math.radians(p.get(n, 0)) for n in ('yaw', 'pitch', 'roll'))


def geometry(st):
    """The place of the dial in the picture: H (dial right, up -> pixel), and for each pixel how unsharp it is and how much of the dial comes through the glass."""
    q = st['cam']; az, el, ro = (math.radians(q[k]) for k in ('az', 'el', 'roll')); d = np.array((math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el)))
    at = np.array(q['at'], float); pos = at + d * q['dist']; x = np.cross((0, 1, 0), d); x /= np.linalg.norm(x); y = np.cross(d, x)
    x, y = x * math.cos(ro) + y * math.sin(ro), -x * math.sin(ro) + y * math.cos(ro)
    w = st.get('disc') if isinstance(st.get('disc'), dict) else {}
    yw, pt, rl = rot(w); ab = np.array(w.get('about', (0, 0, 0)), float); mv = np.array(w.get('at', (0, 0, 0)), float)
    Ry = np.array([[math.cos(yw), 0, math.sin(yw)], [0, 1, 0], [-math.sin(yw), 0, math.cos(yw)]]); Rx = np.array([[1, 0, 0], [0, math.cos(pt), -math.sin(pt)], [0, math.sin(pt), math.cos(pt)]]); Rz = np.array([[math.cos(rl), -math.sin(rl), 0], [math.sin(rl), math.cos(rl), 0], [0, 0, 1]])
    R = Ry @ Rx @ Rz; o = mv + ab - R @ ab - pos; k = q['lens'] / 36 * W
    A = np.stack([R[:, 0], R[:, 1], o], 1)                                    # dial (u, v, 1) -> from the camera to the point
    C = np.stack([x @ A, y @ A, -(d @ A)])                                     # right, up, depth
    P = np.array([[k, 0, W / 2 + q['shift'][0] * W], [0, -k, HH / 2 - q['shift'][1] * W], [0, 0, 1]]) @ C
    zf = (pos - np.array(q['focus'], float)) @ d; G = np.linalg.inv(P)
    yy, xx = np.mgrid[:HH:8, :W:8].astype(np.float64); e = G @ np.stack([xx.ravel() + .5, yy.ravel() + .5, np.ones(xx.size)]); u, v = e[0] / e[2], e[1] / e[2]
    z = C[2, 0] * u + C[2, 1] * v + C[2, 2]
    c = q['blur'] * np.abs(z - zf) / np.maximum(z, .05) / zf * k
    ray = -(A @ np.stack([u, v, np.ones_like(u)])); ray /= np.linalg.norm(ray, axis=0)
    n = np.stack([.0887 * u, .0887 * v, np.ones_like(u)]); n = R @ (n / np.linalg.norm(n, axis=0)); cs = np.clip((ray * n).sum(0), .02, 1)
    g = np.sqrt(1.58 ** 2 - 1 + cs * cs); F = .5 * ((g - cs) / (g + cs)) ** 2 * (1 + ((cs * (g + cs) - 1) / (cs * (g - cs) + 1)) ** 2)
    big = lambda a: cv2.resize(np.clip(a, 0, 200).reshape(yy.shape).astype(np.float32), (W, HH), interpolation=cv2.INTER_LINEAR)
    return P, big(c), big(1 - F), big(np.hypot(u, v) * 100) / 100


@lru_cache(None)
def disc(r):
    n = int(math.ceil(r)) + 1; y, x = np.mgrid[-n:n + 1, -n:n + 1]; k = np.clip(r - np.hypot(x, y) + .5, 0, 1).astype(np.float32); return k / k.sum()


def unsharp(im, c):
    """Each pixel gets the round blur of the lens at its depth."""
    lo, hi = float(c.min()), float(c.max()); st = [0, .8, 1.3, 2, 3, 4.4, 6.2, 8.6, 12, 17, 24, 34, 48]
    st = [s for i, s in enumerate(st) if (i + 1 >= len(st) or st[i + 1] >= lo) and (i == 0 or st[i - 1] <= hi)] or [0]
    out, low = None, None
    L = [im if s < .5 else cv2.filter2D(im, -1, disc(s), borderType=cv2.BORDER_REPLICATE) for s in st]
    if len(L) == 1: return L[0]
    j = np.clip(np.searchsorted(st, c.ravel()).reshape(c.shape) - 1, 0, len(st) - 2); out = np.zeros_like(im)
    for i in range(len(st) - 1):
        m = j == i
        if m.any(): k = np.clip((c[m] - st[i]) / (st[i + 1] - st[i]), 0, 1)[:, None]; out[m] = L[i][m] * (1 - k) + L[i + 1][m] * k
    return out


def light(st):
    """The dial as light, as Blender gets it."""
    d, s = st['dial'], st['size']
    if 'lume' in d:
        im = dials.glowing(d, s)
        if d.get('from'):
            y, x = np.mgrid[:s, :s]; m = dials.smooth((d['open'] * 1.16 - np.hypot(x - s / 2, y - s / 2) / (s / 2)) / .16)[..., None].astype(np.float32)
            im = im * m + dials.glowing({**d, **d['from'], 'from': None}, s) * (1 - m)
        return np.clip(im, 0, 1)
    raw = lambda face, conf: dials.lin(np.asarray(dials_look(face, d, conf, s), np.float32) / 255)
    im = raw(d['face'], d['conf'])
    if d.get('from'):
        old, k = raw(*d['from'][:2]), d['open']; y, x = np.mgrid[:s, :s]; m = np.clip((k * 1.16 - np.hypot(x - s / 2, y - s / 2) / (s / 2)) / .16, 0, 1)[..., None]; m = m * m * (3 - 2 * m)
        im = dials.lin(dials.srgb(im) * m + dials.srgb(old) * (1 - m)).astype(np.float32)
    return im


def dials_look(face, d, conf, s):
    from look import look
    return look('Lucent-' + face, time=d['time'], tilt=d['tilt'], size=s, conf={k: str(v) for k, v in conf.items()}, date=d.get('date', '2026-06-17')).convert('RGB')


def laid(st, P, c, box):
    """The dial in the picture: its light and how much of the pixel it covers."""
    im = light(st); s = im.shape[0]; e = s / 2; x0, y0, x1, y1 = box
    yy, xx = np.ogrid[:s, :s]; m = np.clip(e * .9985 - np.hypot(xx - e + .5, yy - e + .5) + .5, 0, 1).astype(np.float32)
    M = np.array([[1, 0, -x0 - .5], [0, 1, -y0 - .5], [0, 0, 1]]) @ P @ np.array([[1 / e, 0, -1 + .5 / e], [0, -1 / e, 1 - .5 / e], [0, 0, 1]])
    a = np.dstack([im * m[..., None], m]); k = math.sqrt(abs(np.linalg.det(M[:2, :2] / M[2, 2])))
    if k < .75: a = cv2.GaussianBlur(a, (0, 0), .42 * (1 / k - .6))
    w = cv2.warpPerspective(a, M, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC if k > .75 else cv2.INTER_LINEAR)
    return unsharp(np.clip(w, 0, None), c[y0:y1, x0:x1]) * np.float32((st['glow'],) * 3 + (1,))


def one(a):
    src, name, f, old, new = a; p = os.path.join(src, f'{name}-{f:04d}.png'); t0 = time.time()
    b = cv2.imread(p); full = b.shape[1] == W; b = b if full else cv2.resize(b, (W, HH), interpolation=cv2.INTER_CUBIC)
    P, c, T, r = geometry(old); near = r < 1.03; near = cv2.dilate(near.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; ys, xs = np.where(near); g = 60
    box = max(0, xs.min() - g), max(0, ys.min() - g), min(W, xs.max() + g), min(HH, ys.max() + g); x0, y0, x1, y1 = box; T = T[y0:y1, x0:x1, None]
    pic = cv2.cvtColor(b[y0:y1, x0:x1], cv2.COLOR_BGR2RGB).astype(np.float32) / 255; L = untone(dials.lin(pic)).astype(np.float32)
    o, n = laid(old, P, c, box), laid(new, P, c, box)
    # what the glass shows besides the dial: smooth, read where the old dial is dark and even
    rest = L - T * o[..., :3]; lum = o[..., :3].max(2); g_ = cv2.morphologyEx(lum, cv2.MORPH_GRADIENT, np.ones((7, 7), np.uint8))
    lev = .02 * float(np.clip(np.percentile(lum[o[..., 3] > .9], 98) / .35, .08, 1)) if (o[..., 3] > .9).any() else .02      # a weak lamp: also the dark parts are darker
    w = np.exp(-lum / lev - g_ / lev) * (o[..., 3] > .995) + 1e-6; k = 4; q = lambda im: cv2.resize(im, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
    sm, ws = 0, 0
    for s, v in ((3, 1), (10, .05), (34, .002)): ws = ws + v * cv2.GaussianBlur(q(w), (0, 0), s); sm = sm + v * cv2.GaussianBlur(q(np.clip(rest, 0, None) * w[..., None]), (0, 0), s)
    sm = sm / np.maximum(ws, 1e-12)[..., None]; e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)); sm = cv2.GaussianBlur(np.minimum(sm, cv2.morphologyEx(sm, cv2.MORPH_OPEN, e)), (0, 0), 4)      # small light spots are rests of the old dial, not the glass
    sm = cv2.resize(sm, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    cover = np.clip(np.maximum(o[..., 3:], n[..., 3:]) * 60, 0, 1); cover = cv2.GaussianBlur(cover, (0, 0), 1.0)[..., None]
    B = np.minimum(sm, L + .02) * cover + L * (1 - cover)
    y = 255 * dials.srgb(np.clip(tone(B + T * n[..., :3]), 0, 1)) + np.random.default_rng(f).uniform(-.5, .5, L.shape).astype(np.float32) * (cover > 0)
    b[y0:y1, x0:x1] = cv2.cvtColor(np.clip(y + .5, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    out = os.environ.get('OUT') or src; os.makedirs(out, exist_ok=True); cv2.imwrite(os.path.join(out, f'{name}-{f:04d}.png'), b, [cv2.IMWRITE_PNG_COMPRESSION, 3])
    return f'{name} {f} {old["dial"]["face"]} -> {new["dial"]["face"]} {time.time() - t0:.0f}s'


def tasks(src, film, only):
    part = [int(x) for x in (os.environ.get('PART') or '0/1').split('/')]      # 1/3: the second of three machines
    have = lambda n, f: os.path.exists(os.path.join(src, f'{n}-{f:04d}.png')); L = []
    if story and film in story.names():
        O = json.load(open(os.path.join(H, 'old', film + '.json'), encoding='utf-8')); story.GIVEN[film + '@old'] = O
        for f in range(story.load(film)['still']):
            for n, b in ((film, False), (film + '.b', True)):
                if have(n, f): L.append((n, f, story.scene(film + '@old', f, before=b), story.scene(film, f, before=b)))
    else:
        for f in range(shots.REELS[film][1]):
            if have(film, f):
                new = shots.REELS[film][0](f); keep = shots.SIDES, shots.NEAR0, shots.NEAR4; shots.SIDES, shots.NEAR0, shots.NEAR4 = shots.OLD_SIDES, shots.OLD_NEAR0, shots.OLD_NEAR4; old = shots.REELS[film][0](f); shots.SIDES, shots.NEAR0, shots.NEAR4 = keep; L.append((film, f, old, new))
    dark = lambda st: st['glow'] < .001 or (st['dial'].get('day') == 0 and st['dial'].get('lume') == 0)
    for n, f, o, w in L:
        if o['cam'] != w['cam'] and (o['cam'] != w['cam']): w['cam'] = o['cam']
        w['size'] = max(w['size'], o['size'])
    return [(src, n, f, o, w) for n, f, o, w in L if o['dial'] and w['dial'] and o['dial'] != w['dial'] and not (dark(o) and dark(w)) and (not only or f in only)][part[0]::part[1]]


if __name__ == '__main__':
    J = tasks(sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None); print(len(J), 'pictures get another dial', flush=True); cv2.setNumThreads(1)
    free = lambda: next((l.split()[1][:-3] + ' MB free' for l in open('/proc/meminfo') if l.startswith('MemAvail')), '') if os.path.exists('/proc/meminfo') else ''
    import multiprocessing      # a fresh process after some pictures: the drawing keeps many large pictures in memory. Pool, not ProcessPoolExecutor: that one stands still for ever when its workers end (a fault of Python 3.12)
    with multiprocessing.get_context('spawn').Pool(int(os.environ.get('CORES') or os.cpu_count()), maxtasksperchild=int(os.environ.get('FRESH') or 10)) as ex:
        for i, r in enumerate(ex.imap(one, J)):
            if i % 10 == 0 or len(J) < 30: print(r, free(), flush=True)
