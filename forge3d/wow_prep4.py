"""wow_prep4.py: shapes and prints for the fourth set (wow4.py). Called by wow_prep.py"""
from wow_prep import *
from wow_prep3 import grid


def cells(n, h, step, seed, jit=.42):
    """distance to the nearest and to the second nearest dot, and which one"""
    g = np.random.default_rng(seed); q = np.arange(-h - 3 * step, h + 3 * step, step); m = len(q); a, b = np.meshgrid(q, q); P = np.stack([a.ravel(), b.ravel()], 1) + g.uniform(-jit, jit, (a.size, 2)) * step; x, y = grid(n, h); i0, j0 = np.round((x - q[0]) / step).astype(int), np.round((y - q[0]) / step).astype(int); d1, d2 = np.full((n, n), 1e9, np.float32), np.full((n, n), 1e9, np.float32); who = np.zeros((n, n), int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1): k = np.clip(j0 + dj, 0, m - 1) * m + np.clip(i0 + di, 0, m - 1); d = np.hypot(x - P[k, 0], y - P[k, 1]).astype(np.float32); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, k, who); d1 = np.where(near, d, d1)
    return d1, d2, who, P


def lacework(n, h, dep, seed=3):
    """foam of the sea: white, with round holes; small ones at the edge of the water, large ones far out"""
    g = np.random.default_rng(seed); k = n / (2 * h); im = Image.new('L', (n, n), 255); d = ImageDraw.Draw(im); X, Y, R = np.zeros(9000), np.zeros(9000), np.zeros(9000); m = 0; top = h - np.argmax((dep > 1).any(1)) / k; lo, hi = (-h, -70) if top < -60 else (top - 200, top)
    for q in range(32000):
        x, y = g.uniform(-h, h), g.uniform(lo, hi); e = dep[min(n - 1, int((h - y) * k)), min(n - 1, int((x + h) * k))]
        if e <= 1: continue
        big = 1.1 + e / 9; r_ = big * float(np.exp(g.normal(0, .55))); r_ = min(r_, 13)
        if q > 9000: r_ *= .6
        if m and (np.hypot(X[:m] - x, Y[:m] - y) < R[:m] + r_ + .25 + .75 * math.exp(-e / 16)).any(): continue
        X[m], Y[m], R[m] = x, y, r_; m += 1
        if m == 9000: break
    for x, y, r_ in zip(X[:m], Y[:m], R[:m]): a, b = (x + h) * k, (h - y) * k; t = r_ * k; d.ellipse((a - t, b - t * .86, a + t, b + t * .86), fill=0)
    return np.asarray(im, np.float32) / 255


def beach(out, look):
    n = 1500; h = 246.; x, y = grid(n, h); k = n / (2 * h); f1, f2, f3 = fbm(n, 3, 41, 4), fbm(n, 14, 42, 4), fbm(n, 110, 43, 3); g = np.random.default_rng(9)
    im = words([(t, x_, y_ + (29 if SHEET else 0)) for t, x_, y_ in sheet('beach', [('10', 0, 100), ('08', 0, -42)])], n, 'outfit_600', 158, 16, h)
    v, u = np.mgrid[0:n, 0:n].astype(np.float32); m = look_up(im, u + 3.5 * f2 + 6 * f1, v + 3.5 * fbm(n, 14, 44, 3)); D = nd.gaussian_filter(sdf(m) / k, 2.); groove = -10.5 * smooth(-1.5, 7.5, D + .9 * f2); lip = 3.6 * np.exp(-((D + 4.2) / 3.4) ** 2) * (1 + .5 * f2); crumb = np.maximum(fbm(n, 60, 45, 2) - .75, 0) * 3.4 * np.exp(-((D + 7) / 6) ** 2)
    front = (-128 if not SHEET else 176 if SHEET == 'sea' else -420) + 15 * np.sin(x / 62 + .6) + 9 * np.sin(x / 27 + 2) + 8 * f1; wet = y - front; sea = smooth(0, 3, -wet)
    grain_ = nd.gaussian_filter(np.random.default_rng(12).normal(0, 1, (n, n)).astype(np.float32), 1.1) * 3
    sand = 2.0 * f1 + .30 * f2 + .16 * f3 + .10 * grain_; z = sand + (groove + lip + crumb) * (1 - sea)
    dep = np.maximum(-wet, 0); wx, wy = u + 5 * f2 + 2.5 * fbm(n, 34, 47, 2), v + 5 * fbm(n, 14, 48, 4) + 2.5 * fbm(n, 34, 49, 2); lace = nd.gaussian_filter(look_up(lacework(n, h, dep), wx, wy), 1.); lace = smooth(.28, .72, lace) * np.clip(np.exp(-dep / 46) * (1.05 + .5 * f1), 0, 1); second = np.exp(-((dep - 52 - 9 * f1) / 7) ** 2) * smooth(.30, .6, nd.gaussian_filter(look_up(lacework(n, h, dep, 8), wx, wy), .8)); roll = np.exp(-((dep - 4.) / 4.) ** 2) * (dep > 0); foam = np.clip(np.maximum(np.maximum(lace, .8 * second), roll * (1 + .4 * f2)), 0, 1) * sea; foam = nd.gaussian_filter(foam, .6); grain = np.random.default_rng(11).normal(0, 1, (n, n)).astype(np.float32); grain = nd.gaussian_filter(grain, .8) * 2.6
    swell = 1.1 * np.sin((y * .8 + x * .3) / 11 + 2 * f1) + .5 * fbm(n, 30, 46, 3); z = z * (1 - sea) + sea * (3.0 + .5 * swell + 2.6 * foam * (1 + .25 * f2) - .012 * dep)
    S, W, T0, T1 = [('#f1d8b2', '#b98d5f', '#7fd9cf', '#0f8fa8'), ('#f3c9bd', '#b57868', '#9fe0dc', '#2a7fb8'), ('#33353d', '#15161a', '#3fb8c8', '#06364e'), ('#fbf4e6', '#cbb796', '#8fe8da', '#19a6c0')][int(look)]; damp = np.exp(-np.maximum(wet, 0) / 30) * (wet > 0)
    c = mix(rgb(S)[None, None], rgb(W)[None, None], np.clip(damp * .95 + .10 * smooth(0, 6, D) + .06 * f1, 0, 1)[..., None]) * (1 + .042 * grain + .03 * f3 + .015 * f2)[..., None]; q = np.clip(dep / 112, 0, 1)[..., None]; seac = mix(mix(rgb(W)[None, None], rgb(T0)[None, None], np.clip(.35 + dep / 22, 0, 1)[..., None]), rgb(T1)[None, None], q); c = mix(c, seac, sea[..., None]); c = mix(c, rgb('#ffffff')[None, None], np.clip(foam * 1.05, 0, 1)[..., None])
    lum = np.clip(smooth(2.5, 9., D) * (.80 + .35 * f2 + .12 * f3), 0, 1.2) * (1 - sea) + .30 * foam * sea; save(out, 'glow.png', lum[..., None] * np.array([20, 214, 255.]))      # the night beach: the sea light stays in the figures
    save(out, 'col.png', c); save(out, 'rough.png', np.repeat(np.clip(.92 - .50 * damp - .86 * sea + .5 * foam, .05, 1)[..., None], 3, 2) * 255); np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


# the four seasons of Aloft: fields (eleven colours and how often), rows of the plough (how deep), hedge, lane, wood below, trees (dark, light, a second light), river bank, river, haze
SEASON = [dict(pal='#6d8a45 #7f9b4e #a7ae5e #cfbf74 #c2a464 #557a42 #93a85e #d9cc92 #8a7a50 #b6bf78 #e0c84a', p=[.13, .12, .11, .12, .09, .13, .11, .07, .05, .05, .02], row=(.03, .13), hedge='#3a5230', lane='#d9ceb2', wood='#33472c', tree=('#35582f', '#8fae5a', '#8fae5a'), bank='#5d7a48', river='#7fb4c4', haze='#fff1e2'),
          dict(pal='#e8304a #ff6fae #ffd030 #7c45c4 #ff7d2e #6f9e48 #f8dfe8 #cf2380 #86b053 #5f8f45 #ff9cc4', p=[.13, .12, .13, .10, .09, .10, .06, .08, .07, .06, .06], row=(.10, .22), leaf='#4f8a3c', hedge='#3c6a34', lane='#e6dcc4', wood='#2f5a34', tree=('#2f6a35', '#9ccc5a', '#ffc4dc'), bank='#6a9a4c', river='#5fb4dc', haze='#ffeef6'),
          dict(pal='#c98834 #dca63e #b4602a #e6bd5a #8a5632 #a5422a #cfa257 #97773a #85884a #edcf80 #b8382a', p=[.12, .13, .12, .12, .08, .10, .10, .06, .07, .06, .04], row=(.06, .18), hedge='#6a3a1e', lane='#ead7b0', wood='#5a2c18', tree=('#8a2f14', '#f29a2c', '#e2502a'), bank='#8a6a34', river='#4f9aa8', haze='#ffe6c4'),
          dict(pal='#eef4fa #dde8f3 #fdf3ea #cbd9e8 #e6eef6 #d3e0ec #bccbdb #fbe6da #b4c2cc #e9f0f5 #a8b4a4', p=[.15, .13, .15, .09, .13, .11, .06, .09, .03, .05, .01], row=(.02, .09), hedge='#4c5f66', lane='#b9b3ac', wood='#23413f', tree=('#1c3f40', '#eef6fb', '#7fa8a4'), bank='#c4d4e2', river='#5f9fc4', haze='#f2f7ff')]


def aloft(out, look):
    """farm land from the sky: fields that were cut and cut again, rows of the plough, hedges with trees, lanes, a river, a few red roofs"""
    n = 1600; h = 300.; x, y = grid(n, h); f1, f2 = fbm(n, 3, 51, 4), fbm(n, 9, 52, 4); g = np.random.default_rng(6); t = math.radians(23); X, Y = x * math.cos(t) + y * math.sin(t) + 9 * f1, -x * math.sin(t) + y * math.cos(t) + 9 * fbm(n, 3, 57, 3); who = np.zeros((n, n), np.int32); edge = np.full((n, n), 99., np.float32); lane = np.full((n, n), 99., np.float32); boxes = []
    def cut(a, b, c, d, deep):
        w, q = b - a, d - c
        if (max(w, q) < 74 and g.random() < .75) or max(w, q) < 46 or deep > 7: boxes.append((a, b, c, d)); return
        m = g.uniform(.34, .66); s_ = g.normal(0, .05)
        if w > q: cut(a, a + w * m, c, d, deep + 1); cut(a + w * m, b, c, d, deep + 1)
        else: cut(a, b, c, c + q * m, deep + 1); cut(a, b, c + q * m, d, deep + 1)
        if deep in (1, 2): P = (X - a - w * m) if w > q else (Y - c - q * m); I = ((Y > c) & (Y < d)) if w > q else ((X > a) & (X < b)); lane[I] = np.minimum(lane[I], np.abs(P[I]))
    cut(-460., 460., -460., 460., 0)
    for i_, (a, b, c, d) in enumerate(boxes): I = (X >= a) & (X < b) & (Y >= c) & (Y < d); who[I] = i_; edge[I] = np.minimum(np.minimum(X[I] - a, b - X[I]), np.minimum(Y[I] - c, d - Y[I]))
    E = SEASON[int(look)]; pal = np.stack([rgb(q) for q in E['pal'].split()]); m = len(boxes); q = g.choice(11, m, p=np.array(E['p']) / sum(E['p'])); c = pal[q[who]]; turn = g.integers(0, 2, m)[who]; S = np.where(turn, X, Y); O = np.where(turn, Y, X); step = g.choice([2.2, 2.8, 3.6], m)[who]; deepr = g.uniform(*E['row'], m)[who]; tram = 1 - smooth(.35, .8, np.abs((S / 15.) % 1 - .5) * 15 - 0) if False else np.exp(-((((S + 4) % 17.) - 8.5) / .55) ** 2) * (g.random(m)[who] < .5)
    c = c * (1 + deepr * np.sin(S / step * 6.283) + .06 * f2 + .05 * fbm(n, 40, 58, 3) - .10 * tram)[..., None]; g2 = np.random.default_rng(3); c = mix(c, rgb(E['leaf'])[None, None], (np.clip(-np.sin(S / step * 6.283) * 1.4 - .1, 0, 1) * .55)[..., None]) if 'leaf' in E else c
    hed = np.clip(1 - np.abs(edge - .2) / 1.5, 0, 1) * (g.random(m)[who] < .8); c = mix(c, rgb(E['hedge'])[None, None], (hed * .85)[..., None]); la = 1 - smooth(1.4, 2.2, lane); c = mix(c, rgb(E['lane'])[None, None], la[..., None])
    d1, _, i_, P = cells(n, h, 6.4, 7); big = np.random.default_rng(8).uniform(.5, 1., len(P))[i_] * 3.5; along = (edge < 3.2) & (f2 > -.05) & (lane > 3); wood = f1 + .22 * f2 > .62; tr = np.clip(1 - d1 / big, 0, 1) * (along | wood); sh, _, _, _ = cells(n, h, 6.4, 7); k = n / (2 * h); shade = nd.shift(nd.gaussian_filter((tr > .05).astype(np.float32), 1.2), (2.4 * k, 3.6 * k), order=1, mode='nearest'); c = mix(c, rgb(E['wood'])[None, None], (wood * .9)[..., None]); c = c * (1 - .5 * shade)[..., None]; lx, ly = np.gradient(nd.gaussian_filter(tr, 1.5)); two = (np.random.default_rng(9).random(len(P))[i_] < .30)[..., None]; c = mix(c, mix(rgb(E['tree'][0])[None, None], np.where(two, rgb(E['tree'][2])[None, None], rgb(E['tree'][1])[None, None]), np.clip(.38 + 4. * ly + 4. * lx, 0, 1)[..., None]), smooth(.05, .2, tr)[..., None])
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); dr = ImageDraw.Draw(im); [(lambda a_, b_, w_, l_, A_: [dr.polygon([((a_ + h + ox + (p_ * math.cos(A_) - q_ * math.sin(A_))) * k, (h - b_ + oy + (p_ * math.sin(A_) + q_ * math.cos(A_))) * k) for p_, q_ in ((-l_, -w_), (l_, -w_), (l_, w_), (-l_, w_))], fill=col_) for ox, oy, col_ in ((2.2, 1.4, (50, 60, 40)), (0, 0, (176, 74, 52)))] + [dr.polygon([((a_ + h + (p_ * math.cos(A_) - q_ * math.sin(A_))) * k, (h - b_ + (p_ * math.sin(A_) + q_ * math.cos(A_))) * k) for p_, q_ in ((-l_, -w_), (l_, -w_), (l_, 0), (-l_, 0))], fill=(206, 104, 76))])(*q_) for q_ in ((-176, 96, 2.6, 5, .4), (-164, 88, 2.2, 3.6, 1.97), (-186, 84, 2.2, 4, .4), (150, -168, 2.8, 5.4, -.4), (163, -160, 2.2, 3.6, 1.17), (60, 206, 2.4, 4.6, .4), (-70, -205, 2.4, 4.6, .4), (214, 96, 2.4, 4.4, .4))]; c = np.asarray(im, np.float32)
    riv = np.abs(y * .9 - x * .35 - 60 * np.sin(x / 95) - 14 * f1 + 30); c = mix(c, rgb(E['bank'])[None, None], (1 - smooth(10.5, 14, riv + 2.2 * f2))[..., None]); c = mix(c, rgb(E['river'])[None, None], (1 - smooth(8.6, 9.8, riv))[..., None])
    mist = np.clip(.22 + .40 * fbm(n, 2.4, 53, 5), 0, .92); c = mix(c, rgb(E['haze'])[None, None], (.18 + .82 * smooth(.25, .95, mist))[..., None] * .86); save(out, 'land.png', nd.gaussian_filter(c, (1.1, 1.1, 0)))


def pond(out, look):
    n = 1500; h = 246.; x, y = grid(n, h); R = 132.; r = np.hypot(x, y) + 1e-3; a = np.arctan2(x, y); z = .16 * fbm(n, 7, 61, 3); np.save(os.path.join(out, 'calm.npy'), z.astype(np.float32)); O = 48 if os.environ.get('KIT') == '1' else 0
    for A, k, L in ((48, 1.15, 150), (9, .42, 34), (-7, .42, 34), (-23, .42, 34), (-39, .42, 40)):
        A -= O
        s = ((math.radians(A) - a + math.pi) % (2 * math.pi) - math.pi) * R + 10 * k; l = np.abs(r - R); b = s > 0; w = 3.2 * k + .085 * np.maximum(s, 0); arm = np.exp(-((l - .36 * np.maximum(s, 0) - 5 * k) / w) ** 2) * np.cos((s * .55 + l * .83) * .62 / k ** .4); mid = np.exp(-(l / (3 + .30 * np.maximum(s, 0))) ** 2) * np.cos(s * .52 / k ** .5) * .55; z += b * smooth(0, 14 * k, s) * np.exp(-np.maximum(s, 0) / L) * (arm + mid) * (.72 if k > 1 else .42) * k * smooth(30, 78, r)
        d = np.hypot(x - R * math.sin(math.radians(A)), y - R * math.cos(math.radians(A))); z += .5 * k * np.exp(-d / (26 * k)) * np.cos(d * .7 / k ** .5)
    np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))
    # two koi swim round one another below the glass of the water
    from koi import koi
    W, P1, P2 = [((7, 68, 61), (240, 84, 30), (28, 26, 32)), ((10, 24, 56), (255, 176, 40), (20, 30, 70)), ((26, 15, 36), (255, 120, 40), (240, 60, 90)), ((11, 58, 74), (238, 70, 60), (24, 26, 34))][int(look)]
    k = n / 480; base = np.zeros((n, n, 3), np.float32) + W; H_ = int(148 * k)
    for i, (A, seed) in enumerate(((20, 4), (200, 21))):
        q = Image.fromarray(koi(bend=1.5, seed=seed, patch=P1, spot=P2)); q.save(os.path.join(out, f'koi{i}.png')); q = q.resize((int(H_ * q.width / q.height), H_), Image.LANCZOS).rotate(-(A + 90), Image.BICUBIC, expand=True)
        if os.environ.get('KIT') == '1': continue
        cx, cy = (240 + 47 * math.sin(math.radians(A))) * k, (240 + 123 - 47 * math.cos(math.radians(A))) * k; L = Image.new('RGBA', (n, n)); L.paste(q, (int(cx - q.width / 2), int(cy - q.height / 2))); a = np.asarray(L, np.float32); sh = nd.gaussian_filter(np.roll(a[..., 3], (int(9 * k), int(5 * k)), (0, 1)) / 255, 3.4 * k); base *= 1 - .45 * sh[..., None]
        m = a[..., 3:] / 255 * .97; base = base * (1 - m) + (a[..., :3] * .80 + np.array(W) * .20) * m
    gy, gx = np.gradient(z); v, u = np.mgrid[0:n, 0:n].astype(np.float32); base = np.stack([nd.map_coordinates(base[..., c], [v + gy * 26, u + gx * 26], order=1, mode='nearest') for c in range(3)], -1)
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(os.path.join(out, 'under.png'))


def flip(out, look):
    n = 960; m = nd.gaussian_filter(words([('10', 0, 82), ('08', 0, -82)], n, 'outfit_600', 196, 10), 2.); f = fbm(n, 2.2, 5, 2); P = []; dx, dy = 15.2, 9.6
    for j in range(28, -29, -1):
        for i in range(-17, 18):
            x, y = (i + (j % 2) / 2) * dx, j * dy
            if math.hypot(x, y) < 250: a, w = (look_up(q, [(x + 240) * n / 480], [(240 - y) * n / 480])[0] for q in (m, f)); P.append((x, y, a > .5, a, w))
    np.save(os.path.join(out, 'flip.npy'), np.array(P, np.float32))


def astro(out, look):
    from wow_prep2 import orrery; orrery(out, look); n = 2400; k = n / 480; im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); C = lambda a, r: ((240 + r * math.sin(math.radians(a))) * k, (240 - r * math.cos(math.radians(a))) * k)
    for i in range(12):
        for t, r, s in ((str(i or 12), 98, 19), (f'{(i * 5) or 60:02d}', 217, 13)):
            f = fontf('bodonimoda_600', s * k); W = int(f.getlength(t)) + 20; H = int(s * k * 1.6); q = Image.new('L', (W, H)); b = f.getbbox('0'); ImageDraw.Draw(q).text((10, H / 2 - (b[1] + b[3]) / 2), t, font=f, fill=255); q = q.rotate(-i * 30 + (180 if 3 < i < 9 else 0), expand=True, resample=Image.BICUBIC); x, y = C(i * 30, r); im.paste(255, (int(x - q.width / 2), int(y - q.height / 2)), q)
    for i in range(60):
        if i % 5: g.line([C(i * 6, 212), C(i * 6, 221)], fill=255, width=int(1. * k)); g.line([C(i * 6, 95), C(i * 6, 101)], fill=255, width=int(.8 * k))
    for r in (207, 226, 86, 110): g.ellipse([(240 - r) * k, (240 - r) * k, (240 + r) * k, (240 + r) * k], outline=255, width=int(.9 * k))
    im.save(os.path.join(out, 'ink.png'))
