"""hero_make.py <name[.look]> <out.npz>: one hero watch for each theme, each from a real material: marble, pleats, an old car instrument, a snowflake of cut stones.
Uses the tools of chrono_make.py and suit_make.py. Units: 480 wide, the middle is 0,0, y goes UP."""
import sys
from chrono_make import *

rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
ROUGH = os.environ.get('PRINT') == '4'
J3, J6, O3, O6, B4 = 'jost_400', 'jost_600', 'outfit_300', 'outfit_600', 'bodonimoda_400'


def fbm(n, cells, seed, octave=6, fall=.5):
    """a soft cloud picture, about -1..1"""
    g = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); a = 1.
    for o in range(octave): c = int(cells * 2 ** o) + 3; k = g.standard_normal((c + 1, c + 1)); q = np.linspace(.5, c - .5, n); u, v = np.meshgrid(q, q); out += a * nd.map_coordinates(k, [v, u], order=3, mode='nearest', prefilter=True).astype(np.float32); a *= fall
    return out / out.std() / 2.


def look_up(f, x, y): return nd.map_coordinates(f, [y, x], order=1, mode='reflect')


def marble(sc, name, dark, mid, vein, gold=None, seed=3, n=None, **kw):
    """a polished stone: clouds of colour, wide soft veins and fine white cracks"""
    n = n or (960 if ROUGH else 2400); s = n / 480; v, u = np.mgrid[0:n, 0:n].astype(np.float32); w1, w2 = fbm(n, 2.2, seed), fbm(n, 2.2, seed + 1); a, b = u + 62 * s * w1, v + 62 * s * w2
    c = look_up(fbm(n, 3., seed + 2, 7, .6), a, b); t = np.clip(.5 + .55 * c, 0, 1)[..., None]; col = rgb(dark) * (1 - t) + rgb(mid) * t
    c2 = look_up(fbm(n, 9., seed + 5, 5, .6), a, b); col *= (1 + .16 * c2[..., None]); rag = fbm(n, 26., seed + 6, 4, .7)
    for cells, width, much, sd, vein in ((4.4, .050, .20, 12, vein), (8., .030, .26, 13, vein), (17., .022, .20, 15, vein), (2.3, .0135, .95, 11, gold or vein), (3.6, .008, .70, 14, gold or vein)):
        f = look_up(fbm(n, cells, seed + sd, 5, .52), u + 40 * s * w2 + 14 * s * w1, v + 40 * s * w1); keep = np.clip(fbm(n, 2., seed + sd + 20, 3) * 1.5 + .30, 0, 1) * np.clip(.75 + .6 * rag, .15, 1); q = (np.exp(-(np.abs(f) / width) ** 1.4) * keep * much)[..., None]; col = col * (1 - q) + rgb(vein) * q
    col += 5 * fbm(n, 60, seed + 9, 3, .8)[..., None] * (col / 90 + .2); im = np.empty((n, n, 4), np.uint8); im[..., :3] = np.clip(col, 0, 255); im[..., 3] = 0; sc.a['P' + name] = im; sc.mats.setdefault('stuff', {})[name] = dict(base=mid, print='P' + name, r=240, **{**dict(metal=0., rough=.28, coat=.9), **kw})


def ball2(sc, mat, r, x, y, z): i = len(sc.items); ball(sc, mat, r, 0, 0, z, 40 if ROUGH else 96); put(sc, i, x, y); sc.items[-1]['quiet'] = 1


def inlay(sc, s, font, size, x, y, mat='gold', z=.0, track=0., fat=0., h=1.1, slope=.9, step=.22):
    """metal letters let into the stone"""
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), 200); w = sum(f.getlength(q) * size / 200 + track for q in s) - track; step = .4 if ROUGH else step; X, Y = grid((x - w / 2 - 4, y - size * .62, x + w / 2 + 4, y + size * .62), step); relief(sc, mat, text(X, Y, s, font, size, x, y, track, fat), X, Y, roof(slope, h, .35), z, deep=2.5, top=mat + '_satin' if h < 50 and mat in ('gold', 'steel', 'rose', 'pale', 'blue', 'bronze') else None); return w


def rim(sc, c, edge='steel', r0=229., z=1., h=8., m=.8): stuff(sc, 'rehaut', c, metal=m, rough=.3); flange(sc, 'rehaut', z, r0, 239.8, h, edge)


# ================================================================ 1: the whole day in one look
def marbles(sc, k=0):
    """Marbles: a block of green marble with three grooves. A gold ball, a pearl and a red stone lie in them: steps, battery, heart. The time is brass in the stone."""
    L = [dict(d='#08241a', m='#2a6a4f', v='#a9c9b2', g='#d9b35c', metal='gold', reh='#0d2219', a='gold', b='pearl2', c='#c01a12', num='gold'), dict(d='#cfc9c0', m='#f1eee8', v='#8d8a8a', g='#b98f45', metal='gold', reh='#d8d2c8', a='gold', b='#0c2a4a', c='#b3150f', num='#14213a')][k]; M = L['metal']
    marble(sc, 'stone', L['d'], L['m'], L['v'], L['g'], seed=5, rough=.34, coat=.35); G = (206., 174., 142.); rg = 12.4; prof = [(.01, 0.)]
    for g in G[::-1]:
        q = np.linspace(-90, 90, 41); prof += [(g - rg - 1.6, 0.)] + [(g + (rg + .0) * math.sin(math.radians(a)), -1.0 - (rg * .62) * math.cos(math.radians(a))) for a in q] + [(g + rg + 1.6, 0.)]
    turned(sc, 'stone', prof + [(228.5, 0.), (229.6, -1.2), (229.7, -6)], 720 if ROUGH else 2880)
    for g in G: turned(sc, M, [(g + rg + 1.5, -.6), (g + rg + 1.6, .30), (g + rg + 2.6, .30), (g + rg + 2.7, -.6)], 1440); turned(sc, M, [(g - rg - 2.7, -.6), (g - rg - 2.6, .30), (g - rg - 1.6, .30), (g - rg - 1.5, -.6)], 1440)
    for g, f, m in zip(G, (.64, .84, .30), (L['a'], L['b'], L['c'])): ball2(sc, m, rg - .9, *at(360 * f, g), -1.0 - rg * .62 + rg - .9)
    for g in G[:2]:                                                                # small brass pins between the grooves: each tenth
        for q in range(10): i = len(sc.items); turned(sc, M, [(.01, .9), (.9 if q else 1.6, .7), (1.35 if q else 2.3, .0), (1.4 if q else 2.4, -1)], 40); put(sc, i, *at(q * 36, g - 16.))
    inlay(sc, '10:08', O3, 91, 0, 6, L['num'], track=.4, fat=1.5, h=99, slope=.62); inlay(sc, 'SAT 27', O6, 17, 0, 61, L['num'], track=2.6, h=99, slope=.7)
    for x, t, m in ((-62, '6.4K', L['a']), (6, '84', L['b']), (56, '72', L['c'])):
        w = Print(8).d and ImageFont.truetype(os.path.join(HERE, 'fonts', O6 + '.ttf'), 200).getlength(t) * 19 / 200; ball2(sc, m, 5.2, x - 9, -52, 1.0); inlay(sc, t, O6, 18.5, x + w / 2, -52, L['num'], track=.4, h=99, slope=.7)
    rim(sc, L['reh'], M, 229.8, .6)


# ================================================================ 2: hands and a window
def pleat(sc, k=0):
    """Pleat: the dial is a skirt of silk in fine pleats, and all pleats run to one brooch. In the brooch: the date, the steps, the battery."""
    L = [dict(c='#8a1535', lo=.30, metal='gold', glass='#22040d', ink='#f6dcae', soft='#c79a72', reh='#2c0610', hands='gold'), dict(c='#e3b7a2', lo=.62, metal='rose', glass='#3a1a20', ink='#fbe6dc', soft='#d8a796', reh='#c48f7c', hands='#2a0d18'),
         dict(c='#0f5a63', lo=.30, metal='gold', glass='#04181c', ink='#f3e2bd', soft='#8fb0a8', reh='#062a30', hands='gold')][k]; M = L['metal']; ox, oy = 0., -96.; R = 229.5; N = 84; r0 = 47.
    na, nr = N * (12 if ROUGH else 36), 90 if ROUGH else 300; a = np.arange(na) * 2 * np.pi / na; s = np.linspace(0, 1, nr)
    P = np.repeat((r0 + (332. - r0) * s ** .95)[None], na, 0); TH = np.repeat(a[:, None], nr, 1); g = np.random.default_rng(4); jit = g.uniform(-.10, .10, N + 1); jit[-1] = jit[0]; ph = TH / (2 * np.pi) * N; i0 = np.floor(ph).astype(int) % N; fr = ph - np.floor(ph); cut = .74 + jit[i0]; hi = np.where(fr < cut, fr / cut, (1 - fr) / (1 - cut)); hi = np.sin(np.clip(hi, 0, 1) * math.pi / 2) ** 1.25   # one long side, one short side: a fold of cloth
    wide = P * 2 * np.pi / N; amp = np.minimum(.62 * wide, 8.2) * (1 + .18 * g.standard_normal(N)[i0]); swirl = .62 * (1 - np.exp(-(P - r0) / 150.)) + .05 * np.sin(P / 46.); T2 = TH + swirl; X, Y = ox + P * np.sin(T2), oy + P * np.cos(T2); amp = amp * (.30 + .70 * np.clip((R - 3 - np.hypot(X, Y)) / 14, 0, 1)); z = -7 + amp * hi
    q = np.hypot(X, Y); far2 = q > R; X, Y = np.where(far2, X * R / q, X), np.where(far2, Y * R / q, Y); V = np.stack([X, Y, z], -1).reshape(-1, 3).astype(np.float32); i, j = np.meshgrid(np.arange(na), np.arange(nr - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); e = (i + 1) % na; o = far2.ravel(); w = ~(o[i * nr + j] & o[e * nr + j] & o[e * nr + j + 1] & o[i * nr + j + 1]); i, j, e = i[w], j[w], e[w]
    stuff(sc, 'silk2', L['c'], metal=.68, rough=.33, grain=(420, .05), sheen=.3); sc.add('mesh', ['silk2'], V=V, F=np.stack([i * nr + j, e * nr + j, e * nr + j + 1, i * nr + j + 1], 1).astype(np.int32))
    p = Print(46); p.text('SAT 27', 0, 20, 12.2, L['ink'], O6, track=1.0); p.text('6.4K', 0, -1, 25, L['ink'], O6); p.icon('power', -11, -22, 11, L['ink']); p.text('84', 4, -22, 14, L['ink'], O6); n0 = 48
    p.arc(40.5, 1.6, 0, 360, '#ffffff'.replace('ffffff', L['glass'][1:])); [p.dot(*at(q * 7.5, 40.5), .8 if q > .64 * n0 else 1.35, L['ink'] if q <= .64 * n0 else L['soft']) for q in range(n0)]
    stuff(sc, 'glass', L['glass'], p, rough=.3, coat=1.); i = len(sc.items); turned(sc, 'glass', [(.01, -1.), (45.5, -1.)], 360); turned(sc, M, [(43.6, -1.4), (43.9, .4), (45.2, 2.6), (47.6, 4.0), (50., 3.4), (51.6, 1.2), (52., -3), (52., -9)], 1440)
    for q in range(48): pass
    put(sc, i, ox, oy)
    turned(sc, M, [(224.2, -8), (224.5, 1.2), (225.6, 2.4), (227.6, 2.6), (229.2, 1.6), (229.6, -6)], 1440)
    for h in range(12):
        if h != 6: baton(sc, h * 30, 196 if h % 3 == 0 else 204, 220, 5.2 if h % 3 == 0 else 3.8, M, 4.4, .7)
    H_ = L['hands']; hand(sc, HD, dauphine(114, 20, 21), H_, 9, step=.4 if ROUGH else .11); hand(sc, MD, dauphine(187, 16.5, 27), H_, 14, step=.4 if ROUGH else .11); seconds(sc, SD, 202, 44, M, 19, 1.1, 6); cap(sc, 6.4, H_ if H_ in ('gold', 'rose', 'steel') else M, 20); rim(sc, L['reh'], M, 229.8, .4, 8., .85)


# ================================================================ 3: the car
def drum(sc, d, x, y, w, h, R, size, shift, z, name, ink, base):
    """one number drum of an old kilometre counter: it is round, the next figures come over the edge"""
    px = 6 if ROUGH else 14; r = max(w, h) / 2 + 1; W, step = int(2 * r * px), 2 * math.pi * R / 10; f = ImageFont.truetype(os.path.join(HERE, 'fonts', J6 + '.ttf'), int(size * px)); T = int(step * 3 * px); strip = Image.new('L', (W, T), 0); g = ImageDraw.Draw(strip); b = f.getbbox('0')
    for j, v in enumerate((d - 1, d, d + 1)): t = str(v % 10); g.text((W / 2 - f.getlength(t) / 2, (j + .5) * step * px - (b[1] + b[3]) / 2), t, font=f, fill=255)
    s = np.asarray(strip).astype(np.float32) / 255; yy = r - (np.arange(W) + .5) / px; ph = np.arcsin(np.clip(yy / R, -1, 1)); row = np.clip((step * 1.5 - (R * ph - shift)) * px, 0, T - 1); m = nd.map_coordinates(s, [np.repeat(row[:, None], W, 1), np.repeat(np.arange(W)[None], W, 0)], order=1)[..., None]; im = np.empty((W, W, 4), np.uint8); im[..., :3] = rgb(base) * (1 - m) + rgb(ink) * m; im[..., 3] = (m[..., 0] * 255)
    sc.a['P' + name] = im; sc.mats.setdefault('stuff', {})[name] = dict(base=base, print='P' + name, r=r, rough=.42, metal=.2, coat=.15); E = im.copy(); E[..., :3] = np.clip(im[..., :3] * m * .55, 0, 255); sc.a['E' + name] = E; sc.mats['stuff'][name].update(lit='E' + name, power=.55)
    a = np.linspace(-math.asin(min(.98, (h / 2 + 3) / R)), math.asin(min(.98, (h / 2 + 3) / R)), 60); xx = np.array([-w / 2, -w / 2 + .8, w / 2 - .8, w / 2]); zz = np.array([-1.2, 0, 0, -1.2]); A, U = np.meshgrid(a, np.arange(4), indexing='ij'); V = np.stack([xx[U], (R + zz[U]) * np.sin(A), (R + zz[U]) * np.cos(A) - R + z], -1).reshape(-1, 3).astype(np.float32); i, j = np.meshgrid(np.arange(59), np.arange(3), indexing='ij'); i, j = i.ravel(), j.ravel(); n = len(sc.items); sc.add('mesh', [name], V=V, F=np.stack([i * 4 + j, i * 4 + j + 1, (i + 1) * 4 + j + 1, (i + 1) * 4 + j], 1).astype(np.int32)); put(sc, n, x, y)


def jewel(sc, x, y, r, c, power, z=0.):
    """a signal lamp: a cut dome of coloured glass in a chrome ring"""
    nm = f'jewel{len(sc.items)}'; stuff(sc, nm, c, rough=.06, coat=1., emit=[c, power]); n, m = 12, 7; a = (np.arange(n) + .5) * 2 * np.pi / n; V, F = [[0, 0, r * .62]], []
    for j in range(1, m): q = j / (m - 1) * math.pi / 2; V += [[r * math.sin(q) * math.cos(b + (j % 2) * math.pi / n), r * math.sin(q) * math.sin(b + (j % 2) * math.pi / n), r * .62 * math.cos(q)] for b in a]
    F = [[0, 1 + t, 1 + (t + 1) % n] for t in range(n)] + [f for j in range(m - 2) for t in range(n) for f in ([1 + j * n + t, 1 + (j + 1) * n + t, 1 + j * n + (t + 1) % n], [1 + j * n + (t + 1) % n, 1 + (j + 1) * n + t, 1 + (j + 1) * n + (t + 1) % n])]
    i = len(sc.items); V = np.array(V, np.float32); V[:, 2] += z; F = np.array(F, np.int32); sc.add('mesh', [nm], V=V, F=np.c_[F, F[:, 2]]) if False else sc.add('mesh', [nm], V=V, F=F); turned(sc, 'steel', [(r - .5, -1), (r - .3, 1.0), (r + 1., 2.2), (r + 2.8, 2.0), (r + 3.8, .4), (r + 3.9, -2)], 360, z); put(sc, i, x, y)


def drive(sc, k=0):
    """Night Drive: the big instrument of an old car at night. The time stands on number drums. The needle climbs to 60 and falls back."""
    L = [dict(b='#0e0e10', ink='#f3e7c4', glow='#f6d79a', acc='#ff5a1f', soft='#b9a878'), dict(b='#efe4c8', ink='#1d3a2c', glow='#ffe2a0', acc='#d2301a', soft='#5a6a58')][k]; I = L['ink']; p = Print(240)
    for q in range(61): a = 225 + 270 * q / 60; big, mid = q % 10 == 0, q % 5 == 0; p.tick(a, 181 if big else 190 if mid else 196, 208, 4.2 if big else 2.4 if mid else 1.2, I, 5.6 if big else None)
    for q in range(0, 61, 10): p.text(str(q), *at(225 + 270 * q / 60, 154), 38, I, J6)
    for m0, s0, w0, w1 in ((286, 1, 'E', 'F'), (74, -1, 'C', 'H')):                  # left the fuel (battery), right the heat (heart)
        a0 = m0 - 30; p.arc(62, 1.3, a0, a0 + 60, I); [p.tick(m0 + v, 62, 70 if abs(v) == 30 else 67, 2.2 if abs(v) == 30 else 1.3, I) for v in (-30, -15, 0, 15, 30)]; p.arc(66.2, 5.2, a0, a0 + 9, L['acc']); [p.text(ch, *at(m0 + s0 * v, 81), 14, I, J6) for ch, v in ((w0, -30), (w1, 30))]
    d = Print(240); d.im = p.im; d.d = ImageDraw.Draw(d.im); d.text('SAT 27', 0, -112, 18, L['soft'], J6, track=2.2)
    X, Y = grid((-214, -214, 214, 214), .8 if ROUGH else .4); hole = rbox(X, Y, 152, 56, 0, -61, 5); stuff(sc, 'dial', L['b'], d, rough=.5, grain=(420, .09), coat=.12); a = np.asarray(d.im); n = a.shape[0]; f = 4; s = a[::f, ::f, :3].astype(np.float32) * (a[::f, ::f, 3:] > 90); u = d.px / f; h = .50 * nd.gaussian_filter(s, (3 * u, 3 * u, 0)) + .55 * nd.gaussian_filter(s, (11 * u, 11 * u, 0)); v, w = np.mgrid[0:h.shape[0], 0:h.shape[1]]; r = np.hypot((w + .5) / u - 240, (v + .5) / u - 240)
    E = np.empty(h.shape[:2] + (4,), np.uint8); E[..., 3] = 255; E[..., :3] = np.clip(s * .55 + h * .8 * (rgb(L['glow']) / 255) + rgb('#ffb45a') * (.16 * np.exp(-(213 - r) / 20.) * (r < 214))[..., None], 0, 255); sc.a['Edial'] = E; sc.mats['stuff']['dial'].update(lit='Edial', power=.95 if k == 0 else .25)
    relief(sc, 'dial', np.maximum(np.hypot(X, Y) - 213, -hole), X, Y, lambda q: 0 * q, 0, deep=9)
    stuff(sc, 'under', '#050505', rough=.6); i = len(sc.items); turned(sc, 'under', [(.01, -9), (100, -9)], 90); put(sc, i, 0, -61)
    for x, v, sh, nm in ((-56, 1, 0, 'dr0'), (-22, 0, 0, 'dr1'), (22, 0, 0, 'dr2'), (56, 8, 2.6, 'dr3')): drum(sc, v, x, -61, 32.6, 56, 68, 52, sh, -2.2, nm, '#f6ecd2', '#131315')
    for y in (-52, -70): i = len(sc.items); turned(sc, stuff(sc, 'colon', '#f6ecd2', rough=.4, emit=['#f6e2b4', .5]), [(.01, .8), (2.2, .6), (3., -.4), (3, -2)], 60, -3); put(sc, i, 0, y)
    X2, Y2 = grid((-88, -100, 88, -22), .4 if ROUGH else .22); sd = rbox(X2, Y2, 152, 56, 0, -61, 5); relief(sc, 'steel', np.maximum(sd - 6.4, -sd), X2, Y2, soft(3.2, 3.2), .2, deep=8)
    jewel(sc, -19, -147, 7.6, '#17c26a', .55, .2); jewel(sc, 19, -147, 7.6, '#1b6dff', .75, .2)
    stuff(sc, 'mini', '#f3e7c4' if k == 0 else '#1d3a2c', rough=.35, coat=.5, emit=['#f6e2b4', .4 if k == 0 else 0.]); [hand(sc, q, [(-.7, 60), (.7, 60), (2.2, 0), (-2.2, 0)], 'mini', 4, .4) for q in (286 - 30 + 60 * .84, 74 + 30 - 60 * .42)]
    A = 225 + 270 * .6; stuff(sc, 'needle', L['acc'], rough=.3, coat=.8, emit=[L['acc'], .55 if k == 0 else .2]); hand(sc, A, [(-.9, 184), (.9, 184), (4.2, 0), (5.0, -25), (-5.0, -25), (-4.2, 0)], 'needle', 13, .5, step=.4 if ROUGH else .12); sc.items[-1]['quiet'] = 1; turned(sc, '#0a0a0b', [(.01, 10.), (12, 9.6), (17, 8.), (19.4, 5.), (20, 0), (20, -4)], 720, 12); turned(sc, 'steel', [(.01, 11.6), (4.6, 11.4), (6.6, 10.4), (7, 8)], 360, 12)
    turned(sc, 'steel', [(211.6, -2), (212., 3.), (213.5, 7.), (217., 10.2), (222., 11.6), (228., 10.6), (233.6, 7.), (237.4, 2.), (239.7, -4)], 2880)


# ================================================================ 4: winter
def stones(sc, pts, tint=('diamond', 'diamond_ice', 'diamond_fire')):
    """cut stones as one mesh; pts = (x, y, z, r)"""
    g = np.random.default_rng(8); VV, FF, KK = [], [], []; c = 0
    for x, y, z, r in pts:
        t = g.uniform(0, math.pi / 4); a8, b8 = np.arange(8) * np.pi / 4 + t, (np.arange(8) + .5) * np.pi / 4 + t; V = [(x, y, z + r * .60)] + [(x + .56 * r * math.cos(a), y + .56 * r * math.sin(a), z + r * .58) for a in a8] + [(x + .82 * r * math.cos(b), y + .82 * r * math.sin(b), z + r * .32) for b in b8] + [(x + r * math.cos(a), y + r * math.sin(a), z - r * .05) for a in a8]; F = []
        for q in range(8): n = (q + 1) % 8; F += [(0, 1 + q, 1 + n), (1 + q, 9 + q, 1 + n), (1 + n, 9 + q, 9 + n), (9 + q, 17 + q, 17 + n), (1 + n, 9 + q, 17 + n), (1 + n, 17 + n, 9 + n)]
        V = np.array(V); tilt = g.normal(0, .10, 2); V[:, 2] += (V[:, 0] - x) * tilt[0] + (V[:, 1] - y) * tilt[1]; VV.append(V); FF.append(np.array(F) + c); KK.append(g.choice(3, len(F), p=(.66, .24, .10))); c += len(V)
    sc.add('mesh', list(tint), V=np.concatenate(VV).astype(np.float32), F=np.concatenate(FF).astype(np.int32), K=np.concatenate(KK).astype(np.int32))


def snowflake(sc, k=0):
    """Snowflake: a star of cut ice on deep blue. Each point has a sharp back that catches the light. The time stands in its open heart."""
    L = [dict(b='#123a9a', reh='#081440', m='cutice'), dict(b='#123a9a', reh='#081440', m='steel'), dict(b='#8c1226', reh='#2b0409', m='pale')][k]; step = .8 if ROUGH else .28; X, Y = grid((-231, -231, 231, 231), step); sd = np.full(X.shape, 99., np.float32)
    spear = lambda L_, w: [(-w * .28, 0), (-w * .5, L_ * .42), (-w * .30, L_ * .74), (0, L_), (w * .30, L_ * .74), (w * .5, L_ * .42), (w * .28, 0)]
    def lay(x, y, a, L_, w):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = [(x + u * c + v * s, y - u * s + v * c) for u, v in spear(L_, w)]; xs, ys = zip(*q); i0, i1 = (np.clip([int((231 - max(ys) - 9) / step), int((231 - min(ys) + 9) / step)], 0, X.shape[0])); j0, j1 = np.clip([int((min(xs) - 9 + 231) / step), int((max(xs) + 9 + 231) / step)], 0, X.shape[1]); W = np.s_[i0:i1, j0:j1]; sd[W] = np.minimum(sd[W], poly(X[W], Y[W], q))
    gems = []
    for q in range(6):
        a = q * 60; lay(*at(a, 112), a, 113, 15)
        for r0, l, w in ((136, 38, 11), (160, 47, 12.5), (186, 27, 9)): [lay(*at(a, r0), a + s * 60, l, w) for s in (-1, 1)]
        b = a + 30; lay(*at(b, 98), b, 84, 13); [lay(*at(b, 124), b + s * 60, 24, 9) for s in (-1, 1)]; gems += [(*at(b, 192), 0, 4.6), (*at(b, 204), 0, 2.6), (*at(b, 211.5), 0, 1.6), (*at(a, 118), 5.6, 5.2)]
    hx = np.maximum.reduce([np.abs(X * math.cos(math.radians(q)) + Y * math.sin(math.radians(q))) for q in (0, 60, 120)]); sd = np.minimum(sd, np.maximum(hx - 104, 93.5 - hx))
    top = L['m'] + '_satin' if L['m'] in ('steel', 'pale') else None; relief(sc, L['m'], sd, X, Y, roof(1.05, 99, .5), 1.6, deep=3.); stones(sc, [(x, y, z + .4, r) for x, y, z, r in gems])
    g = np.random.default_rng(21); free = []
    for _ in range(6000):
        a, r = g.uniform(0, 360), 226 * math.sqrt(g.uniform(.26, 1)); x, y = at(a, r)
        if r > 116 and sd[int((231 - y) / step), int((x + 231) / step)] > 6 and all((x - u) ** 2 + (y - v) ** 2 > 90 for u, v, *_ in free): free.append((x, y, .1, g.choice([.6, .9, 1.4], p=(.55, .33, .12))))
        if len(free) > 130: break
    stones(sc, free); stuff(sc, 'ice', '#cfe4ff', rough=.3, coat=.4, emit=['#a9d0ff', .30]); p = Print(240, 4); im = p.on(L['b'], fume(60, 238, .16)); im[..., 3] = 0; sc.a['Pblue2'] = im; stuff(sc, 'blue2', L['b'], metal=.95, rough=.34, aniso=.85, brush='sun', coat=.5); sc.mats['stuff']['blue2'].update(print='Pblue2', r=240); turned(sc, 'blue2', [(.01, 0), (229.6, 0)], 720)
    stuff(sc, 'white', '#f3f7ff', metal=.2, rough=.28, coat=.6, emit=['#dfeaff', .34]); inlay(sc, '10:08', O3, 71, 0, 2, 'white', 1.2, track=.4, fat=1.25, h=1.6); inlay(sc, 'SAT 27', O6, 14.5, 0, 45, 'ice', .8, track=2.6, h=.6); inlay(sc, '6.4K', O6, 16, -20, -43, 'ice', .8, h=.5); inlay(sc, '84', O6, 16, 25, -43, 'ice', .8, h=.5); rim(sc, L['reh'], 'steel', 229.8, .6)


def fox(sc, k=0):
    """First Snow: fresh snow in the evening. A small red fox walks round the dial, one paw print each minute. At the full hour new snow covers them."""
    n_, r0 = 42, 189.; step = .8 if ROUGH else .30; X, Y = grid((-231, -231, 231, 231), step); r = np.hypot(X, Y); g = np.random.default_rng(3); m = X.shape[0]
    d1 = nd.zoom(fbm(300, 1.6, 41, 2, .35), m / 300, order=1)[:m, :m]; d2 = nd.zoom(fbm(600, 7., 42, 3, .5), m / 600, order=1)[:m, :m]; H0 = 7.5 * d1 + .55 * d2 + 7 * np.clip((r - 205) / 26, 0, 1) ** 2; H_ = H0.copy()
    deep = np.zeros_like(X); press = lambda sd, d, w: d * (lambda q: q * q * (3 - 2 * q))(np.clip(.5 - sd / w, 0, 1))
    for q in range(n_):                                                             # the prints: the old ones are softer
        a, sg = q * 6., 1 if q % 2 else -1; x, y = at(a, r0 + 4.2 * sg); w = (np.abs(X - x) < 11) & (np.abs(Y - y) < 11); u0, v0 = X[w] - x, Y[w] - y; h = math.radians(a + 90 + 5 * sg); u, v = u0 * math.cos(h) - v0 * math.sin(h), u0 * math.sin(h) + v0 * math.cos(h); z = 1.32
        sd = np.minimum.reduce([(np.hypot(u / 3.0, (v + 1.7) / 2.5) - 1) * 2.6 * z / 1.0 if False else (np.hypot(u / (3.0 * z), (v + 1.9 * z) / (2.4 * z)) - 1) * 2.6 * z] + [np.hypot(u - tx * z, (v - ty * z) / 1.25) - 1.08 * z for tx, ty in ((-2.9, 1.3), (-1.05, 3.2), (1.05, 3.2), (2.9, 1.3))]); new = q / n_; deep[w] = np.maximum(deep[w], press(sd, 1.7 + 1.9 * new, 2.6 - 1.1 * new))
    big = text(X, Y, '10:42', O3, 108, 0, 4, .5, 1.7); s1 = text(X, Y, 'SAT 27', O6, 17.5, 0, 70, 2.6, .1); s2 = np.minimum(text(X, Y, '6.4K', O6, 20, -33, -62, .4, .1), text(X, Y, '84', O6, 20, 45, -62, .4, .1)); q = Print(240, 8); q.icon('power', 24, -62, 17, '#ffffff'); P2 = lambda x, y, z: [q.dot(x + a * z, y + b * z, c * z, '#ffffff') for a, b, c in ((0, -1.6, 2.5), (-1.3, -2.2, 1.5), (1.3, -2.2, 1.5), (-3., 1.2, 1.15), (-1.1, 3., 1.2), (1.1, 3., 1.2), (3., 1.2, 1.15))]; P2(-71, -62, 1.75)
    al = np.asarray(q.im)[..., 3]; nn = al.shape[0]; s3 = from_mask(al[np.clip(((240 - Y) / 480 * nn).astype(int), 0, nn - 1), np.clip(((X + 240) / 480 * nn).astype(int), 0, nn - 1)] / 255., step, .6); small = np.minimum(s1, np.minimum(s2, s3))
    flat = np.clip(np.exp(-np.maximum(big, 0) / 26.), 0, 1); H_ = H_ * (1 - .55 * flat); edge = 1.1 * np.exp(-((big - 2.2) / 2.) ** 2); H_ = H_ + edge - press(big, 6.2, 2.6) - deep - press(small, 1.1, 1.0)
    gy, gx = np.gradient(nd.gaussian_filter(H_, 1.2 / step), step); gy = -gy; lit = (-gx * -.62 + -gy * .62); lit = nd.gaussian_filter(lit, 1.); hollow = np.clip((nd.gaussian_filter(H_, 7 / step) - H_) / 4.5, 0, 1); shade = np.clip(.10 - lit * 1.7 + .75 * hollow, 0, 1)[..., None]
    col = rgb('#fbfbfd') * (1 - shade) + rgb('#86aee6') * shade; dusk = np.clip((-(X * .5 - Y * .6) + 120) / 520, 0, 1)[..., None]; col = col * (1 - .16 * dusk) + rgb('#9db9ea') * .16 * dusk
    ink = np.clip(.5 - big / 1.6, 0, 1)[..., None]; t_ = np.clip((Y + 40) / 90, 0, 1)[..., None]; col = col * (1 - ink) + (rgb('#1f4f9c') * t_ + rgb('#4a86cf') * (1 - t_)) * ink; ink = np.clip(.5 - small / .7, 0, 1)[..., None] * .92; col = col * (1 - ink) + rgb('#2c5ca6') * ink
    px = 4 if ROUGH else 8; N = int(462 * px); im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((N, N), Image.BICUBIC); A = np.empty((N, N, 4), np.uint8); A[..., :3] = np.asarray(im); A[..., 3] = 0; sc.a['Psnow'] = A; sc.mats.setdefault('stuff', {})['snow'] = dict(base='#f4f8ff', print='Psnow', r=231., rough=.62, grain=(520, .30), sheen=.15)
    relief(sc, 'snow', r - 229.6, X, Y, lambda d: 0 * d, 0, deep=12, H=H_)
    # the fox, seen from above
    a = n_ * 6. + 1.5; h = math.radians(a + 90); fr = (lambda u0, v0: (u0 * math.cos(h) - v0 * math.sin(h), u0 * math.sin(h) + v0 * math.cos(h))); S_ = 1.42
    tail = [(0, -12, 2.2), (.6, -16, 3.2), (2.2, -20.5, 4.3), (4.4, -25, 4.7), (6.6, -29, 3.9), (8.2, -32.4, 2.2), (8.9, -34.4, .8)]; spine = [(0, -11.5, 5.0), (.2, -7, 5.9), (.1, -1, 5.0), (-.2, 5, 5.5), (-.5, 9.5, 4.7), (-1.1, 13.4, 3.9)]
    def dome(u, v, pts, flat_=1.):
        out = np.zeros_like(u)
        for (x0, y0, a0), (x1, y1, a1) in zip(pts, pts[1:]): ex, ey = x1 - x0, y1 - y0; t = np.clip(((u - x0) * ex + (v - y0) * ey) / (ex * ex + ey * ey), 0, 1); R_ = a0 + (a1 - a0) * t; out = np.maximum(out, np.sqrt(np.maximum(R_ ** 2 - (u - x0 - ex * t) ** 2 - (v - y0 - ey * t) ** 2, 0)) * flat_)
        return out
    tri = lambda u, v, p_: poly(u, v, p_)
    def parts(u, v):
        hu, hv = u + 1.6, v - 17.2; c, s = math.cos(math.radians(-9)), math.sin(math.radians(-9)); hu, hv = hu * c - hv * s, hu * s + hv * c; body = dome(u, v, spine); tl = dome(u, v, tail, .85); head = np.maximum(dome(hu, hv, [(0, -1.2, 5.2), (0, 1.2, 4.9), (0, 5., 2.6), (0, 8.8, 1.25)]), dome(hu, hv, [(-3., -.4, 2.9), (3., -.4, 2.9)]) * .9); ears = np.minimum(tri(hu, hv, [(-6.6, -4.6), (-1.6, -3.4), (-5.2, 1.0)]), tri(hu, hv, [(6.6, -4.6), (1.6, -3.4), (5.2, 1.0)])) - .4
        legs = np.minimum.reduce([capsule2(u, v, *q) for q in ((-3.6, 7.5, -6.4, 12.5, 1.5), (3.6, 7, 6.0, 4.6, 1.5), (-4.2, -8, -6.8, -11.6, 1.6), (4.2, -8, 6.8, -4.6, 1.6))]); return hu, hv, body, tl, head, ears, legs
    capsule2 = lambda X_, Y_, x0, y0, x1, y1, r_: (lambda ex, ey: (lambda t: np.hypot(X_ - x0 - ex * t, Y_ - y0 - ey * t) - r_)(np.clip(((X_ - x0) * ex + (Y_ - y0) * ey) / (ex * ex + ey * ey), 0, 1)))(x1 - x0, y1 - y0)
    st = .4 if ROUGH else .12; Xf, Yf = grid((-56, -56, 56, 56), st); u, v = fr(Xf / S_, Yf / S_); hu, hv, body, tl, head, ears, legs = parts(u, v); hz = np.maximum.reduce([body, tl * .95, np.where(head > 0, head + 1.6, 0), np.where(ears < 0, 5.0 + np.minimum(-ears * 1.2, 1.6), 0), np.where(legs < 0, np.minimum(-legs * 1.6, 1.6) + .3, 0)]); sd = from_mask((hz > .02).astype(float), st, 1.2)
    fur = nd.gaussian_filter(np.random.default_rng(5).standard_normal(Xf.shape), (2.2, 1.0)) * 1.6; hz = nd.gaussian_filter(hz, .55 / st) * S_
    np_ = int(114 * (6 if ROUGH else 14)); w_, z_ = np.meshgrid((np.arange(np_) + .5) / np_ * 114 - 57, 57 - (np.arange(np_) + .5) / np_ * 114); u, v = fr(w_ / S_, z_ / S_); hu, hv, body, tl, head, ears, legs = parts(u, v); base = rgb('#d2571f'); c = np.repeat((base * np.ones(3))[None, None], np_, 0).repeat(np_, 1).astype(np.float32); mixc = lambda c, m, h_: c * (1 - np.clip(m, 0, 1)[..., None]) + rgb(h_) * np.clip(m, 0, 1)[..., None]
    c = mixc(c, np.exp(-(u / 1.9) ** 2) * (body > 0) * .55, '#8f3310'); c = mixc(c, (np.abs(u) - 3.6) / 2.2 * (body > 0) * .8, '#eb8a4c'); c = mixc(c, np.clip((-v - 29.2 + .5 * np.sin(u * 3)) / 1.6, 0, 1) * (tl > 0), '#fbf4ea'); c = mixc(c, np.clip((-v - 14) / 8, 0, 1) * np.clip((-v - 14) / 8, 0, 1) * (v > -29) * (tl > 0) * .35, '#a83f14'); c = mixc(c, (legs < .3) & (body <= .3) & (tl <= 0) & (head <= 0), '#2b1510')
    hm = head > 0; c = np.where(hm[..., None], base * 1.06, c); c = mixc(c, np.clip((np.abs(hu) - 2.3) / 1.2, 0, 1) * hm * (hv > -1.6) * (hv < 4.4), '#fdf3e6'); c = mixc(c, (np.hypot(hu, hv - 9.6) < 1.15) & hm, '#17100e'); c = mixc(c, (np.minimum(np.hypot(hu - 1.75, hv - 2.7), np.hypot(hu + 1.75, hv - 2.7)) < .72) & hm, '#17100e'); em = ears < .2; c = mixc(c, em, '#c34e1a'); c = mixc(c, (ears < -.9), '#2b1510')
    c = c * (1 + .10 * nd.gaussian_filter(np.random.default_rng(6).standard_normal(u.shape), (3.0, 1.2)) * 2.)[..., None]; A = np.empty((np_, np_, 4), np.uint8); A[..., :3] = np.clip(c, 0, 255); A[..., 3] = 0; sc.a['Pfox'] = A; sc.mats['stuff']['fox'] = dict(base='#d2571f', print='Pfox', r=57., rough=.62, sheen=.4)
    x, y = at(a, r0); zz = float(H0[int((231 - y) / step), int((x + 231) / step)]); i = len(sc.items); relief(sc, 'fox', sd, Xf, Yf, lambda d: 0 * d, zz + .1, deep=2.5, H=hz); put(sc, i, x, y)
    stuff(sc, 'rehaut', '#dfe9f7', metal=.2, rough=.25, coat=.6); flange(sc, 'rehaut', 6., 229.8, 239.8, 5., 'steel')


HERO = dict(marbles=marbles, pleat=pleat, drive=drive, snowflake=snowflake, fox=fox)
if __name__ == '__main__':
    name, out = sys.argv[1:3]; name, _, k = name.partition('.'); sc = Scene(); HERO[name](sc, int(k or 0)); st = sc.mats.get('stuff', {}); [s.pop('fume', None) for s in st.values()]
    sc.save(out, back='#050506', stuff=st, exposure=dict(marbles=.25, drive=.25, snowflake=.35, fox=-.10).get(name, .15)); print(name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
