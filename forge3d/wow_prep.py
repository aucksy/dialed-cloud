"""wow_prep.py <scene> <look> <folder>: what Blender needs before it draws a "never seen" face (wow.py): shapes, stones, prints.
Units: 480 wide, the middle is 0,0, y goes UP in the 3D scene. A picture has y going down as always."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
fontf = lambda f, s: ImageFont.truetype(os.path.join(HERE, 'fonts', f + '.ttf'), int(round(s)))


# figkit (wow_kit.py): SHEET = none: the bare dial; 0 .. 4: the figures 2q and 2q + 1, top left and bottom right; sea: the water of the beach. PLACE = how far a figure stands from the middle
SHEET = os.environ.get('SHEET', '')
PLACE = dict(pins=(61.1, 81.4), caravan=(62, 84), beach=(62, 71), ferro=(66, 84), party=(58, 90), quill=(67, 80), melt=(72, 84))
def sheet(name, lines=()): X, Y = PLACE[name]; return lines if not SHEET else [(str(2 * int(SHEET) + q), (q * 2 - 1) * X, (1 - q * 2) * Y) for q in (0, 1)] if SHEET.isdigit() else []
def room(x, y, w=128., h=150., r=40.): a, b = np.abs(x) - w + r, np.abs(y) - h + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r      # how far from the place of the four figures


def words(lines, n, font, size, track=0, half=240):
    """a white-on-black picture n x n of lines (text, x, y up, size); 1 = ink"""
    k = n / (2 * half) * 3; im = Image.new('L', (n * 3, n * 3)); g = ImageDraw.Draw(im)
    for t, x, y, *s in lines:
        f = fontf(font, (s[0] if s else size) * k); w = [f.getlength(c) + track * k for c in t]; W = sum(w) - track * k; b = f.getbbox('0' if t[0].isdigit() else 'H'); px = (half + x) * k - W / 2; py = (half - y) * k - (b[1] + b[3]) / 2
        for c, q in zip(t, w): g.text((px, py), c, font=f, fill=255); px += q
    return np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255


def fbm(n, cells, seed, octave=6, fall=.5):
    g = np.random.default_rng(seed); out = np.zeros((n, n), np.float32); a = 1.
    for o in range(octave): c = int(cells * 2 ** o) + 3; k = g.standard_normal((c + 1, c + 1)); q = np.linspace(.5, c - .5, n); u, v = np.meshgrid(q, q); out += a * nd.map_coordinates(k, [v, u], order=3, mode='nearest', prefilter=True).astype(np.float32); a *= fall
    return out / out.std() / 2.


look_up = lambda f, x, y: nd.map_coordinates(f, [y, x], order=1, mode='reflect')
mix = lambda a, b, t: a * (1 - t) + b * t
sdf = lambda m: nd.distance_transform_edt(m > .5) - nd.distance_transform_edt(m <= .5) if (m > .5).any() else np.full(m.shape, -200.)          # + inside
save = lambda out, name, a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(out, name))
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


# ---------- 1 the field of pillars ----------
def pins(out, look):
    n = 960; m = words(sheet('pins', [('10', 0, 80), ('08', 0, -80)]), n, 'outfit_600', 188, 6); d = sdf(m) * 480 / n; m = nd.gaussian_filter(m, 5.5); s = 4.7; dx, dy = s, s * math.sqrt(3) / 2; P = []; f = fbm(n, 3, 5, 3)
    for j in range(-60, 61):
        for i in range(-54, 55):
            x, y = (i + (j % 2) / 2) * dx, j * dy; r = math.hypot(x, y)
            if r > 238: continue
            a, w, q = (look_up(t, [(x + 240) * n / 480], [(240 - y) * n / 480])[0] for t in (m, f, d)); o = max(0., -q)
            if SHEET: o = 22.6 + max(0., -8 * math.log(sum(math.exp(-(math.hypot(max(abs(x - X * 61) - 12, 0), max(abs(y - Y * 81) - 30, 0)) - 42) / 8) for X in (-1, 1) for Y in (-1, 1))))      # the same ground for all ten figures: low and calm round the four places, then waves
            wave = 8.5 * math.cos(o / 7.2) * math.exp(-o / 46); h = 12 + wave * (1 - smooth(.05, .5, a)) + 4 * w + 46 * smooth(.12, .92, a) + 16 * smooth(205, 240, r)
            for X, Y, W, H in ((183, 0, 33, 3), (0, 207, 33, 2)) if SHEET else ():      # four quiet places in the city, where the small words stand: all pins are low there
                u = math.hypot(max(abs(abs(x) - X) - W, 0), max(abs(abs(y) - Y) - H, 0)); h += (3.5 - h) * (1 - smooth(12, 21, u))
            P.append((x, y, h, a))
    np.save(os.path.join(out, 'pins.npy'), np.array(P, np.float32)); np.save(os.path.join(out, 'pinstep.npy'), np.array([s]))


# ---------- 2 liquid metal ----------
def ferro(out, look):
    from skimage import measure
    n = 480; m = nd.gaussian_filter(words(sheet('ferro', [('10', 0, 84), ('08', 0, -84)]), n, 'outfit_600', 178, 26), 1.8); d = nd.gaussian_filter(sdf(np.clip(m, 0, 1)), 1.4)
    nz = 64; z = np.arange(nz, dtype=np.float32) - 4; dd = d[None].astype(np.float32); H = 15.                      # a soft fat body: round over the edge
    q = np.sqrt(np.maximum(H - np.minimum(dd, H), 0) ** 2 + np.maximum(z[:, None, None], 0) ** 2) - H; V = np.maximum(q, -z[:, None, None] - 3.).astype(np.float32); g = np.random.default_rng(4)
    def thorn(p, a, L, rb, k=4.5):
        a = np.array(a, float); a /= np.linalg.norm(a); e = np.array(p) + a * L; lo = np.floor(np.minimum(p, e) - rb - 7).astype(int); hi = np.ceil(np.maximum(p, e) + rb + 7).astype(int); lo = np.maximum(lo, 0); hi = np.minimum(hi, (n, n, nz))
        X, Y, Z = np.meshgrid(*(np.arange(lo[i], hi[i], dtype=np.float32) - p[i] for i in range(3)), indexing='ij'); t = np.clip((X * a[0] + Y * a[1] + Z * a[2]) / L, 0, 1); r = rb * (1 - t) ** 1.7 + .35
        D = np.sqrt((X - a[0] * L * t) ** 2 + (Y - a[1] * L * t) ** 2 + (Z - a[2] * L * t) ** 2) - r; D = D.transpose(2, 1, 0); S = (slice(lo[2], hi[2]), slice(lo[1], hi[1]), slice(lo[0], hi[0])); A = V[S]; h = np.clip(.5 + .5 * (A - D) / k, 0, 1); V[S] = mix(A, D, h) - k * h * (1 - h)
    beat = 1.
    if SHEET == 'none': return
    gy, gx = np.gradient(nd.gaussian_filter(d, 2)); lab, _ = nd.label(m < .5); outer = lab[2, 2]
    for c in measure.find_contours(d, 1.):
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; k = max(4, int(round(L[-1] / 13.5)))
        for s in np.arange(k) / k * L[-1]:
            y, x = np.interp(s, L, c[:, 0]), np.interp(s, L, c[:, 1]); nx, ny = -look_up(gx, [x], [y])[0], -look_up(gy, [x], [y])[0]; u = math.hypot(nx, ny) + 1e-6; ox, oy = int(np.clip(x + nx / u * 5, 0, n - 1)), int(np.clip(y + ny / u * 5, 0, n - 1)); far = lab[oy, ox] == outer
            tx, ty = int(np.clip(x + nx / u * 13, 0, n - 1)), int(np.clip(y + ny / u * 13, 0, n - 1)); free = np.clip((-d[ty, tx] / 13 - .20) / .55, 0, 1)      # no room (inside a 4, in a corner): a short thorn, or none
            if free < .3: continue
            thorn((x - nx / u * 5, y - ny / u * 5, 8.), (nx / u, ny / u, .34), (24 if far else 11) * free * beat * g.uniform(.8, 1.12), 6.4 if far else 4.8)
    s = 14.5
    for j in range(-20, 21):
        for i in range(-20, 21):
            x, y = 240 + (i + (j % 2) / 2) * s, 240 + j * s * .866
            if 0 <= x < n and 0 <= y < n and d[int(y), int(x)] > 9: thorn((x, y, 11.), (g.normal(0, .06), g.normal(0, .06), 1), 25 * beat, 6.2)
    v, f, _, _ = measure.marching_cubes(V, 0.); v = np.stack([v[:, 2] - 240 + .5, 240 - .5 - v[:, 1], v[:, 0] - 4], 1); np.savez(os.path.join(out, 'ferro.npz'), V=v.astype(np.float32), F=f[:, ::-1].astype(np.int32)); print('## ferro', len(v))


# ---------- 3 the wooden track ----------
def velo(out, look):
    n = 2400; v, u = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (u + .5) / n * 480 - 240, 240 - (v + .5) / n * 480; r = np.hypot(x, y); a = np.arctan2(y, x); g = np.random.default_rng(8)
    pw = 2.6; row = np.floor(r / pw).astype(int); R = np.clip(row, 0, 99); off = g.uniform(0, 6.28, 100); cnt = np.maximum(6, (np.arange(100) * pw * 6.28 / 58).astype(int)); q = ((a + off[R]) % 6.28319) / 6.28319 * cnt[R]; pl = np.floor(q).astype(int); tone = g.normal(0, 1, (100, 60))[R, pl % 60]
    gr = fbm(n, 60, 3, 3); polar = look_up(fbm(1200, 14, 5, 5), (a + 3.2) * 170, (r * 26) % 1199)
    W0, W1, B0, B1, B2 = [('#c98745', '#f4c886', '#1477d4', '#d42a2f', '#1f57c8'), ('#4a2a1a', '#94603a', '#e3a21a', '#f5b81e', '#e9e4d8'), ('#dcbf90', '#fdeccd', '#8c1732', '#b01c3c', '#3a0d1a'), ('#0f4c55', '#2a8f92', '#1a1b20', '#ff6a1e', '#f4efe2')][int(look)]      # the boards, the apron, the two lines
    wood = mix(rgb(W0)[None, None], rgb(W1)[None, None], np.clip(.52 + .17 * tone + .10 * polar + .03 * gr, 0, 1)[..., None])
    seam = np.minimum(np.abs((r / pw) % 1 - .5) * 2, 1); joint = np.abs(q % 1 - .5) * 2; wood *= (1 - .30 * smooth(.80, 1., seam) - .30 * smooth(.985, 1., joint) * (r > 100))[..., None]
    def band(c, r0, r1, col, k=1.): t = smooth(r0 - .3, r0 + .3, r) * (1 - smooth(r1 - .3, r1 + .3, r)) * k; return mix(c, rgb(col)[None, None], (t * (.93 + .07 * np.clip(tone, -1, 1)))[..., None])
    c = band(wood, 128, 143, B0); c = band(c, 148, 150.2, '#17181c'); c = band(c, 162, 164.4, B1); c = band(c, 189, 191.4, B2)
    for k in range(60):                                                                                               # the minutes: white strokes over the black line
        A = k * math.pi / 30; w = np.abs((a - (math.pi / 2 - A) + math.pi) % (2 * math.pi) - math.pi) * r; big = k % 5 == 0; t = (1 - smooth(.55 if not big else 1.1, .95 if not big else 1.6, w)) * smooth(130.5, 131, r) * (1 - smooth(*((140, 140.5) if big else (136, 136.5)), r)); c = mix(c, rgb('#ffffff')[None, None], t[..., None])
    L = [dict(floor='#0f3d33', ink='#f6efe0'), dict(floor='#14213f', ink='#ffffff'), dict(floor='#4a0f22', ink='#fff0e4'), dict(floor='#131316', ink='#ffffff')][int(look)]
    fl = rgb(L['floor'])[None, None] * (1 + .035 * fbm(n, 5, 9, 6)[..., None]); c = np.where((r < 128)[..., None], fl, c); c = band(c, 126.2, 128, '#f6efe0')
    ink = words([('10:08', 0, 4)], n, 'sairasemicondensed_600', 92, 1) + words([('WED 30', 0, 62, 22), ('6.4K', -36, -54, 22), ('84', 44, -54, 22)], n, 'sairasemicondensed_600', 22, 1.5)
    c = mix(c, rgb(L['ink'])[None, None], (np.clip(ink, 0, 1) * (.985 + .03 * gr) * (os.environ.get('KIT') != '1'))[..., None]); save(out, 'velo.png', c * 1.04)


# ---------- 4 stones cut like flowers ----------
def inlay(out, look):
    n = 2400; k = 2; N = n * k; s = N / 480; ids = Image.new('L', (N, N), 0); g = ImageDraw.Draw(ids); Q = [1.]; C = lambda x, y: ((x * Q[0] + 240) * s, (240 - y * Q[0]) * s); T = np.linspace(0, 1, 60)      # Q: the flowers are a little smaller than the dial, so that words fit in the blue band round them
    def at(a, r, x, y): a = math.radians(a); return C((r + y) * math.sin(a) + x * math.cos(a), (r + y) * math.cos(a) - x * math.sin(a))
    def petal(a, r, L, w, i, tip=1.25, bend=0., tilt=0.):
        """a petal that starts at r and is L long; w = half its width; tip > 1 = pointed"""
        W = w * np.sin(np.pi * T ** .82) ** tip; c = math.radians(tilt); pts = []
        for S, tt, ww in [(1, T, W), (-1, T[::-1], W[::-1])]:
            for t, q in zip(tt, ww): X, Y = S * q + bend * t * t * L, t * L; pts.append(at(a, r, X * math.cos(c) + Y * math.sin(c), Y * math.cos(c) - X * math.sin(c)))
        g.polygon(pts, fill=i)
    def dot(a, r, q, i): x, y = at(a, r, 0, 0); q *= Q[0]; g.ellipse((x - q * s, y - q * s, x + q * s, y + q * s), fill=i)
    def ring(r0, r1, i, under):
        for q, f in ((r1, i), (r0, under)): g.ellipse((*C(-q, q), *C(q, -q)), fill=f)
    # 1 lapis 2 carnelian 3 malachite 4 mother of pearl 5 yellow jasper 6 black onyx 7 pink agate 8 turquoise
    ring(216, 236, 1, 0)
    for h in range(60): dot(h * 6, 232.4, 1.35 if h % 5 else 2.5, 5 if h % 5 else 4)
    Q[0] = .95
    for h in range(12):
        a = h * 30
        petal(a + 15, 150, 62, 7, 3, 1.1, .20, 14); petal(a + 15, 150, 62, 7, 3, 1.1, -.20, -14); petal(a + 15, 168, 46, 6.5, 8, 1.2)
        petal(a, 120, 92, 25, 7, 1.35); petal(a, 126, 78, 17, 2, 1.35); petal(a, 134, 56, 8.5, 5, 1.3); dot(a, 219, 3.4, 2)
        dot(a + 15, 221, 2.6, 1)
    for h in range(12): a = h * 30 + 15; petal(a, 84, 66, 15, 3, 1.3); petal(a, 88, 50, 7, 8, 1.3)
    for h in range(12): a = h * 30; petal(a, 58, 62, 15.5, 1, 1.35); petal(a, 64, 46, 8, 4, 1.35)
    for h in range(24): petal(h * 15 + 7.5, 38, 24, 4.6, 2 if h % 2 else 5, 1.2)
    ring(30, 38, 6, 4)
    for h in range(16): dot(h * 22.5, 34, 1.7, 5)
    for h in range(8): petal(h * 45, 6, 22, 7, 1, 1.2)
    dot(0, 0, 7, 5)
    I = np.asarray(ids); edge = nd.maximum_filter(I, 3) != nd.minimum_filter(I, 3); de = nd.distance_transform_edt(~edge).astype(np.float32) / s; gold = 1 - smooth(.50, .78, de); gold = np.asarray(Image.fromarray((gold * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS), np.float32) / 255; I = I[::k, ::k]
    v, u = np.mgrid[0:n, 0:n].astype(np.float32); w1, w2 = fbm(n, 5, 1, 5), fbm(n, 5, 2, 5); cl = fbm(n, 9, 3, 6, .6); fine = fbm(n, 70, 4, 4, .6); piece = np.random.default_rng(3).uniform(0, 1, 256)
    ang = np.floor((np.degrees(np.arctan2(u - n / 2, n / 2 - v)) % 360 + 15) / 30); off = ang * 37
    q = np.clip(.5 + .4 * cl, 0, 1)[..., None]; sp = look_up(fbm(n, 120, 6, 2), u, v)
    lap = mix(rgb('#0a1c66'), rgb('#1f49b8'), q) ; lap = mix(lap, rgb('#c9d3ea'), (.55 * smooth(1.05, 1.6, w1 + .25 * fine))[..., None]); lap = mix(lap, rgb('#e3b64e'), smooth(1.45, 1.6, sp)[..., None])
    band = np.sin((np.hypot(u - n / 2 + 90 * w1, v - n / 2 + 90 * w2) / n * 480 + off) * 1.15); mal = mix(rgb('#04402f'), rgb('#25a877'), np.clip(.5 + .42 * band + .16 * fine, 0, 1)[..., None])
    car = mix(rgb('#8e1c0c'), rgb('#e5562a'), np.clip(.5 + .33 * cl + .15 * w2, 0, 1)[..., None]); mop = mix(rgb('#dfe9e6'), rgb('#f7e6ea'), np.clip(.5 + .5 * np.sin(6 * w1 + 3 * w2), 0, 1)[..., None])
    yel = mix(rgb('#b87613'), rgb('#f0bd4a'), q); onyx = mix(rgb('#0b0b0e'), rgb('#26262c'), q); pink = mix(rgb('#e2a08e'), rgb('#f6d3c4'), np.clip(.5 + .5 * np.sin(9 * w1 + 2 * fine), 0, 1)[..., None]); tur = mix(rgb('#1a8e96'), rgb('#55c9c4'), q); tur = mix(tur, rgb('#3c2a1c'), (.7 * smooth(.92, 1.0, 1 - np.abs(w1 + .3 * fine) * 1.6))[..., None])
    vein = np.abs(look_up(fbm(n, 3.2, 11, 7, .58), u + 60 * w1, v + 60 * w2)); base = [dict(a='#f4f2ee', b='#dcdcdb', v='#8f959c'), dict(a='#17181c', b='#0b0c0f', v='#b98f4a'), dict(a='#f6cfc6', b='#e3aca4', v='#a8605a'), dict(a='#1c43a4', b='#0d2468', v='#7f9fe0')][int(look)]
    mar = mix(rgb(base['a']), rgb(base['b']), np.clip(.35 + .3 * cl, 0, 1)[..., None]); mar = mix(mar, rgb(base['v']), (.62 * (1 - smooth(0, .055, vein)) * np.clip(.5 + .5 * w1, 0, 1) + .18 * (1 - smooth(0, .22, vein)))[..., None])
    two = lambda a, b, k=q: mix(rgb(a), rgb(b), k); silk = np.clip(.5 + .5 * np.sin(9 * w1 + 2 * fine), 0, 1)[..., None]; milk = np.clip(.5 + .5 * np.sin(6 * w1 + 3 * w2), 0, 1)[..., None]; leaf = np.clip(.5 + .42 * band + .16 * fine, 0, 1)[..., None]
    if int(look) == 1: lap, car, tur, pink, onyx, mal = two('#2a0b57', '#5a24a4'), two('#8a1558', '#d6428f'), two('#7fd3b0', '#c4f0d8'), two('#e6d8f2', '#fbf4ff', silk), two('#1b2f86', '#2f57c4'), two('#05513a', '#2fbd86', leaf)      # amethyst, rhodolite, pale jade, lilac jade, sapphire
    if int(look) == 2: lap, car, tur, pink, yel, onyx = two('#4a0718', '#8c1530'), two('#a30f2c', '#dc3448'), two('#a9d9b4', '#d7f0d6'), two('#fffaf4', '#f6e6e2', milk), two('#f2b27c', '#ffd7a8'), two('#3a0512', '#5c0c1e')      # garnet, ruby, pale jade, pearl, peach moonstone
    if int(look) == 3: lap, car, mal, pink, yel, onyx, tur = two('#033a2e', '#0b6a50', leaf), two('#0f8e97', '#4fd0cb'), two('#1c8f6c', '#63d6a6', leaf), two('#f3efe6', '#ffffff', milk), two('#d8401c', '#ff7d4a'), two('#033a2e', '#0b6a50'), two('#e0a02c', '#ffd873'); mar = mix(mar, rgb('#e3b64e'), (.9 * smooth(1.35, 1.55, sp))[..., None])      # malachite, turquoise, jade, pearl, coral, gold amber
    c = mar
    for i, t in enumerate((lap, car, mal, mop, yel, onyx, pink, tur), 1): c = np.where((I == i)[..., None], t, c)
    save(out, 'inlay.png', c); save(out, 'inlay-gold.png', gold * 255); save(out, 'inlay-map.png', I[::2, ::2] * 20)


# ---------- 5 lightning ----------
def tesla(out, look):
    g = np.random.default_rng(12); arcs = []
    def bolt(p, q, rough, w, depth=0):
        p, q = np.array(p, float), np.array(q, float); pts = [p, q]
        for lev in range(7):
            new = [pts[0]]
            for a, b in zip(pts, pts[1:]): d = b - a; L = np.linalg.norm(d); m = (a + b) / 2 + np.array([-d[1], d[0], 0]) / (L + 1e-6) * g.normal(0, rough * L) + np.array([0, 0, g.normal(0, .3 * rough * L)]); new += [m, b]
            pts = new
        pts = np.array(pts); arcs.append((pts, w, depth, who))
        if depth < 2:
            for _ in range(5 if depth == 0 else 2):
                i = g.integers(12, len(pts) * 3 // 4); d = q - p; a = g.choice([-1, 1]) * g.uniform(.35, .8); e = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a), 0]) * g.uniform(.16, .34); bolt(pts[i], pts[i] + e, rough * 1.1, w * .42, depth + 1)
    pol = lambda a, r, z: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)), z)
    who = 'minute'; M, H = 8 * 6 + 2, 304
    if os.environ.get('KIT') == '1':
        for q in range(4): who = f'minute{q}'; bolt(pol(0, 30, 40), pol(0, 203, 20), .085, 1.5); bolt(pol(4, 30, 40), pol(0, 203, 20), .10, .8, 1); who = f'hour{q}'; bolt(pol(0, 30, 40), pol(0, 121, 16), .10, 2.6); bolt(pol(-6, 30, 40), pol(0, 121, 16), .12, 1.4, 1)
    else: bolt(pol(M, 30, 40), pol(M, 203, 20), .085, 1.5); bolt(pol(M + 4, 30, 40), pol(M, 203, 20), .10, .8, 1); who = 'hour'; bolt(pol(H, 30, 40), pol(H, 121, 16), .10, 2.6); bolt(pol(H - 6, 30, 40), pol(H, 121, 16), .12, 1.4, 1)
    np.savez(os.path.join(out, 'tesla.npz'), n=len(arcs), **{f'p{i}': a[0].astype(np.float32) for i, a in enumerate(arcs)}, w=np.array([a[1] for a in arcs]), d=np.array([a[2] for a in arcs]), who=np.array([a[3] for a in arcs]))


def sand(out, look):
    from skimage import measure
    n = 480; m = nd.gaussian_filter(words([('10', 0, 86), ('08', 0, -86)], n, 'outfit_600', 186, 20), 1.4); d = nd.gaussian_filter(sdf(np.clip(m, 0, 1)), 1.2)[None].astype(np.float32) + 2.; H = 17.; z = np.arange(-22, 23, dtype=np.float32)[:, None, None]; q = np.sqrt(np.maximum(H - np.minimum(d, H), 0) ** 2 + z ** 2) - H
    for f, iso in (('glass', 0.), ('sand', -3.4)): v, t, _, _ = measure.marching_cubes(q, iso); v = np.stack([v[:, 2] - 240 + .5, 240 - .5 - v[:, 1], v[:, 0] - 22], 1); np.savez(os.path.join(out, f + '.npz'), V=v.astype(np.float32), F=t[:, ::-1].astype(np.int32))


if __name__ == '__main__':
    name, look, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); import wow_prep2, wow_prep3, wow_prep4, wow_prep5, wow_prep6, wow_prep7, wow_prep8, wow_prep9, wow_prep_prism; (globals().get(name) or getattr(wow_prep2, name, None) or getattr(wow_prep3, name, None) or getattr(wow_prep4, name, None) or getattr(wow_prep5, name, None) or getattr(wow_prep6, name, None) or getattr(wow_prep7, name, None) or getattr(wow_prep8, name, None) or getattr(wow_prep9, name, None) or getattr(wow_prep_prism, name))(out, look); print('## prep', name, look)
