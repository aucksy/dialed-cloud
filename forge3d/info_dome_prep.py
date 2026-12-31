"""prints for DOME: the morning sky with clouds of true volume, the light of the sun, pale stone.   python info_dome_prep.py <look> <folder>"""
from info_r3prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); n = int(os.environ.get('SKY', 640)); H = 330.
DEEP, PALE, WARM, SHADE = [('#2f79cc', '#8fc0ee', '#fff1da', '#7fa3d4'), ('#c9607a', '#ffd9b0', '#fff0d0', '#c98aa8'), ('#1d3f7c', '#7fa4d8', '#e9f0ff', '#5f7fb8'), ('#3f8f9a', '#c4e6de', '#fff6e4', '#86b4b8')][look]
c, a = clouds(n, [(.36, -.20, .40, .24, 1.), (.10, -.34, .30, .17, .8), (.62, -.02, .22, .16, .7), (-.52, .12, .17, .09, .55), (-.36, .05, .12, .07, .45), (.40, .50, .20, .11, .6), (.55, .60, .20, .10, .5), (-.40, -.62, .28, .13, .6), (-.62, .62, .2, .12, .5)], seed=11, deep=int(n * .175), sun_z=-.42, sigma=.20, rough=.95, warm=WARM, blue=SHADE, detail=1.5)
N = 1320; x, y = grid(N, H); up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((N, N), Image.BICUBIC)); c = np.dstack([up(c[..., i]) for i in range(3)]).clip(0); a = up(a).clip(0, 1)[..., None]
s = np.hypot(x + 46, y - 128); g = np.clip(.42 + (y - x) * .0011 + .55 * np.exp(-s / 120), 0, 1)[..., None]; sky = mix(lin(hexa(DEEP)), lin(hexa(PALE)), g)
sky = sky + lin(hexa(WARM)) * (.42 * np.exp(-s / 42))[..., None]; save(srgb(sky * (1 - a) + c * 1.04), 'sky.png', out)
q = st(1, 0, np.hypot(*grid(400, 1.))); save(np.dstack([np.ones((400, 400, 3)) * hexa(WARM), q ** 2.6]), 'sun.png', out)
b = mix(hexa(['#e9e0cf', '#f0dcd0', '#d9dde4', '#ece6d6'][look]), hexa(['#d8cab2', '#dcbcae', '#bcc4d0', '#d6cdb6'][look]), .7 * st(.2, .85, fbm(1600, 3.2, 8))[..., None]); vein = np.exp(-(np.abs(fbm(1600, 2.9, 9) - .5) / .010) ** 1.2) * st(.4, .7, fbm(1600, 3., 10)); b = b * (1 - .14 * vein[..., None]) * (.965 + .07 * fbm(1600, .6, 12))[..., None]; save(b, 'stone.png', out)
