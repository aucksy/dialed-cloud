"""cloth7_take.py <denim|flannel> <folder with the four cloud folders kit7-<face>-<look>-*>: the pictures of cloth7_kit.py become forge/art/<face>/<look>/ (y goes DOWN here, 0,0 = the middle)."""
import glob, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import cloth6b_take as c6
from cloth6b_take import Look, X, Y, RR, TH, over, ring_line, ramp, night_hand, pic, rgb, shadow

c6.OWN.update(denim='copper', flannel='white'); c6.INK.update(copper='#ffd9c0', white='#fff3ea'); c6.TINT.update(copper='#f0a886', white='#e6e6e8')
LUM = np.array([.3, .59, .11], np.float32)
crisp = lambda a, k=.4: (a + k * (a - nd.gaussian_filter(a, (.8, .8, 0)))).clip(0, 1)
VEIL = {}
SEAM = [217 - 5.2, 217 + 5.2]


def veil(a, b, tint):
    """how much of one colour laid over picture a makes it picture b"""
    d = tint - a; return ((b - a) * d).sum(-1).clip(0) / np.maximum((d * d).sum(-1), 1e-3)


def denim(s):
    """base0 = 10:08; new = the raw cloth, old = the worn cloth: one colour that lies over base0, thread by thread"""
    P = {k: crisp(over(s.get(k))) for k in ('new', 'mid', 'old')}; s.put('base0', P['mid'], q=84); ok = RR < 230; name = lambda c: '#%02x%02x%02x' % tuple(int(v * 255 + .5) for v in c)
    for k in ('new', 'old'):                                                      # the threads lie at the same places in all looks: how much of each one changes is kept once, only its colour is new
        t = P[k][ok]; T = np.percentile(t, 99 if k == 'old' else 4, axis=0).clip(0, 1)
        if s.n == 0: VEIL[k] = veil(P['mid'], P[k], T).clip(0, 1) * (RR < 233); o = np.ones((480, 480, 4)); o[..., 3] = VEIL[k]; s.put(k, o, q=70, a=58)
        A = VEIL[k][ok][:, None]; a, b = P['mid'][ok], P[k][ok]; T = ((b - a * (1 - A)) * A).sum(0) / (A * A).sum(0); s.looks[k] = name(T.clip(0, 1)); out = a * (1 - A) + T.clip(0, 1) * A; print('  ', k, s.looks[k], 'mean difference', (np.abs(out - b).mean(0) * 255).round(1))
    m = over(s.get('marks')); g = np.clip((m.max(-1, keepdims=True) - .06) * 1.1, 0, 1) * m; u = np.radians(TH) * 92 / (2 * np.pi) % 1; dash = np.clip((.40 - np.abs(u - .5)) * 14 + .5, 0, 1)
    seam = sum(np.clip(1.15 - np.abs(RR - r), 0, 1) for r in SEAM) * dash; o = np.maximum(m * .92, (seam * .60)[..., None] * rgb(s.L['thread'])); s.put('night', np.maximum(o, (ring_line(236.6, 1.1) * .45)[..., None] * rgb(s.metal)), q=80); s.hands()


CORD = ['#86102b', '#c8641a', '#1b4ca6', '#0f7d50']                                 # the silk cord round the flannel
WOOL = [None, '#43527e', '#fff3e2', '#46464c']                                     # the colour of the flannel (None: as in the loved picture)
KEEP = {}


class Pin(Look):
    def thin(s):
        """the seconds hand with its glass ball: the line is made clear, the ball keeps its light and gets the colour of the look"""
        a = Look.thin(s); a[..., 3] /= 1.4; q = np.mean([s.get(f'second-{j}') for j in range(4)], 0); q[..., :3] = .35 * q[..., :3] + .65 * np.max([s.get(f'second-{j}')[..., :3] for j in range(4)], 0); y = np.arange(a.shape[0]) - s.K['boxes']['second'][3]; ball = (y > 45)[:, None, None]
        if s.n: v, w = q[..., :3].max(-1, keepdims=True), q[..., :3].min(-1, keepdims=True); c = rgb(CORD[s.n]); q[..., :3] = (c / c.max() * v * (1 - w) + w).clip(0, 1)
        return np.where(ball, q, a)


def flannel(s):
    """flannel (grey, for all looks; one paler for the cream) and its cord: they lie in the middle, the watch slides them. silk0, silk1 = the lining with the wrist at rest and turned. metal = rim and marks with their shadows"""
    l = lambda f: over(s.get(f)) @ LUM; ring = lambda a, b: ramp(RR, a, b)
    if s.n == 0:
        f = s.get('flannel'); g = crisp(f[..., :3], .5) @ LUM; top = np.percentile(g[f[..., 3] > .9], 99.6); KEEP['tint'] = '#%02x%02x%02x' % tuple(int(v * 255) for v in ((f[..., :3][RR < 200].mean(0) / (f[..., :3][RR < 200].mean(0) @ LUM)) * top).clip(0, 1))
        sh = (1 - l('under2') / np.maximum(l('under'), .01)).clip(0, .9); sh = nd.gaussian_filter(np.where(RR > 214, sh, sh[(RR > 214) & (RR < 218)].mean()), .8) * ring(240, 230) * ramp(RR, 208, 212); a = f[..., 3]; o = a + sh * (1 - a)
        for q, e in (('flannel', 1.), ('pale', .42)): v = (g / top).clip(0, 1) ** e; s.put(q, np.dstack([np.repeat((v * a / np.maximum(o, 1e-3))[..., None], 3, -1), o]), q=84, a=70)
        c = s.get('cord'); v = c[..., :3] @ LUM; c[..., :3] = (v / np.percentile(v[c[..., 3] > .8], 92)).clip(0, 1)[..., None]; s.put('cord', c, q=84, a=70)
        KEEP['rim'] = (1 - l('silk0r') / np.maximum(l('silk0'), .01)).clip(0, .85) * ring(236, 233) * ramp(RR, 196, 206)
    for q in ('silk0', 'silk1'): c = crisp(over(s.get(q)), .3) * ramp(RR, 178, 182)[..., None]; s.put(q, c if q == 'silk0' else np.dstack([c, ramp(RR, 178, 182)]), q=84)
    s.put('silk1', Image.open(os.path.join(s.d, 'silk1.webp')).convert('RGBA').resize((384, 384), Image.LANCZOS), q=88); s.out['silk1'][2:4] = [480, 480]      # only seen while the wrist turns: fewer dots, less memory
    s.put('plate', s.get('plate'), -44, -110, 88); s.looks.update(wool=WOOL[s.n] or KEEP['tint'], pic='pale' if s.n == 2 else 'flannel', cord='#%02x%02x%02x' % tuple(int(v) for v in np.clip(rgb(CORD[s.n]) * 255 * 1.18, 0, 255)))
    m, r = s.get('marks'), s.get('rim'); a = m[..., 3]; dark = np.clip(nd.shift(nd.gaussian_filter(a, 1.5), (3.2, 2.6), order=1) * .8 + .35 * nd.gaussian_filter(a, 1.2), 0, .62); dark = 1 - (1 - dark) * (1 - KEEP['rim']); C, A = np.zeros((480, 480, 3)), dark
    for q in (r, m): w = q[..., 3:]; C = C * (1 - w) + q[..., :3] * w; A = A + w[..., 0] * (1 - A)
    s.put('metal', np.dstack([C / np.maximum(A, 1e-3)[..., None], A]), q=88); s.looks['rest'] = s.metal
    if s.n == 0: v = over(m) @ LUM; v = v / np.percentile(v[a > .5], 80); s.put('night', np.repeat(np.maximum(v.clip(0, 1) * .92, ring_line(236.6, 1.1) * .45)[..., None], 3, -1), q=84)
    s.hands(); b = s.K['boxes']['top']; s.put('top', s.get('top'), b[0], -b[3], 88)


FACES = dict(denim=denim, flannel=flannel)
if __name__ == '__main__':
    face, src = sys.argv[1:3]
    for n in range(4):
        d = sorted(glob.glob(os.path.join(src, f'kit7-{face}-{n}-*')))
        if d: s = (Pin if face == 'flannel' else Look)(face, n, d[0]); FACES[face](s); s.done()
