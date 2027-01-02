"""wow_b33_take.py <tempo|breeze|swing|veranda> <folder with wowkit-<scene>-<look>-*>: the pictures of wow_b33.py become forge/art/<face>/<look>/ (y goes DOWN here, 0,0 = the middle).
A hard sun throws the shape of a thing on the wall: so a shadow is the shape itself, in the colour of the wall in the shade. Shadows in that one colour can lie over each other."""
import glob, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import take
from take import ROOT
from cloth_take import small, pic, rgb
from cloth6b_take import night_hand, sharp, ring_line, ramp, RR, X, Y

SCENE = dict(tempo='metronome', breeze='deskfan', swing='swing', veranda='sector'); LUM = np.array([.3, .59, .11], np.float32); ROUND = np.clip(240.5 - RR, 0, 1); KEEP = {}
HEX = lambda c: '#%02x%02x%02x' % tuple(int(v * 255 + .5) for v in np.clip(c, 0, 1))
over = lambda a: a[..., :3] * a[..., 3:]
white = lambda a, c=1.: np.dstack([np.full((*a.shape, 3), c), a])
LOOKS = dict(tempo=[dict(n='Red', ink='#fff8ec'), dict(n='Yellow', ink='#2c1710'), dict(n='Green', ink='#fff8ec'), dict(n='Blue', ink='#fff8ec')],
             breeze=[dict(n='Mint', ink='#8fe3cd'), dict(n='Peach', ink='#ffc0aa'), dict(n='Sky', ink='#abd0f8'), dict(n='Lilac', ink='#cdbcf2')],
             swing=[dict(n='Pink', ink='#fffaf0'), dict(n='Orange', ink='#fffaf0'), dict(n='Blue', ink='#fffaf0'), dict(n='Green', ink='#fffaf0')],
             veranda=[dict(n='White', ink='#7d9dff', tint='#ffffff'), dict(n='Blush', ink='#ff8f8f', tint='#f8d0c6'), dict(n='Sky', ink='#a9c6ee', tint='#c2dbef'), dict(n='Sage', ink='#a8d8bc', tint='#cfdcc4')])


class Take:
    def __init__(s, face, n, src):
        s.face, s.n, s.src = face, n, src; s.L = dict(LOOKS[face][n]); s.d = os.path.join(ROOT, 'forge', 'art', face, str(n)); os.makedirs(s.d, exist_ok=True); [os.remove(os.path.join(s.d, f)) for f in os.listdir(s.d)]; s.out = {}; s.B = json.load(open(os.path.join(src, 'kit.json')))['boxes']
    P = lambda s, f: os.path.join(s.src, f + '.png')
    get = lambda s, f: small(s.P(f), k=3)
    def put(s, name, a, x=-240, y=-240, q=88, alpha=100): take.ALPHA = alpha; sharp(a if isinstance(a, Image.Image) else pic(a), s.d, name, q, s.out, x, y); take.ALPHA = 100
    def one(s, name, a=None, part=None, q=90): b = s.B[part or name]; s.put(name, s.get(name) if a is None else a, b[0], -b[3], q)
    def fine(s, name, x=None, y=None):
        """a thin thing that swings: twice as many dots as it is shown with, so it stays one sharp line at every angle"""
        b = s.B[name]; a = np.asarray(Image.open(s.P(name)).convert('RGBA'), np.float32) / 255; h, w = a.shape[:2]; W, H = b[2] - b[0], b[3] - b[1]; a[..., :3] *= a[..., 3:]; c = np.dstack([np.asarray(Image.fromarray(a[..., i]).resize((2 * W, 2 * H), Image.LANCZOS)) for i in range(4)]).clip(0, 1); c = np.dstack([c[..., :3] / np.maximum(c[..., 3:], 1e-3), c[..., 3]])
        if name == 'rod': v = c[..., :3]; grey = np.clip(1 - (v.max(-1) - v.min(-1)) * 6, 0, 1)[..., None]; x = (np.arange(2 * W) + .5) / 2 + b[0]; c[..., :3] = (v * (1 + .12 * grey) + grey * (.20 * np.exp(-((x + .5) / .95) ** 2))[None, :, None]).clip(0, 1)      # the bright line of polished steel
        s.put(name, c, b[0], -b[3], 92); s.out[name][2:4] = [W, H]
    def shade(s, name, a, x, y, blur=1.2, q=60):
        """the shape alone, a little soft, white: the watch gives it the colour of the shade"""
        m = int(blur * 3) + 2; a = nd.gaussian_filter(np.pad(a, m), blur); s.put(name, white(a), x - m, y - m, q, 80)
    def hands(s, edge=None):
        for p in ('hour', 'minute'):
            for k in range(8): s.one(f'{p}{k}', s.get(f'{p}-{k}'), p)
            a = s.get(f'{p}-0'); s.one(p + 'night', night_hand(a, s.L['ink'], *((1.7, .5) if s.face == 'veranda' else (1.3, .14))), p); b = s.B[p]; s.shade(p + 'shade', a[..., 3], b[0], -b[3], 1.)
        s.one('cap')
    def done(s): json.dump(dict(name=s.face, look=s.n, wells=[], looks=s.L, art=s.out), open(os.path.join(s.d, 'art.json'), 'w')); print(s.face, s.n, s.L, sum(os.path.getsize(os.path.join(s.d, f)) for f in os.listdir(s.d)) // 1024, 'KB', flush=True)


def edge(a, w=1.2):
    """a thin line on the edge of a shape"""
    q = 4; H, W = a.shape; m = np.asarray(Image.fromarray(np.pad(a, 2).astype(np.float32)).resize(((W + 4) * q, (H + 4) * q), Image.BICUBIC)) > .5; d = nd.distance_transform_edt(m) / q; return (np.clip((w + .15 - d) * 4, 0, 1) * m).reshape(H + 4, q, W + 4, q).mean((1, 3))[2:-2, 2:-2]


def full(s, name, boxes=None):
    a = s.get(name); b = s.B[name]; o = np.zeros((480, 480, 4), np.float32); o[240 - b[3]:240 - b[3] + a.shape[0], 240 + b[0]:240 + b[0] + a.shape[1]] = a; return o


def tempo(s):
    base = s.get('base')[..., :3]; s.put('base', base * ROUND[..., None], q=90)
    if s.n == 0:                                                                   # how dark the wall is in the shade of the box
        f = s.get('full')[..., :3]; r = (f @ LUM) / (base @ LUM); where = (r < .85) & (np.abs(X - 78) < 26) & (Y > 0) & (Y < 120); KEEP['r'] = np.percentile((f / np.maximum(base, .01))[where], 25, axis=0); print('   shade', KEEP['r'].round(2), where.sum())
        t = full(s, 'tower'); s.shade('towershade', t[..., 3], -240, -240, 2.0)
        for q in ('rod', 'weight'): b = s.B[q]; s.shade(q + 'shade', s.get(q)[..., 3], b[0], -b[3], 1.8)
        im = Image.new('L', (1920, 1920)); w = lambda y: 34 + (140 - y) * .148 - 16; ImageDraw.Draw(im).polygon([((240 + x) * 4, (240 - y) * 4) for x, y in ((-w(-60), -60), (-w(121), 121), (w(121), 121), (w(-60), -60))], fill=255); s.put('window', white(np.asarray(im.resize((480, 480), Image.LANCZOS), np.float32) / 255), q=60)
        s.fine('rod'); s.fine('weight'); s.one('hub')
        g = edge(t[..., 3], 1.3); win = np.asarray(im.resize((480, 480), Image.LANCZOS), np.float32) / 255; line = np.maximum(g * (Y < 151) * .95, edge(win, 1.2) * .8); line = np.maximum(line, np.clip(1.2 - np.abs(Y - 153), 0, 1) * (RR < 236) * .9); KEEP['night'] = line; s.put('lines', white(line), q=60, alpha=80)
    m = (np.abs(X - 100) < 30) & (np.abs(Y - 20) < 60); s.L.update(shade=HEX(np.median(base[m], 0) * (KEEP['r'] if s.n == 0 else np.array([.76, .75, .77]))), wall=HEX(np.clip(np.median(base[m], 0) * 1.12, 0, 1))); s.one('tower'); s.one('shelf')


def swing(s):
    base = s.get('base')[..., :3] * ROUND[..., None]; s.put('base', base, q=88); s.put('sky', base[:136], q=90)
    if s.n == 0:
        f = s.get('full')[..., :3]; r = (f @ LUM) / np.maximum(base @ LUM, .01); a = s.get('swing'); b = s.B['swing']; where = (r < .85) & (Y > 80) & (Y < 112) & (np.abs(X - 40) < 40); KEEP['r'] = np.percentile((f / np.maximum(base, .01))[where], 30, axis=0); print('   shade', KEEP['r'].round(2), where.sum())
        s.fine('swing'); s.shade('swingshade', nd.grey_dilation(a[..., 3], size=(1, 3)), b[0], -b[3], 1.3); y = np.arange(a.shape[0]) - b[3]; seat = a[..., 3] * ((y > 62) & (y < 82))[:, None]; s.shade('seatshade', seat, b[0], -b[3], 1.3)
    m = (np.abs(X) < 60) & (np.abs(Y - 40) < 30); s.L.update(shade=HEX(np.median(base[m], 0) * (KEEP['r'] if s.n == 0 else .75)), wall=HEX(np.median(base[m], 0)))


def leaves(s, base):
    """the shadows of the leaves: the same twigs as in wow8.py, drawn flat; they reach out of the dial, so that they can move"""
    g = np.random.default_rng(11); k, N = 3, 720; r = (s.get('full')[..., :3] @ LUM) / np.maximum(base @ LUM, .01)
    for j, ((x0, y0), a0, n, L0, H, bend) in enumerate((((258, 96), 288, 12, 250, 84, 22), ((206, 250), 236, 9, 170, 110, -16), ((262, -70), 262, 7, 130, 74, 26))):
        im = Image.new('L', (N * k, N * k)); d = ImageDraw.Draw(im); go = 1.3764 * H; hi = 1100 * math.sin(math.radians(36)); fx, fy = 890 * math.sin(math.radians(312)), 890 * math.cos(math.radians(312)); z = (hi - 4.5) / (hi - H); dx, dy = math.sin(math.radians(312)) * go, math.cos(math.radians(312)) * go; q = lambda V: [((fx + (x + dx - fx) * z + N / 2) * k, (N / 2 - fy - (y + dy - fy) * z) * k) for x, y in V]      # the lamp stands near: the shadow is a little larger than the leaf
        P = [np.array([x0, y0], float)]; a = a0
        for i in range(n): a += bend / n; P.append(P[-1] + np.array([math.sin(math.radians(a)), math.cos(math.radians(a))]) * L0 / n)
        w = np.linspace(1.9, .5, len(P)); [d.line(q([P[i], P[i + 1]]), fill=255, width=round((w[i] + w[i + 1]) * k)) for i in range(n)]
        def leaf(p, a, L, w, H, dr): t = np.linspace(0, 1, 14); wd = w * np.sin(np.pi * t ** .8) ** .9; A = math.radians(a); e, m = np.array([math.sin(A), math.cos(A)]), np.array([math.cos(A), -math.sin(A)]); mid = np.array(p)[None] + e[None] * (t * L)[:, None] + m[None] * (dr * t ** 2 * L)[:, None]; d.polygon(q(np.concatenate([mid + m * wd[:, None], (mid - m * wd[:, None])[::-1]])), fill=255)
        for i, p in enumerate(P[1:], 1): [leaf(p, a0 + bend * i / n + sd * g.uniform(34, 62), g.uniform(46, 64) * (1 - .3 * i / n), g.uniform(6., 8.4), H, sd * g.uniform(-.1, .25)) for sd in (-1, 1)]
        v = nd.gaussian_filter(np.asarray(im.resize((N, N), Image.BOX), np.float32) / 255, 1.2 + H / 110); c = v[120:600, 120:600]; ok = (c > .9) & (RR < 200); print('   leaves', j, ok.sum(), np.median(r[ok]).round(3) if ok.any() else ''); KEEP.setdefault('dark', .245)
        o = np.zeros((N // 2, N // 2, 4)); o[..., 3] = v.reshape(N // 2, 2, N // 2, 2).mean((1, 3)) * KEEP['dark']; s.put(f'leaves{j}', o, -360, -360, 60, 80)


def veranda(s):
    if s.n == 0:
        base = s.get('base')[..., :3]; s.put('base', base * ROUND[..., None], q=91); leaves(s, base); a = np.maximum(ramp(RR, 205.6, 206.6) * ramp(RR, 210.6, 209.6), ramp(RR, 236.4, 237.4)) * ROUND; s.put('rings', np.dstack([base, a]), q=88, alpha=70)
        dark = 1 - ramp(base @ LUM, .30, .72); dark = dark * (1 - a) * (RR < 236); dark = np.maximum(dark * ~((RR < 150) & (np.hypot(X, Y - 98) > 48)), 0) * .9; s.put('lines', white(np.maximum(dark, ring_line(237, 1.1) * .4)), q=60, alpha=90)
    s.hands(); q = [s.get(f'second-{k}') for k in range(4)]; k = max(range(4), key=lambda j: over(q[j]).sum()); a = q[k]; s.B[f'second-{k}'] = s.B['second']; s.fine(f'second-{k}'); s.out['second'] = s.out.pop(f'second-{k}'); [os.replace(os.path.join(s.d, f'second-{k}.{e}'), os.path.join(s.d, f'second.{e}')) for e in ('webp', 'png') if os.path.exists(os.path.join(s.d, f'second-{k}.{e}'))]; b = s.B['second']; s.shade('secondshade', a[..., 3], b[0], -b[3], .8)


def breeze(s):
    base = s.get('base')[..., :3]; s.put('base', base * ROUND[..., None], q=90); b = s.B['blades']; P = [s.get(f'blades-{k}') for k in range(3)]; M = np.mean([np.rot90(p, q) for p in P for q in range(4)], 0)      # the blade under every lamp: what stays is its own form
    a = M[..., 3]; M = np.dstack([M[..., :3], a])
    if s.n == 0:
        sh = s.get('shade')[..., :3]; r = sh / np.maximum(base, .01); l = r @ LUM; KEEP['r'] = np.percentile(r[RR < 230], 4, axis=0); lo = KEEP['r'] @ LUM; v = np.clip((1 - l) / (1 - lo), 0, 1) * ramp(RR, 243, 236); print('   shade', KEEP['r'].round(2)); s.put('cageshade', white(v), q=60, alpha=80); s.shade('bladeshade', a, b[0], -b[3], 3.0)
        turned = lambda im, k: nd.rotate(im, -30 * k, reshape=False, order=1)      # clockwise: the blade as it stands under the lamp in picture k
        up = dn = 0
        W = np.clip(nd.distance_transform_edt(a > .5) / 12, 0, 1) ** 2      # the edges of a blade say nothing about the light
        for k in range(3): up = up + turned((over(P[k]) @ LUM * W).astype(np.float32), k); dn = dn + turned((M[..., :3] @ LUM * a * W).astype(np.float32), k)
        R = nd.gaussian_filter(up, 2.6) / np.maximum(nd.gaussian_filter(dn, 2.6), 1e-3); ok = dn > .03; top = np.percentile(R[ok], 97); KEEP['top'] = top; i = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); R = R[tuple(i)]; R = np.where(ok, R, nd.gaussian_filter(R, 4)); f = (1 - R / top).clip(0, .8); o = np.zeros((*f.shape, 4)); o[..., 3] = f; s.put('field', o, b[0], -b[3], 60, 80)
        gl = 0                                                                     # the bright window that the lacquer shows: it stands still too, and each blade runs through it
        for k in (0,): S = turned((over(P[k]) @ LUM).astype(np.float32), k); m_ = turned((M[..., :3] @ LUM * a).astype(np.float32), k); w = turned(W.astype(np.float32), k); gl = np.maximum(gl, nd.gaussian_filter((S - m_ * R - .016).clip(0), .7) * w.clip(0, 1))
        o = np.ones((*f.shape, 4)); o[..., 3] = (gl * 9).clip(0, .6) * (np.hypot(*(np.mgrid[0:f.shape[0], 0:f.shape[1]] - f.shape[0] / 2 + .5)) > 34); s.put('gloss', o, b[0], -b[3], 60, 80); print('   gloss', np.percentile(gl[ok], (50, 90, 98)).round(3)); print('   field', top.round(2), np.percentile(f[ok], (5, 50, 95)).round(2)); s.one('cage')
        c = full(s, 'cage'); n = ring_line(214, 1.4) * .8 + ring_line(40, 1.2) * .6 * (RR < 60); t = np.degrees(np.arctan2(X, -Y)); d = np.abs((t + 15) % 30 - 15); n = np.maximum(n, np.clip(1.1 - np.radians(d) * RR, 0, 1) * (RR > 41) * (RR < 213) * .34)
        for q in range(12): h = math.radians(q * 30); n = np.maximum(n, np.clip((5.4 if q % 3 else 7.2) - np.hypot(X - 214 * math.sin(h), Y + 214 * math.cos(h)) + .5, 0, 1) * .85)
        s.put('night', n[..., None] * rgb('#f0c987'), q=84)
    M[..., :3] = (M[..., :3] * KEEP['top']).clip(0, 1); s.one('blades', M, q=86); m = RR < 200; s.L.update(shade=HEX(np.median(base[m], 0) * (KEEP['r'] if s.n == 0 else .74))); s.hands()


if __name__ == '__main__':
    face, src = sys.argv[1:3]
    for n in range(4):
        d = sorted(glob.glob(os.path.join(src, f'wowkit-{SCENE[face]}-{n}-*')))
        if d: s = Take(face, n, d[0]); globals()[face](s); s.done()
