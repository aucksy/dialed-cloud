"""wow_prep7.py: shapes and prints for the second round (wow7.py). Called by wow_prep.py"""
from wow_prep import *
from wow_prep3 import grid
from wow_prep4 import cells


QK = float(os.environ.get("QK", "1"))          # half size for a quick look at home


class Print:
    """a white-on-black drawing over the whole 480 dial"""
    def __init__(s, n=2400): s.n, s.k = n, n / 480; s.im = Image.new('L', (n, n)); s.g = ImageDraw.Draw(s.im)
    def C(s, a, r): return (240 + r * math.sin(math.radians(a))) * s.k, (240 - r * math.cos(math.radians(a))) * s.k
    def ring(s, r, w, a0=0, a1=360): b = [(240 - r - w / 2) * s.k, (240 - r - w / 2) * s.k, (240 + r + w / 2) * s.k, (240 + r + w / 2) * s.k]; s.g.arc(b, a0 - 90, a1 - 90, fill=255, width=max(1, int(round(w * s.k))))
    def tick(s, a, r0, r1, w):
        A = math.radians(a); dx, dy = math.cos(A) * w / 2, -math.sin(A) * w / 2; p = lambda r, q: ((240 + r * math.sin(A) + q * dx) * s.k, (240 - r * math.cos(A) - q * dy) * s.k); s.g.polygon([p(r0, -1), p(r1, -1), p(r1, 1), p(r0, 1)], fill=255)
    def dot(s, a, r, q): x, y = s.C(a, r); q *= s.k; s.g.ellipse((x - q, y - q, x + q, y + q), fill=255)
    def put(s, t, a, r, size, font, flip=False, track=0, up=False):
        f = fontf(font, size * s.k); L = [f.getlength(c) + track * s.k for c in t]; W = int(sum(L)) + 20; H = int(size * s.k * 1.6); q = Image.new('L', (W, H)); d = ImageDraw.Draw(q); px = 10 + track * s.k / 2; b = f.getbbox('0' if t[0].isdigit() else 'H')
        for c, l in zip(t, L): d.text((px, H / 2 - (b[1] + b[3]) / 2), c, font=f, fill=255); px += l
        q = q if up else q.rotate(-a + (180 if flip else 0), expand=True, resample=Image.BICUBIC); x, y = s.C(a, r); s.im.paste(255, (int(round(x - q.width / 2)), int(round(y - q.height / 2))), q)
    def a(s): return np.asarray(s.im, np.float32) / 255
    def save(s, out, f): s.im.save(os.path.join(out, f))


def drums():
    """the rings of the combination cylinder: (left, right, what stands on it)"""
    return [(-192, -154, 'day'), (-146, -80, 1), (-72, -6, 0), (6, 72, 0), (80, 146, 8), (154, 192, 'bat')]


def cipher(out, look):
    R = 250.; k = 4; W, H = 524 * k, int(math.pi * R * k); im = Image.new('L', (W, H)); g = ImageDraw.Draw(im); step = 30.; P = lambda x, arc: ((x + 262) * k, H / 2 - arc * k); D = 'SUN MON TUE WED THU FRI SAT'.split(); arc = math.radians(step) * R
    for x0, x1, w in drums():
        for q in range(-3, 4):
            t, f, s = (D[(3 - q) % 7], 'barlow_condensed_semibold', 23) if w == 'day' else (str(84 - q), 'barlow_condensed_semibold', 27) if w == 'bat' else (str((w - q) % 10), 'jost_600', 103 if q == 0 else 90); F = fontf(f, s * k); b = F.getbbox('0' if t[0].isdigit() else 'H'); x, y = P((x0 + x1) / 2, q * arc); g.text((x - F.getlength(t) / 2, y - (b[1] + b[3]) / 2), t, font=F, fill=255)
        for q in range(-18, 19):
            if q % 5 and not isinstance(w, str): continue
            y = P(0, (q + (0 if isinstance(w, str) else 2.5)) * arc / 5)[1]; L = 5 if isinstance(w, str) else 7
            if isinstance(w, str) and q % 5 == 0: continue
            for a, b in ((x0 + 3, x0 + 3 + L), (x1 - 3 - L, x1 - 3)): g.rectangle((P(a, 0)[0], y - .5 * k, P(b, 0)[0], y + .5 * k), fill=255)
    im.save(os.path.join(out, 'ink.png')); a = np.asarray(im, np.float32) / 255; np.save(os.path.join(out, 'cut.npy'), nd.gaussian_filter(a, 1.6)[::2, ::2])


def hifi(out, look):
    p = Print(); [p.put(str(i or 12), i * 30, 143, 30, 'jost_600', up=True) for i in range(12)]
    for i in range(48): p.tick(i * 7.5, 118.5, 124 if i % 4 else 127, .8 if i % 4 else 1.8)
    p.save(out, 'ink.png')
    m = Print()
    for i in range(60): m.tick(i * 6, 172 if i % 5 else 172, 178 if i % 5 else 184, 1.0 if i % 5 else 2.2)
    for i in range(12): m.put(f'{(i * 5) or 60:02d}', i * 30, 201, 21, 'jost_600', 3 < i < 9, .6)
    m.ring(217.5, .8); ink = m.a(); n = m.n; x, y = grid(n, 240.); r = np.hypot(x, y); halo = nd.gaussian_filter(ink, 9) * 1.1 + nd.gaussian_filter(ink, 30) * 1.2
    c = rgb('#ffe9c6')[None, None] * ink[..., None] + rgb('#ff9a3c')[None, None] * (halo * .22 * (1 - ink))[..., None]; save(out, 'marks.png', c)
    # the small meter: warm paper, a scale from 0 to 100; the needle turns round a point below the middle
    n = 1400; h = 56.; x, y = grid(n, h); X, Y = x, y + 34; r = np.hypot(X, Y); a = np.degrees(np.arctan2(X, Y)); s = h * 2 / n; soft = lambda d: 1 - smooth(-s, s, d); ink = np.zeros((n, n), np.float32); red = np.zeros((n, n), np.float32)
    for i in range(21): A = -42 + i * 4.2; d = np.abs(a - A) * math.pi / 180 * r - (.85 if i % 5 == 0 else .42); t = soft(d) * soft(np.maximum(56 - r, r - (66 if i % 5 == 0 else 62))); ink = np.maximum(ink, t); red = np.maximum(red, t * (i <= 4))
    arcb = soft(np.abs(r - 56) - .55) * soft(np.abs(a) - 42); ink = np.maximum(ink, arcb); red = np.maximum(red, soft(np.abs(r - 54) - 1.6) * soft(np.abs(a + 33.6) - 8.4)); w = words([('BATTERY', 0, 5, 6)], n, 'jost_600', 9, .2, h); ink = np.maximum(ink, w); lum = .62 + .46 * np.exp(-((x / 44) ** 2 + ((y + 10) / 40) ** 2)); lum *= 1 - .45 * smooth(40, 56, np.hypot(x, y))
    c = mix(rgb('#ffe2a6')[None, None], rgb('#fff6dc')[None, None], np.clip(lum - .5, 0, 1)[..., None]) * lum[..., None]; c = mix(c, rgb('#d1281c')[None, None], red[..., None]); c = mix(c, rgb('#1c120a')[None, None], (ink * (1 - red))[..., None]); save(out, 'meter.png', c)


def suncatcher(out, look):
    """the light that the crystals throw on the plaster"""
    n = int(2400 * QK); x, y = grid(n, 240.); L = np.zeros((n, n, 3), np.float32); w1, w2 = fbm(n, 5, 71, 3), fbm(n, 2.5, 72, 3); spec = lambda t: np.stack([np.exp(-((t - .20) / .17) ** 2) + .28 * np.exp(-((t - .97) / .10) ** 2), .92 * np.exp(-((t - .45) / .165) ** 2), 1.05 * np.exp(-((t - .74) / .175) ** 2)], -1); g = np.random.default_rng(4)
    for i in range(12):
        a = i * 30; p = np.array([186 * math.sin(math.radians(a)), 186 * math.cos(math.radians(a))]); A = (128 + g.uniform(-9, 9)) if int(look) != 1 else a + 180 - 34; T = np.array([math.sin(math.radians(A)), math.cos(math.radians(A))]); N = np.array([T[1], -T[0]]); X, Y = x - p[0], y - p[1]; s = X * T[0] + Y * T[1]; q = X * N[0] + Y * N[1]; S = s + 3 * w2; w = 13 + .115 * np.maximum(s, 0); t = (q + 1.2 * w1) / (2 * w) + .5; len_ = 150 + g.uniform(-15, 20)
        f = smooth(2, 34, S) * np.exp(-np.maximum(S - 26, 0) / (len_ * .42)) * (1 - smooth(len_ * .85, len_ * 1.5, S)); stripes = 1 + .13 * np.sin(t * 34 + i) + .07 * np.sin(t * 71 + 2 * i); env = smooth(-.12, .10, t) * (1 - smooth(.92, 1.14, t)); L += spec(t) * (f * env * stripes * g.uniform(.85, 1.1))[..., None]
        c = np.exp(-(q / 2.2) ** 2) * smooth(1, 8, s) * np.exp(-np.maximum(s - 6, 0) / 16) * .5; L += c[..., None] * np.array([1., .95, .85])
    save(out, 'light.png', np.clip(L * .80, 0, 1) ** (1 / 2.2) * 255 + np.random.default_rng(1).uniform(-.5, .5, L.shape))


def nautilus(out, look):
    """a gold spiral that starts at the rim between 12 and 1 and winds to the middle; twelve rooms in the outer turn"""
    n = int(1700 * QK); h = 242.; x, y = grid(n, h); r = np.hypot(x, y) + 1e-3; a = (np.degrees(np.arctan2(x, y)) - 15) % 360; G = 1.96; RIM = 222.; q = math.log(G) / 360
    wall = lambda P: 158. * np.exp(-q * P) + (RIM + 4 - 158.) * np.exp(-(np.maximum(P, 0) / 17.) ** 1.35)          # P: degrees along the spiral from its start
    turn = np.zeros(r.shape, int); hi = np.full(r.shape, RIM, np.float32); lo = wall(a).astype(np.float32); done = r >= lo
    for t in range(1, 9): new_hi = lo; new_lo = wall(a + 360. * t).astype(np.float32); m = ~done; hi, lo, turn = np.where(m, new_hi, hi), np.where(m, new_lo, lo), np.where(m, t, turn); done |= r >= new_lo
    w = np.maximum(hi - lo, .5); t = np.clip((r - lo) / w, 0, 1); P = a + 360. * turn; K = 30.
    c = (P - 30 * (.95 * (t - .52) ** 2 - .27 * (1 - t))) / K; cell = np.floor(c); s2 = c - cell; along = np.minimum(s2, 1 - s2) * r * math.radians(K) * .93; first = P < 14; end = (c > 11.5) & (c < 12.5); along = np.where(((cell <= 0) & (s2 < .5)) | end, 99., along); cell = np.where((cell == 12), 11, cell)          # no wall before the first room: the spiral itself is that wall
    slope = np.abs(np.gradient(lo, axis=0)) + np.abs(np.gradient(lo, axis=1)); gy, gx = np.gradient(r - lo); L1 = np.abs(r - lo) / np.maximum(np.hypot(gx, gy) / (2 * h / n), .2); gy, gx = np.gradient(hi - r); L2 = np.abs(hi - r) / np.maximum(np.hypot(gx, gy) / (2 * h / n), .2); across = np.minimum(L1, L2)
    W = np.clip(.45 + .0062 * r, .55, 1.75); main = W * 1.25; dw = np.minimum(along - W * .75, across - main); inside = r < RIM; gold = (dw < 0) & inside & ~(((a < 1.6) | (a > 358.8)) & (r < RIM - 2.2) & (r > 170)); gold |= inside & (r > RIM - 2.2); dw = np.where(gold | ~inside, np.minimum(dw, 0), nd.gaussian_filter(nd.distance_transform_edt(~(gold | ~inside)), 3 * QK) * 2 * h / n); round_ = np.sqrt(np.clip(1 - (np.clip(dw + W, -9, W) / W) ** 2, 0, 1))
    big = np.minimum(w, r * math.radians(K)); k = np.clip(dw / np.maximum(big * .34, 1.), 0, 1); floor = -np.clip(big * .10, .8, 8.5) * (1 - (1 - k) ** 2.4) - 1.; z = np.where(gold, 1.6 + .55 * W, floor); z = np.where(inside, z, 2.); z = nd.gaussian_filter(z, .8)
    ids = (cell + 40).astype(int); rnd = np.random.default_rng(5).uniform(0, 1, (400, 5)); u = rnd[np.clip(ids, 0, 399)]; v_, u_ = np.mgrid[0:n, 0:n].astype(np.float32); f1, f2, f3 = fbm(n, 3, 81, 3), fbm(n, 6, 82, 3), fbm(n, 26, 83, 3)
    A = u[..., 0] * math.pi + .5 * f1; s = (x * np.cos(A) + y * np.sin(A)) / 13 * (120 / np.maximum(big, 14)) ** .5 + .85 * f2 + 9 * u[..., 1]; b1, b2 = .5 + .5 * np.sin(s * 1.7), .5 + .5 * np.sin(s * 2.9 + 2.2 * f1 + 5 * u[..., 2]); fine = .5 + .5 * np.sin(s * 8 + 1.6 * f3)
    TONE = [('#fff1e2', '#ffd3c8', '#f7b9cf', '#cdb6ee', '#a9c4f2', '#9fe0e0', '#bdeccf', '#f3efc9'), ('#24507a', '#0f7078', '#15906e', '#5a9a5a', '#8a4a96', '#a03a72', '#4a4ac0', '#1a78b0')][min(int(look), 1)]; T = np.stack([rgb(q_) for q_ in TONE]); pos = ((cell % 12) / 12 * 8 + .5 * np.where(cell == 11, 0, turn)) % 8; i0 = pos.astype(int); base = T[i0] * (1 - (pos - i0))[..., None] + T[(i0 + 1) % 8] * (pos - i0)[..., None]; oth = T[(i0 + 3) % 8]
    white = rgb('#fffaf2' if int(look) != 1 else '#c8dcd6')[None, None]; col = mix(base, white, ((.62 if int(look) != 1 else .44) * b1 ** 1.6)[..., None]); col = mix(col, oth, (.55 * b2 ** 3 * (1 - .4 * b1))[..., None]); col *= (.965 + .05 * fine * (.5 + .5 * b1) + .012 * f3)[..., None]; col *= (1 - .10 * smooth(.0, 1, 1 - k))[..., None]
    am = np.clip(.12 + .62 * b1 ** 1.3 + .30 * b2 ** 2 * b1 + .05 * fine, 0, 1) * (.42 + .58 * k ** .7); AM = np.stack([rgb(q_) for q_ in ('#5a1200', '#c04404', '#f08a14', '#ffc858', '#fff0b8')]); q4 = np.clip(am * 1.08, 0, .999) * 4; i4 = q4.astype(int); save(out, 'lit.png', AM[i4] * (1 - (q4 - i4))[..., None] + AM[i4 + 1] * (q4 - i4)[..., None])
    save(out, 'nacre.png', col); np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32)); np.save(os.path.join(out, 'gold.npy'), gold | ~inside); hour = np.where(inside & ((turn == 0) | (cell == 11)) & ~gold, cell + 1, np.where(inside & ~gold, -1, -99)).astype(np.int16)
    np.save(os.path.join(out, 'hour.npy'), hour); C = [(x[hour == i].mean(), y[hour == i].mean()) for i in range(1, 13)]; np.save(os.path.join(out, 'mid.npy'), np.array(C, np.float32)); bp = np.where(gold | ~inside, 0, .5 * b1 + .5 * fine); save(out, 'silk.png', np.repeat(bp[..., None], 3, 2) * 255)
    p = Print(); [p.tick(i * 6, 226.5, 231.5 if i % 5 else 234, .8 if i % 5 else 2.) for i in range(60)]; p.save(out, 'ink.png')


def turbine(out, look):
    p = Print()
    for i in range(12): p.put(str(i or 12), i * 30, 222, 23, 'jost_600', up=True)
    for i in range(60): i % 5 and p.tick(i * 6, 225.5, 232, 1.1)
    p.save(out, 'ink.png')


def scroll(x, y, a, R, turns, d, m=160, grow=2.2):
    """a snail line that ends at (x, y) with the direction a; R = its size, d = +1 / -1 = the way it turns"""
    t = np.linspace(0, 1, m); r = R * (1 - t) ** 1.15 + R * .06; A = turns * 2 * math.pi * t; P = np.stack([r * np.cos(A), d * r * np.sin(A)], 1); P -= P[0]; b = math.atan2(d * 1., 0.) ; c, s = math.cos(a - b), math.sin(a - b); return P @ np.array([[c, s], [-s, c]]) + (x, y)


def chateau(out, look):
    n = int(2100 * QK); h = 242.; k = n / (2 * h); x, y = grid(n, h); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)) % 360; S = 2; N = n * S; s_ = 2 * h / n; soft = lambda d: 1 - smooth(-s_, s_, d); g = np.random.default_rng(5)
    f1, f2, f3, f4 = fbm(n, 4, 91, 4), fbm(n, 22, 92, 4), fbm(n, 90, 93, 3), fbm(n, 260, 94, 2)
    # which quarter bed; the paths are a cross, 15 wide, and a ring
    q4 = np.minimum(np.abs(x), np.abs(y)); bed = np.minimum(np.minimum(q4 - 9.5, r - 53), 163 - r)                                # > 0 inside one of the four beds
    im = Image.new('L', (N, N)); G = ImageDraw.Draw(im); C = lambda p: [((u + h) * k * S, (h - v) * k * S) for u, v in p]
    def pen(P, w0, w1=None):
        w1 = w0 if w1 is None else w1
        for i, (u, v) in enumerate(P): w = (w0 + (w1 - w0) * i / (len(P) - 1)) * k * S / 2; cx, cy = (u + h) * k * S, (h - v) * k * S; G.ellipse((cx - w, cy - w, cx + w, cy + w), fill=255)
    pol = lambda A, q: (q * math.sin(math.radians(A)), q * math.cos(math.radians(A)))
    def bez(p, c1, c2, q, m=140): t = np.linspace(0, 1, m)[:, None]; p, c1, c2, q = (np.array(v, float) for v in (p, c1, c2, q)); return (1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * q
    def leaf(p, A, L, w): t = np.linspace(0, 1, 24); W = w * np.sin(np.pi * t ** .75); c, s = math.cos(A), math.sin(A); G.polygon(C([(p[0] + L * u * c - v * s, p[1] + L * u * s + v * c) for u, v in list(zip(t, W)) + list(zip(t[::-1], -W[::-1]))]), fill=255)
    for quarter in range(4):
        for m in (-1, 1):                                                                                                    # each bed is a mirror of itself round its own middle line
            f = lambda q, o: pol(45 + 90 * quarter + m * math.degrees(math.atan2(o, q)), math.hypot(q, o))                      # q: outwards on the middle line, o: to the side
            F = lambda P: np.array([f(u, v) for u, v in P]);
            def snail(q, o, A, R, tn, d, w0, w1): pen(F(scroll(q, o, A, R, tn, d)), w0, w1)
            pen(F(bez((71, 0), (84, 20), (96, 30), (113, 23))), 2.0, 3.2); snail(113, 23, -.55, 15.5, 1.55, -1, 3.2, 1.7)
            pen(F(bez((96, 22.5), (108, 44), (124, 58), (142, 53))), 2.2, 3.4); snail(142, 53, -.45, 14.5, 1.5, -1, 3.4, 1.7)
            pen(F(bez((104, 38), (102, 54), (110, 72), (122, 80))), 2.0, 2.8); snail(122, 80, .75, 8.5, 1.4, -1, 2.8, 1.5)
            pen(F(bez((127, 0), (136, 9), (143, 14), (147, 24))), 2.4, 2.8); snail(147, 24, .9, 7.5, 1.3, -1, 2.8, 1.5); pen(F(bez((74, 6), (76, 24), (82, 40), (96, 52))), 2.0, 2.8); snail(96, 52, .95, 8.5, 1.35, -1, 2.8, 1.5)
            for (q, o), A, L, w in (((80, 11), .2, 13, 2.6), ((88, 19), 1.4, 13, 2.6), ((101, 29), 1.6, 12, 2.5), ((112, 44), .1, 14, 2.6), ((117, 51), 1.8, 12, 2.6), ((131, 57), 1.3, 12, 2.5), ((106, 57), 2.3, 10, 2.2), ((111, 70), .3, 10, 2.2)): p0, p1 = f(q, o), f(q + math.cos(A), o + math.sin(A)); leaf(p0, math.atan2(p1[1] - p0[1], p1[0] - p0[0]), L, w)
        for q, L, w in ((118, 22, 5.2),): p0, p1 = pol(45 + 90 * quarter, q), pol(45 + 90 * quarter, q + 1); leaf(p0, math.atan2(p1[1] - p0[1], p1[0] - p0[0]), L, w)
    box = np.asarray(im.resize((n, n), Image.LANCZOS), np.float32) / 255; dbox = nd.distance_transform_edt(box > .5) / k
    hedge = soft(np.abs(bed - 3.0) - 2.7); rose = soft(np.abs(bed - 9.2) - 2.6); inner = bed > 12.6                                                  # box hedge, roses, then the pale ground with the scrolls
    hed2 = soft(np.abs(r - 45.5) - 2.2) * smooth(9.4, 9.9, q4)
    lawn = soft(np.maximum(178 - r, r - 219)); ha = (a + 15) % 30 - 15; am = np.radians(np.abs(ha)) * r; round_bed = np.hypot(np.radians(ha) * r, r - 198.5)                                       # twelve trees stand in round beds
    lawn *= smooth(18.5, 19., round_bed); edge2 = soft(np.abs(round_bed - 17.2) - 1.7); ha2 = a % 30 - 15; mid2 = np.hypot(np.radians(ha2) * r / 1.55, r - 198.5); rose2 = soft(mid2 - 10.) * lawn; hed3 = soft(np.abs(mid2 - 12.2) - 1.5) * lawn
    outer = smooth(224., 224.6, r)
    # leaves of the box: small lumps
    d1, d2, i_, P_ = cells(n, h, 1.5, 7, .45); lump = np.clip(1 - (d1 / 1.0) ** 2, 0, 1) ** .5; tone = np.random.default_rng(2).uniform(-1, 1, len(P_))[i_]
    e1, e2, j_, Q_ = cells(n, h, 2.35, 17, .30); bloom = np.clip(1 - (e1 / 1.36) ** 2, 0, 1) ** .5; pick = np.random.default_rng(8).uniform(0, 1, len(Q_))[j_]
    z = .10 * f3 + .10 * f4; gr = rgb('#e9d6b4')[None, None] * (1 + .035 * f1 + .05 * f3 + .045 * f4)[..., None]; c = gr
    c = mix(c, rgb('#c98a5e')[None, None] * (1 + .06 * f3 + .05 * f4)[..., None], (inner & (bed > 12.6))[..., None] * (.0 if int(look) != 1 else 1.)); lawnc = mix(rgb('#7ea444'), rgb('#9dbd62'), np.clip(.5 + .25 * f1 + .5 * np.sign(np.sin(r * .9)) * .35, 0, 1)[..., None]) * (1 + .05 * f3 + .07 * f4)[..., None]
    c = mix(c, lawnc, lawn[..., None]); z = z + lawn * (.9 + .25 * f4)
    boxg = mix(rgb('#1f4420'), rgb('#648c3e'), np.clip(.45 + .35 * lump + .16 * tone + .10 * f2, 0, 1)[..., None]); rg = [('#d61f3c', '#ff5d74', '#ffd9dc'), ('#ff7a3c', '#ffc04a', '#fff1d0')][min(int(look), 1)]; roses = np.where((pick < .52)[..., None], rgb(rg[0]), np.where((pick < .84)[..., None], rgb(rg[1]), rgb(rg[2]))) * (.72 + .40 * bloom)[..., None]; roses = np.where((bloom > .16)[..., None], roses, rgb('#2f5a26')[None, None])
    def put(m, hh, colr, dome=None): nonlocal z, c; c = mix(c, colr, m[..., None]); z = z * (1 - m) + m * hh
    put(rose, 2.0 + 1.9 * bloom, roses); put(rose2, 2.0 + 1.9 * bloom, roses)
    put(hedge, 6.2 + 1.0 * lump + .3 * f2, boxg); put(hed2, 5.2 + 1.0 * lump, boxg); put(edge2, 4.6 + .9 * lump, boxg); put(hed3, 4.2 + .9 * lump, boxg)
    far = nd.distance_transform_edt(box < .5) / k; pc = np.random.default_rng(18).uniform(0, 1, len(Q_))[j_]; fill = (inner & (bed > 14.2) & (far > 2.6)).astype(np.float32); hub_ = np.hypot(np.abs(x) - 118 * .7071, np.abs(y) - 118 * .7071); near_ = hub_ < 27
    lav = np.where((pc < .6)[..., None], rgb('#8a62c4'), np.where((pc < .9)[..., None], rgb('#b89ce6'), rgb('#efe6ff'))); sunny = np.where((pc < .5)[..., None], rgb('#ffc21e'), np.where((pc < .85)[..., None], rgb('#ffe27a'), rgb('#ffffff'))); fl = np.where(near_[..., None], sunny, lav) * (.74 + .40 * bloom)[..., None]; fl = np.where((bloom > .12)[..., None], fl, rgb('#3a6a2e')[None, None]); put(fill, 1.0 + 1.5 * bloom, fl)
    sb = smooth(.30, .70, box) * (bed > 12.2); put(sb, 2.6 + 1.6 * np.clip(dbox / 1.6, 0, 1) ** .6 + .9 * lump, boxg)
    put(outer, 9. + 1.2 * lump + .4 * f2, boxg * .92)
    # sixty clipped balls on the outer hedge = minutes; twelve cone trees = hours
    for i in range(60):
        px, py = pol(i * 6, 232.5); R = 4.6 if i % 5 else 6.4; d = np.hypot(x - px, y - py); m = soft(d - R); b = np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1)); put(m, 10 + R * 1.15 * b + .8 * lump, mix(boxg, rgb('#a8cf5a')[None, None], np.full(r.shape, .32 if i % 5 else .5, np.float32)[..., None]))
    for i in range(12):
        px, py = pol(i * 30, 198.5); big = i % 3 == 0; R = 13.4 if big else 11.6; H = 74. if big else 60.; d = np.hypot(x - px, y - py) + .12 * tone * lump; m = soft(d - R); A = np.arctan2(y - py, x - px); cone = np.clip(1 - d / R, 0, 1); gc = mix(rgb('#1f4a24'), rgb('#6da544'), np.clip(.34 + .40 * lump + .14 * tone + .10 * f2 + .15 * cone, 0, 1)[..., None]); put(m, 3 + H * cone ** .92 + 1.1 * lump, gc)
    stone = soft(np.abs(r - 33.5) - 3.4); put(stone, 5.5 + .15 * f3, rgb('#f3e9d8')[None, None] * (1 + .02 * f3 + .02 * f2)[..., None]); pool = soft(r - 30.2); put(pool, -3. + 0 * r, rgb('#2a8a98')[None, None] * np.ones((n, n, 1), np.float32))
    save(out, 'col.png', c); np.save(os.path.join(out, 'z.npy'), nd.gaussian_filter(z, .55).astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


def pave(out, look):
    """stones of many sizes, packed as close as they go"""
    n = 1200; h = 246.; k = n / (2 * h); x, y = grid(n, h); g = np.random.default_rng(11); P = [(205 * math.sin(math.radians(i * 30)), 205 * math.cos(math.radians(i * 30)), 14.5 if i % 3 == 0 else 11.5, 1) for i in range(12)]; free = 236.5 - np.hypot(x, y)
    def add(px, py, r):
        nonlocal free
        lo = lambda v: int(np.clip(v, 0, n)); R = r + 13; i0, i1, j0, j1 = lo((px + h - R) * k), lo((px + h + R) * k) + 1, lo((h - py - R) * k), lo((h - py + R) * k) + 1; s = (slice(j0, j1), slice(i0, i1)); free[s] = np.minimum(free[s], np.hypot(x[s] - px, y[s] - py) - r)
    for p in P: add(p[0], p[1], p[2] + 1.6)
    gap = .5; e = .0725; b = e * e * .625; g0 = math.radians(137.50776); k_ = 0          # a sunflower: each stone turns by the golden angle, and they grow to the rim
    while True:
        q = 15. * math.exp(b * k_); a = k_ * g0; k_ += 1; r = q * e
        if q > 226: break
        px, py = q * math.sin(a), q * math.cos(a); f_ = min(float(look_up(free, [(px + h) * k], [(h - py) * k])[0]) - gap, r)
        if f_ > r * .55: P.append((px, py, f_, 0)); add(px, py, f_)
    for r in (6.5, 5., 4., 3.2, 2.5, 1.9, 1.45):
        for _ in range(900):
            I = np.flatnonzero(free > r + gap)
            if len(I) == 0: break
            j = I[np.argmin(free.flat[I])]; px, py = float(x.flat[j]), float(y.flat[j]); P.append((px, py, r, 0)); add(px, py, r)
    P = np.array(P, np.float32); f = fbm(600, 2.2, 7, 3); w = look_up(f, (P[:, 0] + h) * 600 / (2 * h), (h - P[:, 1]) * 600 / (2 * h)); q = np.hypot(P[:, 0], P[:, 1]); t = np.clip(.02 + .98 * smooth(20, 236, q) ** 1.05 + .10 * w + .035 * g.normal(0, 1, len(P)), 0, 1); np.save(os.path.join(out, 'stones.npy'), np.c_[P, t, g.uniform(0, 360, len(P))]); print('## stones', len(P), 'cover', round(float((P[:, 2] ** 2).sum() / 236.5 ** 2), 3))


def petal(a, r, r0, r1, w, p=.62, tip=1.5):
    """how far a point is outside a petal of the window (degrees from its middle line a, radius r). A round leaf: fat outside, slim inside"""
    X = r * np.sin(np.radians(a)); Y = r * np.cos(np.radians(a)); T = np.linspace(0, 1, 160); return X, Y


def rosace(out, look):
    n = int(1700 * QK); h = 242.; k = n / (2 * h); x, y = grid(n, h); r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)) % 360; S = 2; N = n * S; pol = lambda A, q: (q * math.sin(math.radians(A)), q * math.cos(math.radians(A))); C = lambda p: [((u + h) * k * S, (h - v) * k * S) for u, v in p]
    ids = Image.new('L', (N, N)); G = ImageDraw.Draw(ids)
    def shape(A, pts, i): c, s = math.cos(math.radians(A)), math.sin(math.radians(A)); G.polygon(C([(o * c + q * s, q * c - o * s) for q, o in pts]), fill=i)
    T = np.linspace(0, 1, 200)
    def leafs(q0, q1, w, e0=.95, e1=.5): W = w * (T ** e0) * ((1 - T) ** e1); W = W / W.max() * w; return [(q0 + (q1 - q0) * t, v) for t, v in zip(T, W)] + [(q0 + (q1 - q0) * t, -v) for t, v in zip(T[::-1], W[::-1])]
    for i in range(12): shape(i * 30, leafs(70, 199, 27.5), 1 + i)
    for i in range(12): b = np.radians(np.linspace(0, 360, 60)); cx = 205.; shape(i * 30 + 15, [(cx + 13. * math.cos(t), 13. * math.sin(t)) for t in b], 21 + i)
    for i in range(12): shape(i * 30 + 15, leafs(74, 139, 8.6, .9, .9), 41 + i)
    for i in range(12): shape(i * 30, leafs(33, 62, 6.6, .8, .5), 61 + i)
    I = np.asarray(ids)[::S, ::S]; big = np.asarray(ids.resize((n, n), Image.BOX)); m = np.asarray(Image.fromarray(((np.asarray(ids) > 0) * 255).astype(np.uint8)).resize((n, n), Image.LANCZOS), np.float32) / 255
    d = nd.gaussian_filter(nd.distance_transform_edt(m < .5) - nd.distance_transform_edt(m >= .5), .8) / k                                       # + = stone, how far from the glass
    f1, f2, f3 = fbm(n, 6, 21, 4), fbm(n, 40, 22, 4), fbm(n, 200, 23, 3); DEEP = -30.
    splay = np.interp(d, [-2.2, -1.9, 2.4, 3.0], [DEEP, DEEP + 2, -7, -5.5]); roll = lambda c, w, t: t * np.sqrt(np.clip(1 - ((d - c) / w) ** 2, 0, 1)); z = np.where(d < 3.0, splay, -5.5 + 5.5 * smooth(3.0, 3.6, d)); z = z + roll(6.0, 2.1, 3.4) * (d > 3.6) - 2.2 * np.exp(-((d - 9.2) / .8) ** 2)
    ringz = lambda c, w, t: t * np.sqrt(np.clip(1 - ((r - c) / w) ** 2, 0, 1)); z = np.where(r > 224, np.maximum(z * (r < 226), 0) + ringz(231, 5.5, 5.) + 2 * smooth(235, 239, r), z); z = np.where((r > 222.6) & (r < 225.4), -3.2, z)
    hub = (r < 30); z = np.where(hub, 1.5 + ringz(26, 3.4, 4.) + 3.0 * smooth(22, 19, r), z); z = np.where((r > 63.6) & (r < 70) & (d > 3), np.maximum(z, 0) + ringz(66.8, 2.6, 3.), z)
    z += .16 * f2 * (d > 1) + .13 * f3 * (d > 1) + .25 * f1 * (d > 3); np.save(os.path.join(out, 'z.npy'), nd.gaussian_filter(z, .6).astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))
    st = mix(rgb('#f7ecd8'), rgb('#e2d0b0'), np.clip(.42 + .28 * f1 + .16 * f2, 0, 1)[..., None]) * (1 + .03 * f3 - .12 * np.exp(-((d - 9.2) / 1.2) ** 2))[..., None]; save(out, 'stone.png', st)
    # the glass: every petal is made of small panes between lead lines
    ha = (a + 15) % 30 - 15; hr = (np.floor((a + 15) / 30) % 12).astype(int); ox, oy = r * np.sin(np.radians(ha)), r * np.cos(np.radians(ha)); t = np.clip((oy - 70) / 129, 0, 1); lead = np.full(r.shape, 9., np.float32); W = 27.5 * (T ** .95) * ((1 - T) ** .5); W = W / W.max() * 27.5; half = np.interp(oy, 70 + 129 * T, W); u = ox / np.maximum(half, 1.)
    main = (I > 0) & (I <= 12); inner_ = np.hypot(ox / 11.5, (oy - 150) / 24) ; zone = np.where(inner_ < 1, 5, 0); l1 = np.abs(inner_ - 1) * 11.5; bandc = np.interp(np.abs(u), [0, 1], [0, 1]); l2 = np.abs(np.abs(u) - .62) * half; out_zone = (np.abs(u) > .62) & (inner_ >= 1); rows = (oy - 70 + 7 * np.abs(u) ** 2) / 18.5; ri = np.floor(rows).astype(int); l3 = np.abs(rows - np.round(rows)) * 18.5; l4 = np.abs(ox); zone = np.where(inner_ < 1, 40 + (oy > 150) * 2 + (ox > 0), np.where(out_zone, 1 + ri + 12 * (ox > 0), 26 + ri % 6 + 6 * (ox > 0)))
    rd = np.abs(np.hypot(r * np.sin(np.radians(a % 30 - 15)), r * np.cos(np.radians(a % 30 - 15)) - 205) - 6.2); lead = np.where((I >= 21) & (I < 40), rd, 9.) if False else np.where(main, np.minimum(np.minimum(l1, np.where(inner_ >= 1, l2, 9.)), np.where(inner_ < 1, np.minimum(l4, np.abs(oy - 150)), np.where(out_zone, l3, np.minimum(l3 + 0, l4)))), 9.)
    pal = [(('#0b3fa8', '#1273d6', '#19b3c9', '#7fe3d8'), ('#c22a4a', '#ff7a5a', '#ffb84a'), '#ffc23c')][0]; g = np.random.default_rng(3); R_ = g.uniform(0, 1, (12, 60, 4)); q = R_[hr, np.clip(zone, 0, 59)]; B = np.stack([rgb(v) for v in pal[0]]); F_ = np.stack([rgb(v) for v in pal[1]])
    lev = np.clip((oy - 70) / 129 * 2.4 + .9 * q[..., 0] - .3, 0, 2.999); i0 = lev.astype(int); c = B[i0] * (1 - (lev - i0))[..., None] + B[i0 + 1] * (lev - i0)[..., None]; heart = F_[np.clip((q[..., 1] * 3).astype(int), 0, 2)]; c = np.where(((zone >= 40) & main)[..., None], heart, c)
    hot = main & (hr == 10); warm = mix(rgb('#ff6a08'), rgb('#ffb422'), np.clip(.10 + .55 * q[..., 0] + .30 * f1 + .30 * f2, 0, 1)[..., None]); c = np.where(hot[..., None], np.where((zone >= 40)[..., None], rgb('#ffe27a'), warm), c)
    c = np.where(((I >= 21) & (I < 40))[..., None], mix(rgb('#ff5a3c'), rgb('#ffc24a'), smooth(6.5, 5.5, np.hypot(r * np.sin(np.radians(a % 30 - 15)), r * np.cos(np.radians(a % 30 - 15)) - 205))[..., None]), c); c = np.where(((I >= 41) & (I < 60))[..., None], mix(rgb('#0f8a6a'), rgb('#6fd08a'), np.clip((r - 70) / 70, 0, 1)[..., None]), c); c = np.where((I >= 61)[..., None], mix(rgb('#ff8a3c'), rgb('#ffd45a'), np.clip((r - 33) / 28, 0, 1)[..., None]), c)
    sun = np.exp(-((x + 70) ** 2 + (y - 90) ** 2) / (2 * 170 ** 2)); streak = .5 + .5 * np.sin(f1 * 5 + 2 * f2 + oy * .12); lum = (.55 + .55 * sun) * (.80 + .22 * streak + .05 * f3) * (.86 + .28 * q[..., 2]); lum = np.where(hot, .66 + .20 * (streak - .5) + .10 * f2 + .14 * q[..., 2] + .16 * np.exp(-((oy - 150) / 38.) ** 2), lum * .78); ld = 1 - smooth(.55, .95, np.where((I >= 21) & (I < 40), rd, lead)); c = c * lum[..., None] * (1 - .97 * ld)[..., None]; save(out, 'glass.png', c); save(out, 'lead.png', np.repeat(ld[..., None], 3, 2) * 255)


def plume(out, look): pass
