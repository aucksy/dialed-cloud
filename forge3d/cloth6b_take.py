"""cloth6b_take.py <camel|tartan|silk> <folder with the four cloud folders kit6b-<face>-<look>-*>: the pictures of cloth6b_kit.py become forge/art/<face>/<look>/ (y goes DOWN here, 0,0 = the middle)."""
import glob, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import take
from take import lin, back, trim, shadow, save, ROOT
from cloth_take import small, pic, rgb

INK = dict(champ='#ffe9c8', old='#f6e2b8', fine='#f8e4b6', gold='#fbe3b4', steel='#eef2f6', rose='#fbd9c8', deeprose='#fbd9c8', bronze='#f8e8cb')
TINT = dict(champ='#efd9b4', old='#ecc987', fine='#ecc987', gold='#ecc987', steel='#e2e6ea', rose='#eeb79d', deeprose='#eeb79d', bronze='#e9c998')   # the thin edge of a hand in the night
THIN = dict(deeprose='#a04e34', bronze='#3a2414')                                   # on a light cloth the thin seconds hand is dark
OWN = dict(camel='champ', tartan='old', silk='fine')
Y, X = np.mgrid[0:480, 0:480] - 239.5; RR = np.hypot(X, Y); TH = np.degrees(np.arctan2(X, -Y)) % 360
ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
smooth = lambda t: t * t * (3 - 2 * t)


def night_hand(a, metal, w=1.15, inside=.16):
    q = 8; H, W = a.shape[:2]; m = np.asarray(Image.fromarray(a[..., 3].astype(np.float32)).resize((W * q, H * q), Image.BICUBIC)); m = nd.gaussian_filter(m, q * .35) > .5; d = nd.distance_transform_edt(m) / q; e = np.clip((w + .15 - d) * 4, 0, 1)[..., None]
    c = rgb(metal) * (e + inside * (1 - e)); o = np.dstack([c * m[..., None], m]).reshape(H, q, W, q, 4).mean((1, 3)); return np.dstack([o[..., :3] / np.maximum(o[..., 3:], 1e-4), o[..., 3]])


def sharp(im, folder, name, q, out, x, y):
    """take.save, but the colours of the threads stay sharp: a WebP keeps colour at half the size, and stripes of one dot lose theirs"""
    real = Image.Image.save
    def go(self, p, *a, **k): return real(self, p, *a, **(dict(k, use_sharp_yuv=True) if str(p).endswith('.webp') else k))
    Image.Image.save = go
    try: save(im, folder, name, q, out, x, y)
    finally: Image.Image.save = real


class Look:
    def __init__(s, face, n, src, keep=()):
        s.face, s.n, s.src = face, n, src; s.K = json.load(open(os.path.join(src, 'kit.json'))); s.L = s.K['L']; s.d = os.path.join(ROOT, 'forge', 'art', face, str(n)); os.makedirs(s.d, exist_ok=True); [os.remove(os.path.join(s.d, f)) for f in os.listdir(s.d)]; s.out = {}
        s.k = Image.open(s.P('marks')).width // 480; m = s.L.get('metal', OWN[face]); s.metal = TINT[m]; s.looks = dict(n=s.L['n'], ink=INK[m], metal=TINT[m])

    P = lambda s, f: os.path.join(s.src, f + '.png')
    get = lambda s, *f: small(*[s.P(x) for x in f], k=s.k)
    def put(s, name, im, x=-240, y=-240, q=86, a=100): take.ALPHA = a; sharp(im if isinstance(im, Image.Image) else pic(im), s.d, name, q, s.out, x, y); take.ALPHA = 100

    def thin(s):
        """the seconds hand is thinner than a dot of the watch: it takes the light of its brightest side and stays a clear line"""
        q = [s.get(f'second-{j}') for j in range(4)]; a = max(q, key=lambda v: (v[..., :3] * v[..., 3:]).sum()).copy(); dark = THIN.get(s.L.get('metal')); a[..., :3] = np.maximum(a[..., :3], rgb(s.metal) * .9) if not dark else rgb(dark); a[..., 3] = np.clip(a[..., 3] * 1.5, 0, 1); return a

    def hands(s, second=True, dark=dict(hour=(3.4, .50), minute=(4.2, .45), second=(3., .36))):
        for part in ('hour', 'minute') + (('second',) if second else ()) + ('cap',):
            b_ = s.K['boxes'][part]; at = b_[0], -b_[3]; ims = {part: s.thin()} if part == 'second' else {part: s.get('cap')} if part == 'cap' else {f'{part}{j}': s.get(f'{part}-{j}') for j in range(8)}
            if part in ('hour', 'minute'):                                          # where both sides of a hand lie away from the lamps it would be grey: never darker than most of the others
                if s.face == 'camel':                                              # a leaf has many small faces: straight up and down each one caught another lamp and it looked dirty. There it takes the light of its neighbours: one side bright, one side darker
                    for q, (l, d) in ((0, (7, 1)), (4, (3, 5))): v = .72 * ims[f'{part}{l}'] + .28 * ims[f'{part}{d}']; g = v[..., :3] @ np.array([.3, .59, .11], np.float32); v[..., :3] = (np.clip(g * 1.35, 0, 1)[..., None] * rgb(s.metal) * (1.06, 1., .9)).clip(0, 1); ims[f'{part}{q}'] = v
                li = {q: float((a[..., :3].mean(-1) * a[..., 3]).sum() / a[..., 3].sum()) for q, a in ims.items()}; want = np.median(list(li.values())) * .97; ims = {q: np.dstack([1 - (1 - a[..., :3].clip(0, 1)) ** float(np.clip((want / li[q]) ** 1.5, 1, 1.9)), a[..., 3]]) for q, a in ims.items()}
            first = next(iter(ims.values())); b = pic(first).getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); x, y = at[0] + b[0], at[1] + b[1]
            for name, a in ims.items(): s.put(name, pic(a).crop(b), x, y, 88)
            if part in dark: im, x2, y2 = shadow(pic(first), *at, *dark[part]); s.put(part + 'shade', im, x2, y2, 60)
            if part in ('hour', 'minute'): s.put(part + 'night', pic(night_hand(first, s.metal)).crop(b), x, y, 88)

    def done(s):
        json.dump(dict(name=s.face, look=s.n, wells=[], looks=s.looks, art=s.out), open(os.path.join(s.d, 'art.json'), 'w')); print(s.face, s.n, s.L['n'], sum(os.path.getsize(os.path.join(s.d, f)) for f in os.listdir(s.d)) // 1024, 'KB', {q: os.path.getsize(os.path.join(s.d, f'{q}.{v[4]}')) // 1024 for q, v in s.out.items() if v[2] > 200}, flush=True)


over = lambda a: a[..., :3] * a[..., 3:]                                              # on black
ring_line = lambda r, w: np.clip(w / 2 + .5 - np.abs(RR - r), 0, 1)


def camel(s):
    """base0 = no light in the horn; lit = the ring with light all round, clear outside the ring; a soft wedge (camel.py) uncovers a part of it"""
    b, l = over(s.get('base0')), over(s.get('lit')); cl = (RR < 182)[..., None]; b = np.where(cl, (b + .55 * (b - nd.gaussian_filter(b, (.9, .9, 0)))).clip(0, 1), b); s.put('base0', b, q=91)   # the wool a little sharper: a small picture gets soft
    a = ramp(RR, 184.5, 187.5); s.put('lit', np.dstack([l * (a > 0)[..., None] * (1 - np.array([0., .06, .23], np.float32) * (s.n != 1) * (ramp(RR, 188, 191) * ramp(RR, 234, 231))[..., None]), a]), q=84, a=60)
    m = over(s.get('marks')); w = np.clip(1 - np.abs(RR - 211) / 21, 0, 1) ** .7
    glow = np.clip(l * np.array([1.12, .98, .8], np.float32) - .12, 0, 1) * (w * .42)[..., None]                       # in the night the horn glows, only softly
    line = (ring_line(188.6, 1.1) * .55 + ring_line(236.6, 1.1) * .40)[..., None] * rgb(s.metal); s.put('night', np.maximum(np.maximum(m * .92, line), 0), q=88); v = glow.max(-1, keepdims=True); s.put('ember', pic(np.dstack([nd.gaussian_filter(glow / np.maximum(v, 1e-3), (3, 3, 0)), v])).resize((240, 240), Image.LANCZOS), -120, -120, q=86, a=80); s.hands()


CHECK = (157.3, -89.3), (-36.6, 209.9)                                             # where the metal threads of the check run: x of the upright ones, y of the lying ones


def tartan(s):
    """base0 = the cloth outside; disc = the round middle in its brightest light, shade0..5 = what each of six lamps leaves dark on it (the same threads in all looks: kept once)"""
    b = over(s.get('base0')); s.put('base0', b, q=88); y, x = np.mgrid[0:304, 0:304] - 151.5; r = np.hypot(x, y); D = [s.get(f'disc-{k}')[..., :3] for k in range(6)]; lum = np.array([.3, .59, .11], np.float32)
    crisp = lambda a: (a + .5 * (a - nd.gaussian_filter(a, (.8, .8, 0)))).clip(0, 1); D = [crisp(d) for d in D]; mean = np.mean(D, 0); top = (mean * (np.max([d @ lum for d in D], 0) / np.maximum(mean @ lum, .004))[..., None]).clip(0, 1); edge = ramp(r, 148.2, 147.2)   # a turning picture gets a little soft on the watch: the threads are sharpened before
    two = [np.asarray(Image.open(s.P(f'disc-{k}')).convert('RGB').resize((608, 608), Image.BOX), np.float32) / 255 for k in range(6)]; t = np.mean(two, 0); gain = np.max([d @ lum for d in D], 0) / np.maximum(mean @ lum, .004); t = (t + .6 * (t - nd.gaussian_filter(t, (1.6, 1.6, 0)))) * np.kron(nd.gaussian_filter(gain, .5), np.ones((2, 2)))[..., None]; e2 = np.kron(edge, np.ones((2, 2)))
    s.put('disc', pic(np.dstack([t.clip(0, 1), e2])).resize((456, 456), Image.LANCZOS), -152, -152, 78, 70)   # half as large again as it is shown: it turns, and the colour of each thread stays
    if s.n == 0:
        for k, d in enumerate(D): v = (1 - (d @ lum) / np.maximum(top @ lum, .004)).clip(0, 1) * (r < 147.6); o = np.zeros((304, 304, 4)); o[..., 3] = v; s.put(f'shade{k}', o, -152, -152, 60, 60)
    q = s.get('ring'); a = q[..., 3]; dark = np.clip(nd.shift(nd.gaussian_filter(a, 2.4), (3.4, 2.8), order=1) * 1.0 + .5 * nd.gaussian_filter(a, 1.6), 0, .62) * (r < 147); o = a + dark * (1 - a); s.put('ring', np.dstack([q[..., :3] * (a / np.maximum(o, 1e-4))[..., None], o]), -152, -152, 88)
    bx = s.K['boxes']['pointer']; at = bx[0], -bx[3]; ims = [s.get(f'pointer-{k}') for k in range(8)]; [s.put(f'pointer{k}', im, *at, 90) for k, im in enumerate(ims)]; im, x2, y2 = shadow(pic(ims[0]), *at, 1.8, .5); s.put('pointershade', im, x2, y2, 60)
    s.put('pointernight', night_hand(ims[0], s.metal, .9), *at, 88)
    def lines(img, X, Y, soft=1.7):                                                # the metal threads alone, for the night
        v = img @ lum; g = np.clip((v - .75 * nd.gaussian_filter(v, 5)) * 3.2, 0, 1); near = np.maximum.reduce([np.clip(soft - np.abs(X - c), 0, 1) for c in CHECK[0]] + [np.clip(soft - np.abs(Y - c), 0, 1) for c in CHECK[1]]); return g * near
    m = over(s.get('marks')); out = lines(b, X, Y) * ramp(RR, 149, 151) * ramp(RR, 232, 230); rings = ring_line(148, 1.3) * .62 + ring_line(236.6, 1.1) * .42
    if s.n == 0:                                                                   # for the night: once, in grey; the watch gives it the colour of the metal
        g = np.maximum(m.max(-1) * .95, np.maximum(out * .62, rings)); s.put('night', np.repeat(g[..., None], 3, -1), q=88); v = lines(np.mean(D, 0), x, y) * (r < 146); o = np.ones((304, 304, 4)); o[..., 3] = v * .62; s.put('nightdisc', o, -152, -152, 80, 80)
    s.hands(second=False)


def silk(s, N=8):
    """wave0..7 = the light that runs over the silk (small and soft, the watch fades one into the next: together they are one wave); threads = the light and shadow of the threads, the same for all looks; metal = rim, marks and date plate"""
    import cloth6b_kit as kit
    src0 = os.path.dirname(s.src) + '/' + next(d for d in sorted(os.listdir(os.path.dirname(s.src))) if d.startswith('kit6b-silk-0')); lum = np.array([.3, .59, .11], np.float32); k0 = Image.open(src0 + '/flat.png').width // 480
    F = over(small(src0 + '/flat.png', k=k0)) @ lum; f0 = np.percentile(F[RR < 225], 99.7); A = np.clip(F / f0, 0, 1)
    if s.n == 0: o = np.zeros((480, 480, 4)); o[..., 3] = 1 - A; s.put('threads', o, q=60, a=80)
    fine = lambda p, n=960: kit.wave(p)(*(lambda v: np.meshgrid(v, -v))((np.arange(n) + .5) / n * 480 - 240)); half = lambda a, k: a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, *a.shape[2:]).mean((1, 3))
    c = over(s.get('cloth0')); m = half(fine(0.), 2); ok = (RR < 222) & (A > .35); t = np.linspace(0, 1, 33); w = lambda v: np.maximum(0, 1 - np.abs(v[ok][None] - t[:, None]) * 32)
    W = w(m); full = W.sum(1); lut = np.stack([(W * (c[ok][:, i] / A[ok])[None]).sum(1) / np.maximum(full, 1) for i in range(3)], 1); good = full > 40; lut = np.stack([nd.gaussian_filter1d(np.interp(t, t[good], lut[good, i]), .8) for i in range(3)], 1)
    if s.n == 3: g = lut @ lum; lut = np.minimum(g[:, None] + 1.18 * (lut - g[:, None]), 1); lut = np.minimum(lut, lut[:, :1] * np.array([1., .90, .74]))   # champagne: a white light on it looked blue beside the warm silk
    look = lambda m: np.stack([np.interp(m, t, lut[:, i]) for i in range(3)], -1)
    for k in range(N): s.put(f'wave{k}', half(look(fine(k / N)), 4), -120, -120, q=93)
    err = (look(m) * A[..., None] - c)[ok]; print('   silk', s.n, 'made against drawn: mean difference', round(float(np.abs(err).mean() * 255), 1), 'of 255', lut[[0, 10, 20, 32]].round(2).tolist())
    q = s.get('metal'); s.put('metal', q, q=88); s.looks['crest'] = '#%02x%02x%02x' % tuple(int(v * 255) for v in look(np.array(.9)).clip(0, 1))
    if s.n == 0:                                                                   # for the night, once in grey: marks and rim (colour of the metal), and a few crests of the wave (colour of the silk)
        mk = over(s.get('marks')).max(-1); s.put('night', np.repeat(np.maximum(mk * .95, ring_line(236, 1.2) * .5)[..., None], 3, -1), q=88); crest = np.clip((half(fine(0.), 4) - .60) * 3, 0, 1); y, x = np.mgrid[0:240, 0:240] * 2. - 239; crest = crest * ramp(np.hypot(x, y), 232, 215) * (1 - (np.abs(x - 176) < 36) * (np.abs(y) < 17)); s.put('crest', np.dstack([np.ones((240, 240, 3)), crest * .36]), -120, -120, 80, 80)
    s.hands()


FACES = dict(camel=camel, tartan=tartan, silk=silk)
if __name__ == '__main__':
    face, src = sys.argv[1:3]
    for n in range(4):
        d = sorted(glob.glob(os.path.join(src, f'kit6b-{face}-{n}-*')))
        if d: s = Look(face, n, d[0]); FACES[face](s); s.done()
