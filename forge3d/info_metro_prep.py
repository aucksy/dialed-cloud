"""the enamel of METRO: warm white with a few chips at the edge where the iron shows.   python info_metro_prep.py <look> <folder>"""
import sys
from info_b6prep import *
from scipy import ndimage as nd
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); s = Sheet(4); n = s.n; y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = x / s.K - 240, 240 - y / s.K
base = rgb(('#f3f1ea', '#142238', '#f0e2c4', '#17181b')[look]); im = np.ones((n, n, 3), np.float32) * base; im *= (1 + .010 * cloudy(n, 2.6, 1))[..., None]; e = cloudy(n, 2.2, 4)
for a, r, R in ((33, 238, 7), (36.5, 240, 5), (118, 240, 8), (203, 239, 6), (251, 240, 9), (256, 239.5, 4.5), (322, 240, 5)):
    d = np.hypot(x - r * np.sin(np.radians(a)), y - r * np.cos(np.radians(a))) / R + .16 * e; k = np.clip((1.22 - d) * 5, 0, 1); im = mixin(im, k, rgb('#39424c')); k = np.clip((1.0 - d) * 6, 0, 1); im = mixin(im, k, rgb('#15161a')); k = np.clip((.72 - d) * 4, 0, 1) * np.clip(.6 + .3 * cloudy(n, 1.4, 9), 0, 1); im = mixin(im, k, rgb('#7a3a1c'))
save(im, out, 'metro.png')
