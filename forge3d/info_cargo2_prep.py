"""prints for CARGO: clean pale concrete with fine joints and lanes, small waves.   python info_cargo2_prep.py <look> <folder>"""
from info_r3prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 2000; S = N / 500; X, Y = grid(N, 250.); BASE, PAINT = [('#ddd5c6', '#f7f3ea'), ('#d6d8dc', '#ffffff'), ('#e2cdb8', '#fdf3e4'), ('#cfd6d0', '#f6f7f0')][look]
f1, f2, f3, f4 = fbm(N, 2.8, 1), fbm(N, 1.9, 2), fbm(N, .7, 3), fbm(N, 3., 4)
c = hexa(BASE) * (.94 + .075 * f1 + .03 * f2 + .03 * f3)[..., None]; pan = ((np.floor((X + 300) / 62) * 7 + np.floor((Y + 314) / 62) * 13) % 5) / 5; c = c * (.985 + .03 * pan)[..., None]
line = lambda v, w: np.clip((w / 2 - np.abs(v)) * S + .5, 0, 1); j = np.maximum(line((X + 300 + 31) % 62 - 31, .55), line((Y + 314 + 31) % 62 - 31, .55)); c = c * (1 - .20 * j)[..., None]
ty = np.zeros((N, N), np.float32)
for y0, k, x0 in ((180, .00012, -60), (190, .00012, -60), (-108, 0, 0), (152, -.0002, 90)): ty += line(Y - y0 - k * (X - x0) ** 2, 4.4)
c = c * (1 - .05 * np.clip(ty, 0, 1) * st(.3, .7, f2))[..., None]; stain = st(.72, .9, f4); c = c * (1 - .05 * stain)[..., None]
w = np.maximum.reduce([line(Y - 165.5, 1.5), line(Y - 204.5, 1.5), line(Y - 185, 1.1) * ((X + 1000) % 26 < 13)]); w = np.maximum(w, line(Y + 111.5, 1.6)); wear = st(.25, .45, f2 * .6 + f3 * .4); c = mix(c, hexa(PAINT), (w * (.55 + .45 * wear))[..., None]); save(c, 'yard.png', out); save(np.repeat((.5 + .3 * (f3 - .5) + .3 * (f2 - .5) - .4 * j)[..., None], 3, 2), 'yard_h.png', out)
def sea(seed, k0, k1, th, sp, n=1200):
    g = np.random.default_rng(seed); f = np.fft.fft2(g.standard_normal((n, n))); fy, fx = np.fft.fftfreq(n)[:, None] * n, np.fft.fftfreq(n)[None] * n; q = np.hypot(fx, fy) + 1e-6; a = np.arctan2(fy, fx) - th; amp = np.exp(-(k0 / q) ** 2) * np.exp(-(q / k1) ** 2) * q ** -2. * (np.abs(np.cos(a)) ** sp + .06); z = np.fft.ifft2(f * amp).real; return np.clip(.5 + z / z.std() * .17, 0, 1)
z = .65 * sea(1, 9, 90, 1.1, 3) + .35 * sea(2, 34, 260, .5, 1.5); save(np.repeat((z ** 1.25)[..., None], 3, 2), 'sea_h.png', out)
