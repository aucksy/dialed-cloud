"""JEWEL BOX, second drawing: mother of pearl (pearl.png) and the inner dial of pale silk with a woven sun (silk.png, height in silkh.png).   python info_jewelp_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 1500; K = N / 480
y, x = np.mgrid[:N, :N].astype(np.float32); x = (x + .5) / K - 240; y = 240 - (y + .5) / K
def fbm(beta, seed, low=0.): f = np.fft.rfft2(np.random.default_rng(seed).standard_normal((N, N)).astype(np.float32)); v, u = np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]; q = np.hypot(u, v) * N; q[0, 0] = 1; g = np.maximum(q, low) ** (-beta / 2); g[0, 0] = 0; a = np.fft.irfft2(f * g, (N, N)); return (a / a.std()).astype(np.float32)
gb = lambda a, r: (lambda q: q / q.std())(nd.gaussian_filter(a, r, mode='wrap')); A, B = gb(fbm(3.4, 3, 2.), 34), gb(fbm(3.2, 8, 3.), 26); fine = gb(fbm(2.4, 5, 6.), 5)
# nacre: thin layers, cut at a flat angle: soft lines like a map, between them the colours of a soap skin, all very light
t = (x * .5 + y * .86) / 20 + 1.25 * A + .5 * B; lay = .5 + .5 * np.sin(t * 2.2 + .4 * fine); step = np.abs((t * 1.4) % 1 - .5) * 2; line = np.exp(-(step / .10) ** 2)
PH = float(os.environ.get('PEARL', 0)); hue = t * .55 + .8 * B + PH; g = np.cos(hue); g2 = np.sin(hue * 1.7 + A); shine = np.cos(t * .9 + 1.6 * A + 1. + .8 * PH)
TINT = [(1., .975, .945), (.93, .975, 1.), (1., .94, .925), (1., 1., 1.)][look]
P1, P2, P3 = np.array([.040, -.022, .004]), np.array([-.030, .014, .012]), np.array([.018, .010, -.030]); p = (.935 + (P1 * np.clip(g, 0, 1)[..., None] + P2 * np.clip(-g, 0, 1)[..., None] + P3 * g2[..., None] * .7) * (.8, .8, .9, 1.4)[look] + .042 * shine[..., None] + .020 * (lay[..., None] - .5) - .018 * line[..., None] + .010 * fine[..., None]) * np.array(TINT); 
if look == 3:                                                                  # the black pearl of Tahiti: peacock green, blue and aubergine in deep grey
    s_ = lambda v: .5 + .5 * v; q = (np.array([.055, .170, .165]) * s_(g)[..., None] + np.array([.150, .080, .165]) * s_(-g)[..., None] ** 1.3 + np.array([.040, .080, .170]) * s_(g2)[..., None] * .7) * (.95 + .38 * s_(shine)[..., None]) + .050; p = q + .022 * (lay[..., None] - .5) - .016 * line[..., None] + .008 * fine[..., None]
Image.fromarray((p.clip(0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, 'pearl.png'))
# the woven sun of the inner dial: 72 rays that wave, cut by a machine
r = np.hypot(x, y); a = np.arctan2(x, y); w = np.sin(a * 48 + 1.0 * np.sin(r * 2 * np.pi / 24.)); q = np.abs(w) ** .8; f = np.clip((r - 14) / 40, 0, 1)
Image.fromarray(((.5 + .5 * (q - .5) * f).clip(0, 1) * 65535).astype(np.uint16)).save(os.path.join(out, 'silkh.png')); s = (.97 - (.09 if look != 3 else .30) * (1 - q) * f)[..., None] * np.array([(1., .97, .915), (.95, .98, 1.), (1., .94, .925), (.150, .170, .180)][look]); Image.fromarray((s.clip(0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, 'silk.png'))
