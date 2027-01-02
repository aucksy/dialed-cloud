"""the mown ground of BOUNDARY: stripes, the clay pitch with its creases, worn places. 1440 px, flat light"""
from info_w3_prepkit import *
look, out = arg(); C = [('#62993f', '#467c36', '#d9bf8d', '#b98f5b'), ('#5f9f58', '#3f7f46', '#e0c79b', '#b98f5b'), ('#86a83e', '#658a30', '#d8b98a', '#a87f50'), ('#4f9a5b', '#2f7547', '#dcc59a', '#b08a5c')][look]; a, b, c, d = map(hexa, C)
w = 32.; u = (X + .8 * nz((60, 5)) + .25 * nz(1.2)) / w + .5; k = st(-.05, .05, np.sin(np.pi * u) / np.pi)
g = mixc(b, a, k); blade = nz((3.2, .55)) * .5 + nz((1.6, .4)) * .5; g *= (1 + .075 * blade + .05 * nz(14) + .05 * fb(70))[..., None]; g += (np.clip(nz((2.2, .5)), 1.1, 3) - 1.1)[..., None] * np.array([.05, .06, .02], np.float32)
dx, dy = np.abs(X) - 14, np.abs(Y) - 79; e = np.maximum(dx, dy) + 1.0 * nz(3) + .5 * nz(1); m = st(1.2, -1.2, e); worn = np.exp(-(X / 6) ** 2) * (np.exp(-((np.abs(Y) - 47) / 13) ** 2)); p = mixc(c, d, .55 * worn + .10 * fb(9) + .10 * nz((9, .8))); near = st(9, 0, np.maximum(dx, dy) + 2 * nz(5)) * .30; g = mixc(g, c * .9, near); g = mixc(g, p, m)
cr = np.zeros_like(X)
for s in (1, -1): cr = np.maximum(cr, st(1.1, .5, np.abs(Y * s - 54)) * (np.abs(X) < 16)); cr = np.maximum(cr, st(1.0, .5, np.abs(Y * s - 65)) * (np.abs(X) < 13)); cr = np.maximum(cr, st(1., .5, np.abs(np.abs(X) - 12)) * (Y * s > 54) * (Y * s < 73))
g = mixc(g, hexa('#fbf8ef'), cr * (.9 + .15 * nz(1.5))); save(f'{out}/ground.png', g)
