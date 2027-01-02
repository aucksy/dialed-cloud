"""stone and water for OBSERVATORY: white marble with inlaid lines, large slabs and small cobbles of pale pink stone, the sky in the water.   python info_observatory2_prep.py <look> <folder>"""
from info_r3prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = int(os.environ.get('BIG', 2200)); HALF = 250.; S = N / (2 * HALF); X, Y = grid(N, HALF); r = np.hypot(X, Y); a = np.degrees(np.arctan2(X, Y)) % 360
WHITE, VEIN, PINK, LINE = [('#f4efe6', '#b9aea4', ('#e6b7a2', '#ebc2ae', '#e0ad97', '#f0cdbb'), '#b98a3e'), ('#eef1f4', '#a4afbd', ('#a9b6c6', '#b6c2d0', '#9cabbd', '#c4ced9'), '#5f7590'), ('#f6eedd', '#bfa98a', ('#d9bd8c', '#e2ca9e', '#cfb07c', '#e9d6b2'), '#9a6f2a'), ('#efeaf0', '#aba2b4', ('#b7a3bd', '#c4b2c9', '#a994b0', '#d0c1d4'), '#7a5f8c')][look]
f1, f2, f3, f4 = fbm(N, 3.1, 1), fbm(N, 1.9, 2), fbm(N, 2.7, 3), fbm(N, .8, 4)
v = np.exp(-(np.abs(f1 - .5 + .10 * (f2 - .5)) / .008) ** .9) * st(.35, .7, f3) + .5 * np.exp(-(np.abs(fbm(N, 2.8, 6) - .47) / .006) ** .9) * st(.45, .75, fbm(N, 3., 7)); cloud = st(.35, .8, f3)
m = hexa(WHITE) * (1.01 - .045 * cloud[..., None]); m = mix(m, hexa(VEIN), np.clip(.55 * v, 0, .6)[..., None]) * (.98 + .04 * f4)[..., None]; save(m, 'marble.png', out)
# the floor of the court: eight-point petals of two marbles, thin brass lines, the figure of the sun's year
q = 2; im = Image.new('L', (N * q, N * q), 0); d = ImageDraw.Draw(im); T = lambda A, R: ((R * np.sin(np.radians(A)) + HALF) * S * q, (HALF - R * np.cos(np.radians(A))) * S * q); P = lambda x, y: ((x + HALF) * S * q, (HALF - y) * S * q)
for R, w in ((36, .5), (86, .5), (111.6, .8)): d.line([T(k, R) for k in np.linspace(0, 360, 720)], fill=255, width=int(w * S * q), joint='curve')
for k in range(12): d.line([T(k * 30, 36), T(k * 30, 86)], fill=170, width=max(1, int(.4 * S * q)))
L = np.asarray(im.resize((N, N), Image.LANCZOS), np.float32) / 255
w = 24.; k = np.round(a / 30) * 30; da = np.abs(a - k) * np.pi / 180 * r; e = np.clip((r - 36) / 50, 0, 1); petal = st(.5, -.5, da - 8.6 * np.clip(np.sin(np.pi * e), 0, 1) ** .8 * (e > 0) * (e < 1)) * ((r > 36) & (r < 86))
fl = mix(m, m * hexa(PINK[3]) * 1.02, (.24 * petal)[..., None]); fl = mix(fl, hexa(LINE), ((.8 - .45 * (r < 90)) * L)[..., None]); save(fl, 'floor.png', out)
# pink: twelve large slabs, then cobbles in three rows; joints are deep and dark
c1 = np.stack([hexa(p) for p in PINK]); i = (np.floor((a + 15) / 30).astype(int)) % 12; big = c1[np.array([1, 3, 0, 3, 1, 3, 1, 3, 0, 3, 1, 3])[i]]; joint = st(1.0, .35, np.abs(((a + 15) % 30) - 15 - 15 * np.sign(((a + 15) % 30) - 15)) * np.pi / 180 * r)
R = np.array([194., 200.4, 206.8, 213.2, 219.6, 226, 232.4, 260.]); j = np.clip(np.searchsorted(R, r) - 1, 0, 6); cnt = np.array([132, 137, 141, 146, 150, 155, 160])[j]; t = a / 360 * cnt + .5 * (j % 2); u = np.floor(t).astype(int) % cnt; h = ((j * 7919 + u * 104729) % 9973) / 9973.; ed = np.minimum(np.minimum(r - R[j], R[j + 1] - r), np.minimum(t % 1, 1 - t % 1) / cnt * 2 * np.pi * r); gap = st(.95, .3, ed); cob = c1[(h * 3.999).astype(int)] * (.90 + .14 * ((h * 37) % 1))[..., None]
small = r > 196.; c = np.where(small[..., None], cob, big); jn = np.where(small, gap, joint); tex = .5 * f2 + .3 * f3 + .2 * f4; c = c * (.90 + .20 * tex)[..., None]; c = c * (1 - .38 * jn[..., None]); save(c, 'pink.png', out); save((1 - jn) * .75 + .25 * tex, 'pink_h.png', out)
g = 560; cl, al = clouds(g, [(.30, .78, .34, .15, .9), (.62, .60, .22, .12, .7), (-.80, .34, .15, .26, .9), (-.62, -.62, .30, .17, 1.), (-.30, -.82, .24, .11, .7), (.84, -.12, .13, .24, .8), (.50, -.74, .26, .10, .6), (-.1, .1, .3, .2, .7)], seed=5, deep=80, sun_z=-.45, sigma=.2, rough=.9, detail=1.7)
N2 = 1120; up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((N2, N2), Image.BICUBIC)); cl, al = np.dstack([up(cl[..., i]) for i in range(3)]).clip(0), up(al).clip(0, 1)[..., None]; x, y = grid(N2, 1.); k = np.clip(.5 + .38 * (y - x * .7), 0, 1)[..., None]
sk = mix(lin(hexa(['#1f6fae', '#24589c', '#2a8a96', '#3a66ac'][look])), lin(hexa(['#7cc0e4', '#86b4e0', '#9adad0', '#a4bce8'][look])), k ** 1.4); save(srgb(sk * (1 - al) + cl * .98), 'water.png', out)
