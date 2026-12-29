"""hero_make.py <name[.look]> <out.npz>: one hero watch for each theme, each from a real material: marble, pleats, an old car instrument, a snowflake of cut stones.
Uses the tools of chrono_make.py and suit_make.py. Units: 480 wide, the middle is 0,0, y goes UP."""
import sys
from chrono_make import *

rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
ROUGH = os.environ.get('PRINT') == '4'
KIT = False                                                                        # hero_kit.py: words, hands, balls, the fox are parts of their own; sc.kit = what the watch must know
part = lambda sc, i, name: KIT and [it.update(part=name) for it in sc.items[i:]]
marks = lambda sc, i: [it.update(mark=1) for it in sc.items[i:]]                   # at rest these stand alone on black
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
        f = look_up(fbm(n, cells, seed + sd, 5, .52), u + 40 * s * w2 + 14 * s * w1, v + 40 * s * w1); keep = np.clip(fbm(n, 2., seed + sd + 20, 3) * 1.5 + .30, 0, 1) * np.clip(.75 + .6 * rag, .15, 1); q = (np.exp(-(np.abs(f) / width) ** 1.4) * keep * much * (1 - (.97 if gold and vein == gold else .35) * np.clip((132 * s - np.hypot(u - n / 2, v - n / 2)) / (26 * s), 0, 1)))[..., None]; col = col * (1 - q) + rgb(vein) * q
    col += 5 * fbm(n, 60, seed + 9, 3, .8)[..., None] * (col / 90 + .2); im = np.empty((n, n, 4), np.uint8); im[..., :3] = np.clip(col, 0, 255); im[..., 3] = 0; sc.a['P' + name] = im; sc.mats.setdefault('stuff', {})[name] = dict(base=mid, print='P' + name, r=240, **{**dict(metal=0., rough=.28, coat=.9), **kw})


def ball2(sc, mat, r, x, y, z): i = len(sc.items); ball(sc, mat, r, 0, 0, z, 40 if ROUGH else 96); put(sc, i, x, y); sc.items[-1]['quiet'] = 1


def inlay(sc, s, font, size, x, y, mat='gold', z=.0, track=0., fat=0., h=1.1, slope=.9, step=.22):
    """metal letters let into the stone"""
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', font + '.ttf'), 200); w = sum(f.getlength(q) * size / 200 + track for q in s) - track; step = .4 if ROUGH else step; X, Y = grid((x - w / 2 - 4, y - size * .62, x + w / 2 + 4, y + size * .62), step); relief(sc, mat, text(X, Y, s, font, size, x, y, track, fat), X, Y, roof(slope, h, .35), z, deep=2.5, top=mat + '_satin' if h < 50 and mat in ('gold', 'steel', 'rose', 'pale', 'blue', 'bronze') else None); return w


def rim(sc, c, edge='steel', r0=229., z=1., h=8., m=.8): stuff(sc, 'rehaut', c, metal=m, rough=.3); flange(sc, 'rehaut', z, r0, 239.8, h, edge)


# ================================================================ 1: the whole day in one look
SEED = 25


def marbles(sc, k=0):
    """Marbles: a block of green marble with three grooves. A gold ball, a pearl and a red stone lie in them: steps, battery, heart. The time is brass in the stone."""
    L = [dict(n='Black', d='#050506', m='#1b1c21', v='#d8d3c8', g='#e0b75c', metal='gold', reh='#0b0b0d', a='gold', b='pearl2', c='#c01a12', num='gold', seed=30), dict(n='Green', d='#08241a', m='#2a6a4f', v='#a9c9b2', g='#d9b35c', metal='gold', reh='#0d2219', a='gold', b='pearl2', c='#c01a12', num='gold', seed=25),
         dict(n='Lapis', d='#07133c', m='#1f43a4', v='#b4c2e6', g='#e6bd5e', metal='gold', reh='#070f2c', a='gold', b='pearl2', c='#d2261c', num='gold', seed=24), dict(n='Burgundy', d='#25050d', m='#7a182b', v='#e6bcb4', g='#e6bd5e', metal='gold', reh='#1c040a', a='gold', b='pearl2', c='#ff7a4e', num='gold', seed=26)][k]; M = L['metal']
    marble(sc, 'stone', L['d'], L['m'], L['v'], L['g'], seed=L.get('seed', SEED), rough=.34, coat=.35); G = (206., 174., 142.); rg = 12.4; prof = [(.01, 0.)]
    for g in G[::-1]:
        q = np.linspace(-90, 90, 41); prof += [(g - rg - 1.6, 0.)] + [(g + (rg + .0) * math.sin(math.radians(a)), -1.0 - (rg * .62) * math.cos(math.radians(a))) for a in q] + [(g + rg + 1.6, 0.)]
    turned(sc, 'stone', prof + [(228.5, 0.), (229.6, -1.2), (229.7, -6)], 720 if ROUGH else 2880)
    for g in G: turned(sc, M, [(g + rg + 1.5, -.6), (g + rg + 1.6, .30), (g + rg + 2.6, .30), (g + rg + 2.7, -.6)], 1440); turned(sc, M, [(g - rg - 2.7, -.6), (g - rg - 2.6, .30), (g - rg - 1.6, .30), (g - rg - 1.5, -.6)], 1440)
    for g, f, m in zip(G, (.64, .84, .30), (L['a'], L['b'], L['c'])): i = len(sc.items); ball2(sc, m, rg - .9, *at(0 if KIT else 360 * f, g), -1.0 - rg * .62 + rg - .9); part(sc, i, f'ball{G.index(g)}')
    for g in G[:2]:                                                                # small brass pins between the grooves: each tenth
        for q in range(10): i = len(sc.items); turned(sc, M, [(.01, .9), (.9 if q else 1.6, .7), (1.35 if q else 2.3, .0), (1.4 if q else 2.4, -1)], 40); put(sc, i, *at(q * 36, g - 16.))
    big = dict(track=.4, fat=2.3, h=1.0, slope=.8, step=.13); i = len(sc.items)
    if KIT:
        for s in '0123456789': i = len(sc.items); inlay(sc, s, O3, 86, 0, 0, L['num'], **big); part(sc, i, 'digit' + s)
        i = len(sc.items); inlay(sc, ':', O3, 86, 0, 0, L['num'], **big); part(sc, i, 'digitc')
    else: inlay(sc, '10:08', O3, 91, 0, 6, L['num'], **big); inlay(sc, 'SAT 27', O6, 17, 0, 61, L['num'], track=2.6, fat=.2, h=.45, slope=1.2, step=.09)
    for j, (x, t, m) in enumerate(((-62, '6.4K', L['a']), (6, '84', L['b']), (56, '72', L['c']))):
        if KIT: i = len(sc.items); ball2(sc, m, 5.2, 0, 0, 1.0); part(sc, i, f'dot{j}'); continue
        w = Print(8).d and ImageFont.truetype(os.path.join(HERE, 'fonts', O6 + '.ttf'), 200).getlength(t) * 19 / 200; ball2(sc, m, 5.2, x - 9, -52, 1.0); KIT or inlay(sc, t, O6, 18.5, x + w / 2, -52, L['num'], track=.4, fat=.2, h=.45, slope=1.2, step=.09)
    rim(sc, L['reh'], M, 229.8, .6); sc.kit = dict(looks=dict(L, ink='#ecc987'), wells=[])


# ================================================================ 2: hands and a window
def pleat(sc, k=0):
    """Pleat: the dial is a skirt of silk in fine pleats, and all pleats run to one brooch. In the brooch: the date, the steps, the battery."""
    L = [dict(n='Wine', c='#8a1535', metal='gold', glass='#22040d', ink='#f6dcae', soft='#c79a72', reh='#2c0610', hands='gold'), dict(n='Teal', c='#0f5a63', metal='gold', glass='#04181c', ink='#f3e2bd', soft='#8fb0a8', reh='#062a30', hands='gold'),
         dict(n='Midnight', c='#1d3390', metal='steel', glass='#060b22', ink='#e6ecf8', soft='#8f9cc4', reh='#0a1234', hands='steel'), dict(n='Black', c='#3a393f', metal='gold', glass='#0b0b0d', ink='#f3e2bd', soft='#a39a86', reh='#0e0e10', hands='gold')][k]; M = L['metal']; ox, oy = 0., -96.; R = 229.5; N = 84; r0 = 47.
    na, nr = N * (12 if ROUGH else 36), 90 if ROUGH else 300; a = np.arange(na) * 2 * np.pi / na; s = np.linspace(0, 1, nr)
    P = np.repeat((r0 + (332. - r0) * s ** .95)[None], na, 0); TH = np.repeat(a[:, None], nr, 1); g = np.random.default_rng(4); jit = g.uniform(-.10, .10, N + 1); jit[-1] = jit[0]; ph = TH / (2 * np.pi) * N; i0 = np.floor(ph).astype(int) % N; fr = ph - np.floor(ph); cut = .74 + jit[i0]; hi = np.where(fr < cut, fr / cut, (1 - fr) / (1 - cut)); hi = np.sin(np.clip(hi, 0, 1) * math.pi / 2) ** 1.25   # one long side, one short side: a fold of cloth
    wide = P * 2 * np.pi / N; amp = np.minimum(.62 * wide, 8.2) * (1 + .18 * g.standard_normal(N)[i0]); swirl = .62 * (1 - np.exp(-(P - r0) / 150.)) + .05 * np.sin(P / 46.); T2 = TH + swirl; X, Y = ox + P * np.sin(T2), oy + P * np.cos(T2); amp = amp * (.30 + .70 * np.clip((R - 3 - np.hypot(X, Y)) / 14, 0, 1)); z = -7 + amp * hi
    q = np.hypot(X, Y); far2 = q > R; X, Y = np.where(far2, X * R / q, X), np.where(far2, Y * R / q, Y); V = np.stack([X, Y, z], -1).reshape(-1, 3).astype(np.float32); i, j = np.meshgrid(np.arange(na), np.arange(nr - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); e = (i + 1) % na; o = far2.ravel(); w = ~(o[i * nr + j] & o[e * nr + j] & o[e * nr + j + 1] & o[i * nr + j + 1]); i, j, e = i[w], j[w], e[w]
    stuff(sc, 'silk2', L['c'], metal=.68, rough=.33, grain=(420, .05), sheen=.3); sc.add('mesh', ['silk2'], V=V, F=np.stack([i * nr + j, e * nr + j, e * nr + j + 1, i * nr + j + 1], 1).astype(np.int32))
    p = Print(46); KIT or p.text('SAT 27', 0, 20, 12.2, L['ink'], O6, track=1.0); KIT or p.text('6.4K', 0, -1, 25, L['ink'], O6); KIT or p.icon('power', -11, -22, 11, L['ink']); KIT or p.text('84', 4, -22, 14, L['ink'], O6); n0 = 48
    p.arc(40.5, 1.6, 0, 360, '#ffffff'.replace('ffffff', L['glass'][1:])); [p.dot(*at(q * 7.5, 40.5), .8 if q > .64 * n0 else 1.35, L['ink'] if q <= .64 * n0 else L['soft']) for q in range(0 if KIT else n0)]
    stuff(sc, 'glass', L['glass'], p, rough=.3, coat=1.); i = len(sc.items); turned(sc, 'glass', [(.01, -1.), (45.5, -1.)], 360); turned(sc, M, [(43.6, -1.4), (43.9, .4), (45.2, 2.6), (47.6, 4.0), (50., 3.4), (51.6, 1.2), (52., -3), (52., -9)], 1440)
    for q in range(48): pass
    put(sc, i, ox, oy)
    turned(sc, M, [(224.2, -8), (224.5, 1.2), (225.6, 2.4), (227.6, 2.6), (229.2, 1.6), (229.6, -6)], 1440)
    b0 = len(sc.items)
    for h in range(12):
        if h != 6: baton(sc, h * 30, 190 if h % 3 == 0 else 199, 220, 6.0 if h % 3 == 0 else 4.6, M, 4.4, .9, top=M + '_satin', cap=1.0); sc.items[-1]['quiet'] = 1
    marks(sc, b0); H_ = L['hands']; hd, md, sd_ = (0, 0, 0) if KIT else (HD, MD, SD); st = .4 if ROUGH else .11
    for name, fn in (('hour', lambda: hand(sc, hd, dauphine(114, 20, 21), H_, 9, step=st)), ('minute', lambda: hand(sc, md, dauphine(187, 16.5, 27), H_, 14, step=st)), ('second', lambda: seconds(sc, sd_, 202, 44, M, 19, 1.1, 6)), ('cap', lambda: cap(sc, 6.4, H_, 20))): i = len(sc.items); fn(); part(sc, i, name)
    rim(sc, L['reh'], M, 229.8, .4, 8., .85); sc.kit = dict(looks=L, wells=[dict(x=ox, y=-oy, r=45.5, floor='brooch', own='steps', size=25., ty=1., iy=-22., z=11., ink=L['ink'], soft=L['soft'], font=O6)])


# ================================================================ 3: the car
def drum(sc, d, x, y, w, h, R, size, shift, z, name, ink, base):
    """one number drum of an old kilometre counter: it is round, the next figures come over the edge"""
    px = 6 if ROUGH else 14; r = max(w, h) / 2 + 1; W, step = int(2 * r * px), 2 * math.pi * R / 10; f = ImageFont.truetype(os.path.join(HERE, 'fonts', J6 + '.ttf'), int(size * px)); T = int(step * 3 * px); strip = Image.new('L', (W, T), 0); g = ImageDraw.Draw(strip); b = f.getbbox('0')
    for j, v in enumerate(() if d is None else (d - 1, d, d + 1)): t = str(v % 10); g.text((W / 2 - f.getlength(t) / 2, (j + .5) * step * px - (b[1] + b[3]) / 2), t, font=f, fill=255)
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
    L = [dict(n='Black', b='#0e0e10', ink='#f3e7c4', glow='#f6d79a', acc='#ff5a1f', soft='#b9a878', on=.95), dict(n='Cream', b='#efe4c8', ink='#1d3a2c', glow='#ffe2a0', acc='#d2301a', soft='#5a6a58', on=.25),
         dict(n='Racing green', b='#0c2a1e', ink='#f1e8cc', glow='#e9dfa0', acc='#ff6a1f', soft='#a9b08a', on=.8), dict(n='Night blue', b='#0d1a3a', ink='#e4ecfa', glow='#9cc0ff', acc='#ff4a2a', soft='#8fa3cc', on=.85)][k]; I = L['ink']; p = Print(240)
    for q in range(61): a = 225 + 270 * q / 60; big, mid = q % 10 == 0, q % 5 == 0; p.tick(a, 181 if big else 190 if mid else 196, 208, 4.2 if big else 2.4 if mid else 1.2, I, 5.6 if big else None)
    for q in range(0, 61, 10): p.text(str(q), *at(225 + 270 * q / 60, 154), 38, I, J6)
    for m0, s0, w0, w1 in ((286, 1, 'E', 'F'), (74, -1, 'C', 'H')):                  # left the fuel (battery), right the heat (heart)
        a0 = m0 - 30; p.arc(62, 1.3, a0, a0 + 60, I); [p.tick(m0 + v, 62, 70 if abs(v) == 30 else 67, 2.2 if abs(v) == 30 else 1.3, I) for v in (-30, -15, 0, 15, 30)]; p.arc(66.2, 5.2, a0, a0 + 9, L['acc']); [p.text(ch, *at(m0 + s0 * v, 81), 14, I, J6) for ch, v in ((w0, -30), (w1, 30))]
    d = Print(240); d.im = p.im; d.d = ImageDraw.Draw(d.im); KIT or d.text('SAT 27', 0, -112, 18, L['soft'], J6, track=2.2)
    X, Y = grid((-214, -214, 214, 214), .8 if ROUGH else .4); hole = rbox(X, Y, 152, 56, 0, -61, 5); stuff(sc, 'dial', L['b'], d, rough=.5, grain=(420, .09), coat=.12); a = np.asarray(d.im); n = a.shape[0]; f = 4; s = a[::f, ::f, :3].astype(np.float32) * (a[::f, ::f, 3:] > 90); u = d.px / f; h = .50 * nd.gaussian_filter(s, (3 * u, 3 * u, 0)) + .55 * nd.gaussian_filter(s, (11 * u, 11 * u, 0)); v, w = np.mgrid[0:h.shape[0], 0:h.shape[1]]; r = np.hypot((w + .5) / u - 240, (v + .5) / u - 240)
    E = np.empty(h.shape[:2] + (4,), np.uint8); E[..., 3] = 255; E[..., :3] = np.clip(s * .55 + h * .8 * (rgb(L['glow']) / 255) + rgb('#ffb45a') * (.16 * np.exp(-(213 - r) / 20.) * (r < 214))[..., None], 0, 255); sc.a['Edial'] = E; sc.mats['stuff']['dial'].update(lit='Edial', power=L['on'])
    relief(sc, 'dial', np.maximum(np.hypot(X, Y) - 213, -hole), X, Y, lambda q: 0 * q, 0, deep=9)
    stuff(sc, 'under', '#050505', rough=.6); i = len(sc.items); turned(sc, 'under', [(.01, -9), (100, -9)], 90); put(sc, i, 0, -61)
    for x, v, sh, nm in ((-56, 1, 0, 'dr0'), (-22, 0, 0, 'dr1'), (22, 0, 0, 'dr2'), (56, 8, 2.6, 'dr3')): drum(sc, None if KIT else v, x, -61, 32.6, 56, 68, 52, sh, -2.2, nm, '#f6ecd2', '#131315')
    for y in (-52, -70): i = len(sc.items); turned(sc, stuff(sc, 'colon', '#f6ecd2', rough=.4, emit=['#f6e2b4', .5]), [(.01, .8), (2.2, .6), (3., -.4), (3, -2)], 60, -3); put(sc, i, 0, y)
    X2, Y2 = grid((-88, -100, 88, -22), .4 if ROUGH else .22); sd = rbox(X2, Y2, 152, 56, 0, -61, 5); relief(sc, 'steel', np.maximum(sd - 6.4, -sd), X2, Y2, soft(3.2, 3.2), .2, deep=8)
    i = len(sc.items)
    if KIT: jewel(sc, -19, -147, 7.6, '#0a3a22', .0, .2); jewel(sc, 19, -147, 7.6, '#0a1f52', .0, .2); i = len(sc.items)
    jewel(sc, -19, -147, 7.6, '#17c26a', .55, .2); j = len(sc.items); part(sc, i, 'lampa'); jewel(sc, 19, -147, 7.6, '#1b6dff', .75, .2); part(sc, j, 'lampb'); mi = [(-.7, 60), (.7, 60), (2.2, 0), (-2.2, 0)]
    stuff(sc, 'mini', I, rough=.35, coat=.5, emit=['#f6e2b4', .4 if L['on'] > .5 else 0.]); i = len(sc.items); [hand(sc, q, mi, 'mini', 4, .4) for q in ((0,) if KIT else (286 - 30 + 60 * .84, 74 + 30 - 60 * .42))]; part(sc, i, 'wheelmini')
    A = 0 if KIT else 225 + 270 * .6; stuff(sc, 'needle', L['acc'], rough=.3, coat=.8, emit=[L['acc'], .55 if L['on'] > .5 else .2]); i = len(sc.items); hand(sc, A, [(-.9, 184), (.9, 184), (4.2, 0), (5.0, -25), (-5.0, -25), (-4.2, 0)], 'needle', 13, .5, step=.4 if ROUGH else .12); sc.items[-1]['quiet'] = 1; part(sc, i, 'second')
    i = len(sc.items); turned(sc, '#0a0a0b', [(.01, 10.), (12, 9.6), (17, 8.), (19.4, 5.), (20, 0), (20, -4)], 720, 12); turned(sc, 'steel', [(.01, 11.6), (4.6, 11.4), (6.6, 10.4), (7, 8)], 360, 12); part(sc, i, 'cap'); sc.kit = dict(looks=L, wells=[], dial=d)
    turned(sc, 'steel', [(211.6, -2), (212., 3.), (213.5, 7.), (217., 10.2), (221., 11.4), (223., 11.7)], 2880); turned(sc, stuff(sc, 'collar', '#c3c6cc', metal=1., rough=.34, aniso=.5, brush='round'), [(223., 11.7), (225.5, 12.0), (232., 11.6), (239.8, 10.6)], 2880)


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


def furry(sc, x0, y0, course, ground, S=1.62, only=None, hair=80000):
    """a small red fox with real hair, seen from above. x0, y0 = its middle, course = where it walks (clock angle). only = tail | body | head: that part alone (the watch moves them)."""
    USE = dict(tail=(1,), body=(0, 7, 8, 9, 10), head=(2, 3, 4, 5, 6)).get(only, range(11))
    g = np.random.default_rng(31)
    def smooth(pts, n=60): p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; q = np.stack([np.interp(np.linspace(0, s[-1], n), s, p[:, j]) for j in range(3)], 1); f = nd.gaussian_filter1d(q, 5, axis=0, mode='nearest'); f[0], f[-1] = q[0], q[-1]; return f
    BODY = smooth([(2.4, -14.5, 2.6), (2.0, -11, 4.9), (1.1, -6.5, 6.4), (.2, -1, 6.0), (-.5, 4.5, 5.7), (-.7, 9, 5.4), (-1.0, 13, 4.3)]); TAIL = smooth([(1.9, -11.5, 2.2), (2.9, -15.5, 3.3), (4.8, -20.5, 5.2), (7.8, -26, 6.5), (11.2, -31, 5.7), (14.3, -35.4, 3.2), (16.2, -38.6, .6)])
    ca, sa = math.cos(math.radians(-10)), math.sin(math.radians(-10)); HX, HY = -1.5, 16.6; to_h = lambda u, v: ((u - HX) * ca - (v - HY) * sa, (u - HX) * sa + (v - HY) * ca)
    SK, CH = smooth([(0, -3., 5.6), (0, 0, 6.2), (0, 3., 5.3), (0, 6., 3.6), (0, 9.2, 2.2)]), [np.array([(s * 2.5, -.5, 4.4), (s * 6.4, -1.6, 2.0)]) for s in (-1, 1)]; EAR = [np.array([(s * 3.9, -2.4, 2.5), (s * 6.2, -5.4, 2.15), (s * 9.0, -10.2, .2)]) for s in (-1, 1)]
    LEG = [np.array(q, float) for q in ([(-4.4, 7, 2.2), (-7.2, 11.6, 1.7), (-7.6, 13.6, 1.8)], [(4.6, 6.5, 2.2), (7.6, 3.6, 1.7), (8.0, 1.9, 1.8)], [(-4.8, -8, 2.4), (-7.8, -12.6, 1.7), (-8.0, -14.6, 1.8)], [(5.0, -8, 2.4), (8.0, -5.0, 1.7), (8.5, -3.0, 1.8)])]
    def dome(u, v, pts, flat=1.):                                                  # height, how far along, side
        out, along, side = np.zeros_like(u), np.zeros_like(u), np.zeros_like(u); n = len(pts) - 1
        for j, ((ax, ay, ar), (bx, by, br)) in enumerate(zip(pts, pts[1:])):
            ex, ey = bx - ax, by - ay; l2 = ex * ex + ey * ey; t = np.clip(((u - ax) * ex + (v - ay) * ey) / l2, 0, 1); R = ar + (br - ar) * t; du, dv = u - ax - ex * t, v - ay - ey * t; z = np.sqrt(np.maximum(R * R - du * du - dv * dv, 0)) * flat; w = z > out; out = np.where(w, z, out); along = np.where(w, (j + t) / n, along); side = np.where(w, (du * ey - dv * ex) / math.sqrt(l2) / np.maximum(R, .1), side)
        return out, along, side
    def shape(u, v):
        hu, hv = to_h(u, v); none = np.zeros_like(u); L = [dome(u, v, BODY), dome(u, v, TAIL, .85)] + [dome(hu, hv, q, f) for q, f in ((SK, .9), (CH[0], .75), (CH[1], .75), (EAR[0], .8), (EAR[1], .8))] + [dome(u, v, q, .8) for q in LEG]; L = [q if i in USE else (none, none, none) for i, q in enumerate(L)]; lift = (2.2, 1.9, 4.4, 4.0, 4.0, 5.6, 5.6, 0, 0, 0, 0)
        Z = np.stack([np.where(h > 0, h + b, 0) for (h, _, _), b in zip(L, lift)]); k = Z.argmax(0); top = Z.max(0); Zs = np.where(top > 0, top + .8 * np.log(np.where(Z > 0, np.exp((Z - top) / .8), 0).sum(0) + 1e-9), 0); pick = lambda i: np.take_along_axis(np.stack([q[i] for q in L]), k[None], 0)[0]; return Zs, k, pick(1), pick(2), hu, hv
    c0 = {n: rgb(h) for n, h in dict(red='#d8541a', deep='#9a3410', gold='#f0893c', white='#fff6ea', black='#1c100c').items()}; mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
    def paint(k, al, sd, hu, hv):
        n = len(k); c = np.repeat(c0['red'][None], n, 0); B, T, H, C, E, G = k == 0, k == 1, k == 2, (k == 3) | (k == 4), (k == 5) | (k == 6), k > 6
        c = np.where(B[:, None], mix(mix(c, c0['deep'], np.exp(-(sd / .30) ** 2) * .75), c0['gold'], (np.abs(sd) - .5) / .45 * .85), c); c = np.where(T[:, None], mix(mix(mix(c, c0['deep'], np.exp(-(sd / .4) ** 2) * .55), c0['gold'], (np.abs(sd) - .45) / .5 * .7), c0['white'], (al - .74 + .03 * g.standard_normal(n)) / .05), c)
        c = np.where(H[:, None], mix(mix(c, c0['gold'], (1.5 - np.abs(hu)) / 2 * .35), c0['white'], np.minimum((np.abs(hu) - 1.35) / .7, (hv + .4) / 1.6)), c); c = np.where(C[:, None], mix(c, c0['white'], (al - .16 + .05 * g.standard_normal(n)) / .2), c); c = np.where(E[:, None], mix(c, c0['black'], (al - .46) / .12), c); c = np.where(G[:, None], mix(c, c0['black'], (al - .12) / .2), c); return c
    h = math.radians(course); out = lambda u, v: (x0 + S * (u * math.cos(h) + v * math.sin(h)), y0 + S * (-u * math.sin(h) + v * math.cos(h)))
    st = .24 if ROUGH else .10; U_, V_ = grid((-14, -42, 20, 31), st); Z, k, al, sd, hu, hv = shape(U_, V_); skin = np.where(hv > -1, nd.gaussian_filter(Z, .5 / st), nd.gaussian_filter(Z, 1.0 / st)); gy, gx = np.gradient(skin, st); gy = -gy; bot = float(np.median(ground(*out(U_[Z > 0], V_[Z > 0])))) - .4 if ground else -.4   # it stands a little in the snow
    zf = lambda z: bot + z * S; lin = lambda c: np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4)
    # the skin under the hair
    q = Z > .25; q = q[:-1, :-1] & q[1:, :-1] & q[:-1, 1:] & q[1:, 1:]; idx = np.arange(Z.size).reshape(Z.shape); F = np.stack([idx[1:, :-1][q], idx[1:, 1:][q], idx[:-1, 1:][q], idx[:-1, :-1][q]], 1); use = np.unique(F); new = np.full(Z.size, -1); new[use] = np.arange(len(use)); X_, Y_ = out(U_.ravel()[use], V_.ravel()[use]); ks = k.ravel()[use]; pc = paint(ks, al.ravel()[use], sd.ravel()[use], hu.ravel()[use], hv.ravel()[use]).mean(1)
    VV, FF = np.stack([X_, Y_, zf(skin.ravel()[use]) - .25], 1).astype(np.float32), new[F].astype(np.int32); sc.add('mesh', ['#7a2a0e', '#140b08', '#cdb9a6'], V=VV, F=FF, K=np.where(pc < 45, 1, np.where(pc > 165, 2, 0))[FF].max(1).astype(np.int32))
    # the hair
    n = 9000 if ROUGH else hair; w = (Z * (Z > .5)).ravel() > 0; pr = np.sqrt(1 + (gx ** 2 + gy ** 2).clip(0, 9)).ravel() * w; at_ = g.choice(Z.size, n, p=pr / pr.sum()); u, v = U_.ravel()[at_] + g.uniform(-.5, .5, n) * st, V_.ravel()[at_] + g.uniform(-.5, .5, n) * st; _, k, al, sd, hu, hv = shape(u, v); at2 = lambda f: nd.map_coordinates(f, [(V_[0, 0] - v) / st, (u - U_[0, 0]) / st], order=1, mode='nearest')
    eyes = [(s * 2.5, 3.1) for s in (-1, 1)]; ok = np.hypot(hu, hv - 10.4) > 1.5
    for ex, ey in eyes: ok &= np.hypot(hu - ex, hv - ey) > 1.15
    u, v, k, al, sd, hu, hv = (q[ok] for q in (u, v, k, al, sd, hu, hv)); n = len(u); z, nx, ny = at2(skin), -at2(gx), -at2(gy); N_ = np.stack([nx, ny, np.ones(n)], 1); N_ /= np.linalg.norm(N_, axis=1)[:, None]
    def flow(pts): d = np.gradient(pts[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; s = np.linspace(0, 1, len(pts)); return np.stack([np.interp(al, s, d[:, j]) for j in (0, 1)], 1), lambda q: np.stack([q[:, 1], -q[:, 0]], 1)
    D = np.zeros((n, 2)); LEN = np.zeros(n)
    fb, rt = flow(BODY); m_ = k == 0; D[m_] = (-fb + rt(fb) * (sd * .45)[:, None])[m_]; LEN[m_] = 3.0
    ft, rt = flow(TAIL); m_ = k == 1; D[m_] = (ft + rt(ft) * (sd * .60)[:, None])[m_]; LEN[m_] = (4.6 - 1.2 * np.abs(al - .5) * 2)[m_]
    back = lambda a, b: np.stack([a * ca + b * sa, -a * sa + b * ca], 1); m_ = k == 2; hd = back(hu * .30, -(10.5 - hv) * .16); D[m_] = hd[m_]; LEN[m_] = (.55 + 1.5 * np.clip((7.5 - hv) / 8, 0, 1))[m_]
    for j, s in ((3, -1), (4, 1)): m_ = k == j; D[m_] = back(np.full(n, s * 1.), np.full(n, -.75))[m_]; LEN[m_] = 2.9
    for j, s in ((5, -1), (6, 1)): m_ = k == j; D[m_] = back(np.full(n, s * .42), np.full(n, -.9))[m_]; LEN[m_] = 1.1
    for j, q in enumerate(LEG): fl, _ = flow(q); m_ = k == 7 + j; D[m_] = fl[m_]; LEN[m_] = 1.0
    D /= np.linalg.norm(D, axis=1)[:, None] + 1e-6; q = g.normal(0, .20, n); D = np.stack([D[:, 0] * np.cos(q) - D[:, 1] * np.sin(q), D[:, 0] * np.sin(q) + D[:, 1] * np.cos(q)], 1); D3 = np.c_[D, np.zeros(n)]; D3 -= N_ * (D3 * N_).sum(1)[:, None]; D3 /= np.linalg.norm(D3, axis=1)[:, None] + 1e-6
    LEN *= g.uniform(.65, 1.2, n); K = 5; t = np.linspace(0, 1, K); P = np.stack([u, v, z], 1)[:, None] + D3[:, None] * (LEN[:, None] * t)[..., None] + N_[:, None] * (LEN[:, None] * .40 * t * (1 - .55 * t))[..., None]; P[..., 2] -= (LEN[:, None] * .10 * t ** 2) * (k == 1)[:, None]
    X_, Y_ = out(P[..., 0], P[..., 1]); P = np.stack([X_, Y_, zf(P[..., 2])], -1); P[..., 2] = np.maximum(P[..., 2], bot + .5); col = paint(k, al, sd, hu, hv) * g.normal(1, .13, n)[:, None]; col = lin(np.clip(col, 0, 255))[:, None] * (.50 + .72 * t)[None, :, None]
    R = (.075 if not ROUGH else .2) * S * (1 - .82 * t); sc.add('curves', ['fuzz'], n=np.full(n, K, np.int32), P=P.reshape(-1, 3).astype(np.float32), r=np.tile(R, n).astype(np.float32), c=np.concatenate([col, np.ones((n, K, 1))], -1).reshape(-1, 4).astype(np.float32))
    if 2 not in USE: return
    for (a, b), r, up in [(e, .92, .45) for e in eyes] + [((0, 10.7), 1.35, .1)]:
        uu, vv = HX + a * ca + b * sa, HY - a * sa + b * ca; zz = float(nd.map_coordinates(skin, [[(V_[0, 0] - vv) / st], [(uu - U_[0, 0]) / st]], order=1)[0]); ball2(sc, '#0b0706', r * S, *[float(q) for q in out(uu, vv)], zf(zz) + up * S)


SNOW = [dict(n='Morning', hi='#fbfbfd', lo='#7ba7e8', du='#9db9ea', i0='#4a86cf', i1='#1f4f9c', s='#2c5ca6', reh='#2a56a8', sheen=.15, glow=0., ex=.06, ink='#a9ccff', soft='#7fa6dc'),
        dict(n='Sunset', hi='#fff1ea', lo='#de8fb2', du='#f7a983', i0='#c95a86', i1='#872a58', s='#9a3565', reh='#8a2f5e', sheen=.15, glow=0., ex=.06, ink='#ffc2d4', soft='#d78fab'),
        dict(n='Moonlight', hi='#86a4e2', lo='#1c2f69', du='#22386f', i0='#ffd994', i1='#ffc563', s='#ffdc9a', reh='#101f4a', sheen=.03, glow=.75, ex=.10, ink='#ffdc9a', soft='#c9a86a')]
E_ = 236.
press = lambda sd, d, w: d * (lambda q: q * q * (3 - 2 * q))(np.clip(.5 - sd / w, 0, 1))


def snow(sc, L, name, H0, X, Y, step, deep=0., big=None, small=None, flat=False):
    """one field of snow. deep = how deep it is pressed, big and small = the edge of words that are pressed in it, flat = no hills, no evening"""
    H_ = H0.copy(); r = np.hypot(X, Y)
    if big is not None: k = np.clip(np.exp(-np.maximum(big, 0) / 26.), 0, 1); H_ = H_ * (1 - .55 * k) + 1.1 * np.exp(-((big - 2.2) / 2.) ** 2) - press(big, 6.2, 2.6)
    if small is not None: H_ = H_ - press(small, 1.1, 1.0)
    H_ = H_ - deep; gy, gx = np.gradient(nd.gaussian_filter(H_, 1.2 / step), step); gy = -gy; lit = nd.gaussian_filter(gx * .62 - gy * .62, 1.); hollow = np.clip((nd.gaussian_filter(H_, 7 / step) - H_) / 4.5, 0, 1); shade = np.clip(.10 - lit * 1.7 + .75 * hollow, 0, 1)[..., None]
    col = rgb(L['hi']) * (1 - shade) + rgb(L['lo']) * shade; glow = np.zeros(X.shape + (3,), np.float32)
    if not flat: dusk = np.clip((-(X * .5 - Y * .6) + 120) / 520, 0, 1)[..., None]; col = col * (1 - .16 * dusk) + rgb(L['du']) * .16 * dusk
    for sd, w, c in ((big, 1.6, None), (small, .7, L['s'])):
        if sd is None: continue
        m = np.clip(.5 - sd / w, 0, 1)[..., None]; t_ = np.clip((Y + 40) / 90, 0, 1)[..., None] if not flat else .5
        if c: m = m * .92; c = rgb(c)
        else: c = rgb(L['i1']) * t_ + rgb(L['i0']) * (1 - t_)
        col = col * (1 - m) + c * m; glow = glow * (1 - m) + c * m
    px = 4 if ROUGH else 8; N = int(2 * E_ * px)
    def pic(c): A = np.empty((N, N, 4), np.uint8); A[..., :3] = np.asarray(Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)); A[..., 3] = 0; return A
    sc.a['P' + name] = pic(col); sc.mats.setdefault('stuff', {})[name] = dict(base='#f4f8ff', print='P' + name, r=E_, rough=.55, grain=(620, .16), sheen=L['sheen'])
    if L['glow']: sc.a['E' + name] = pic(glow); sc.mats['stuff'][name].update(lit='E' + name, power=L['glow'])
    relief(sc, name, r - 235.2, X, Y, lambda d: 0 * d, 0, deep=12, H=H_)


def prints(X, Y, n, r0, z=1.32):
    """the first n paw prints, one for each minute; the old ones are softer"""
    deep = np.zeros_like(X)
    for q in range(n):
        a, sg = q * 6., 1 if q % 2 else -1; x, y = at(a, r0 + 4.2 * sg); w = (np.abs(X - x) < 11) & (np.abs(Y - y) < 11); u0, v0 = X[w] - x, Y[w] - y; h = math.radians(a + 90 + 5 * sg); u, v = u0 * math.cos(h) - v0 * math.sin(h), u0 * math.sin(h) + v0 * math.cos(h)
        sd = np.minimum.reduce([(np.hypot(u / (3.0 * z), (v + 1.9 * z) / (2.4 * z)) - 1) * 2.6 * z] + [np.hypot(u - tx * z, (v - ty * z) / 1.25) - 1.08 * z for tx, ty in ((-2.9, 1.3), (-1.05, 3.2), (1.05, 3.2), (2.9, 1.3))]); new = q / n if not KIT else .62; deep[w] = np.maximum(deep[w], press(sd, 1.7 + 1.9 * new, 2.6 - 1.1 * new))
    return deep


def paw(q, x, y, z): [q.dot(x + a * z, y + b * z, c * z, '#ffffff') for a, b, c in ((0, -1.6, 2.5), (-1.3, -2.2, 1.5), (1.3, -2.2, 1.5), (-3., 1.2, 1.15), (-1.1, 3., 1.2), (1.1, 3., 1.2), (3., 1.2, 1.15))]


SHEET = [((d % 5 - 2) * 76., 62. - 124. * (d // 5)) for d in range(10)] + [(0., 190.)]     # where the ten figures (and the colon) lie on the sheet of the kit


def fox(sc, k=0):
    """First Snow: fresh snow. A small red fox walks round the dial, one paw print each minute. At the full hour new snow covers them."""
    L = SNOW[k]; n_, r0 = 42, 189.; step = .8 if ROUGH else .30; X, Y = grid((-E_, -E_, E_, E_), step); r = np.hypot(X, Y); m = X.shape[0]
    d1 = nd.zoom(fbm(300, 1.6, 41, 2, .35), m / 300, order=1)[:m, :m]; d2 = nd.zoom(fbm(600, 7., 42, 3, .5), m / 600, order=1)[:m, :m]; H0 = 9.5 * d1 + .5 * d2 + 7 * np.clip((r - 208) / 28, 0, 1) ** 2; stuff(sc, 'rehaut', L['reh'], metal=.25, rough=.35, coat=.6); sc.kit = dict(looks=L, wells=[])
    if KIT:
        snow(sc, L, 'snow', H0 * (1 - .4 * np.clip(1 - r / 150, 0, 1)), X, Y, step); i = len(sc.items); snow(sc, L, 'snow1', H0 * (1 - .4 * np.clip(1 - r / 150, 0, 1)), X, Y, step, deep=prints(X, Y, 60, r0)); part(sc, i, 'prints')
        big = np.full_like(X, 99.)
        for s, (x, y) in zip('0123456789:', SHEET): big = np.minimum(big, text(X, Y, s, O3, 100, x, y, 0, 1.7))
        i = len(sc.items); snow(sc, L, 'snow2', 0 * H0, X, Y, step, big=big, flat=True); part(sc, i, 'sheet'); i = len(sc.items); snow(sc, L, 'snow3', 0 * H0, X, Y, step, flat=True); part(sc, i, 'bare')
        for q in ('tail', 'body', 'head'): i = len(sc.items); furry(sc, 0, r0, 90, None, only=q, hair=36000); part(sc, i, q)
        i = len(sc.items); furry(sc, 0, r0, 90, None, hair=60000); part(sc, i, 'fox')
    else:
        big = text(X, Y, '10:42', O3, 108, 0, 4, .5, 1.7); s1 = text(X, Y, 'SAT 27', O6, 17.5, 0, 70, 2.6, .1); s2 = np.minimum(text(X, Y, '6.4K', O6, 20, -33, -62, .4, .1), text(X, Y, '84', O6, 20, 45, -62, .4, .1)); q = Print(240, 8); q.icon('power', 24, -62, 17, '#ffffff'); paw(q, -71, -62, 1.75)
        al = np.asarray(q.im)[..., 3]; nn = al.shape[0]; s3 = from_mask(al[np.clip(((240 - Y) / 480 * nn).astype(int), 0, nn - 1), np.clip(((X + 240) / 480 * nn).astype(int), 0, nn - 1)] / 255., step, .6); snow(sc, L, 'snow', H0, X, Y, step, prints(X, Y, n_, r0), big, np.minimum(s1, np.minimum(s2, s3)))
        a = n_ * 6. + 9.; x, y = at(a, r0); furry(sc, x, y, a + 90, lambda x, y: H0[np.clip(((E_ - y) / step).astype(int), 0, m - 1), np.clip(((x + E_) / step).astype(int), 0, m - 1)])
    flange(sc, 'rehaut', 6.4, 234.6, 239.8, 3.4, 'rehaut')


HERO = dict(marbles=marbles, pleat=pleat, drive=drive, snowflake=snowflake, fox=fox); EXPOSURE = dict(marbles=.25, drive=.25, snowflake=.35, pleat=.15, fox=.06)
if __name__ == '__main__':
    name, out = sys.argv[1:3]; name, _, k = name.partition('.'); sc = Scene(); HERO[name](sc, int(k or 0)); st = sc.mats.get('stuff', {}); [s.pop('fume', None) for s in st.values()]
    sc.save(out, back='#050506', stuff=st, exposure=EXPOSURE[name]); print(name, len(sc.items), 'parts,', sum(v.nbytes for v in sc.a.values()) // 2 ** 20, 'MB', flush=True)
