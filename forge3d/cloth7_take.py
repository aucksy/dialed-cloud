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


FACES = dict(denim=denim)
if __name__ == '__main__':
    face, src = sys.argv[1:3]
    for n in range(4):
        d = sorted(glob.glob(os.path.join(src, f'kit7-{face}-{n}-*')))
        if d: s = Look(face, n, d[0]); FACES[face](s); s.done()
