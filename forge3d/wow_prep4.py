"""wow_prep4.py: shapes and prints for the fourth set (wow4.py). Called by wow_prep.py"""
from wow_prep import *
from wow_prep3 import grid


def cells(n, h, step, seed, jit=.42):
    """distance to the nearest and to the second nearest dot, and which one"""
    g = np.random.default_rng(seed); q = np.arange(-h - 3 * step, h + 3 * step, step); m = len(q); a, b = np.meshgrid(q, q); P = np.stack([a.ravel(), b.ravel()], 1) + g.uniform(-jit, jit, (a.size, 2)) * step; x, y = grid(n, h); i0, j0 = np.round((x - q[0]) / step).astype(int), np.round((y - q[0]) / step).astype(int); d1, d2 = np.full((n, n), 1e9, np.float32), np.full((n, n), 1e9, np.float32); who = np.zeros((n, n), int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1): k = np.clip(j0 + dj, 0, m - 1) * m + np.clip(i0 + di, 0, m - 1); d = np.hypot(x - P[k, 0], y - P[k, 1]).astype(np.float32); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); who = np.where(near, k, who); d1 = np.where(near, d, d1)
    return d1, d2, who, P


def beach(out, look):
    n = 1500; h = 246.; x, y = grid(n, h); k = n / (2 * h); f1, f2, f3 = fbm(n, 3, 41, 4), fbm(n, 14, 42, 4), fbm(n, 110, 43, 3); g = np.random.default_rng(9)
    im = Image.new('L', (n, n)); d = ImageDraw.Draw(im); F = fontf('outfit_600', 158 * k)
    for t, yy in (('10', 100), ('08', -42)):
        L = [F.getlength(c) + 16 * k for c in t]; px = h * k - (sum(L) - 16 * k) / 2; b = F.getbbox('0')
        for c, w in zip(t, L): d.text((px, (h - yy) * k - (b[1] + b[3]) / 2), c, font=F, fill=255); px += w
    v, u = np.mgrid[0:n, 0:n].astype(np.float32); m = look_up(np.asarray(im, np.float32) / 255, u + 7 * f2 + 9 * f1, v + 7 * fbm(n, 14, 44, 3)); D = nd.gaussian_filter(sdf(m) / k, 2.); groove = -10.5 * smooth(-1.5, 7.5, D + .9 * f2); lip = 3.6 * np.exp(-((D + 4.2) / 3.4) ** 2) * (1 + .5 * f2); crumb = np.maximum(fbm(n, 60, 45, 2) - .75, 0) * 3.4 * np.exp(-((D + 7) / 6) ** 2)
    front = -128 + 15 * np.sin(x / 62 + .6) + 9 * np.sin(x / 27 + 2) + 8 * f1; wet = y - front; sea = smooth(0, 3, -wet)
    sand = 2.2 * f1 + .55 * f2 + .20 * f3; z = sand + (groove + lip + crumb) * (1 - sea)
    F1, F2, _, _ = cells(n, h, 15, 3); G1, G2, _, _ = cells(n, h, 6.5, 4); wx, wy = u + 9 * f2 + 5 * fbm(n, 34, 47, 2), v + 9 * fbm(n, 14, 48, 4) + 5 * fbm(n, 34, 49, 2); E1, E2 = (nd.gaussian_filter(look_up(q, wx, wy), s_) for q, s_ in ((F2 - F1, 2.2), (G2 - G1, 1.2))); dep = np.maximum(-wet, 0); w = 5.2 * np.exp(-dep / 26) + .15; lace = np.maximum(1 - smooth(w * .45, w * 1.25, E1 - .5 + .5 * f2), .8 * (1 - smooth(w * .2, w * .55, E2 - .3)) * np.exp(-dep / 38)); lace *= np.exp(-dep / 88) * (.75 + .4 * smooth(-.3, .5, f1)); roll = np.exp(-((dep - 5.5) / 5.5) ** 2) * (dep > 0); foam = np.clip(np.maximum(lace, roll * (1 + .4 * f2)), 0, 1) * sea; foam = nd.gaussian_filter(foam, .8)
    swell = 1.1 * np.sin((y * .8 + x * .3) / 11 + 2 * f1) + .5 * fbm(n, 30, 46, 3); z = z * (1 - sea) + sea * (3.0 + .5 * swell + 2.6 * foam * (1 + .25 * f2) - .012 * dep)
    S, W, T0, T1 = [('#f1d8b2', '#b98d5f', '#7fd9cf', '#0f8fa8'), ('#f3c9bd', '#b57868', '#9fe0dc', '#2a7fb8'), ('#3a3b40', '#1b1c20', '#5fb0b8', '#0a4a66'), ('#fbf4e6', '#cbb796', '#8fe8da', '#19a6c0')][int(look)]; damp = np.exp(-np.maximum(wet, 0) / 30) * (wet > 0)
    c = mix(rgb(S)[None, None], rgb(W)[None, None], np.clip(damp * .95 + .10 * smooth(0, 6, D) + .06 * f1, 0, 1)[..., None]) * (1 + .05 * f3 + .03 * f2)[..., None]; q = np.clip(dep / 112, 0, 1)[..., None]; seac = mix(mix(rgb(W)[None, None], rgb(T0)[None, None], np.clip(.35 + dep / 22, 0, 1)[..., None]), rgb(T1)[None, None], q); c = mix(c, seac, sea[..., None]); c = mix(c, rgb('#ffffff')[None, None], np.clip(foam * 1.05, 0, 1)[..., None])
    save(out, 'col.png', c); save(out, 'rough.png', np.repeat(np.clip(.92 - .50 * damp - .86 * sea + .5 * foam, .05, 1)[..., None], 3, 2) * 255); np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


def aloft(out, look):
    n = 1600; h = 300.; x, y = grid(n, h); f1, f2 = fbm(n, 3, 51, 4), fbm(n, 9, 52, 4); d1, d2, i, P = cells(n, h, 44, 6, .36); g = np.random.default_rng(2); v, u = np.mgrid[0:n, 0:n].astype(np.float32)
    pal = np.stack([rgb(c) for c in ('#4f7a3a', '#6f9a44', '#9ab552', '#d9c25a', '#c79a4a', '#3f6a3f', '#86a85a', '#e2d08a')]); q = g.integers(0, 8, len(P)); c = pal[q[i]]; ang = g.uniform(0, 3.14, len(P))[i]; c = c * (1 + .07 * np.sin((x * np.cos(ang) + y * np.sin(ang)) * 1.5) + .05 * f2)[..., None]; hedge = 1 - smooth(1.2, 2.6, d2 - d1); c = mix(c, rgb('#26452a')[None, None], (hedge * .8)[..., None])
    wood = smooth(.35, .55, f1 + .25 * f2); tree, _, _, _ = cells(n, h, 5.2, 7); c = mix(c, mix(rgb('#1f4a2c')[None, None], rgb('#4f8a44')[None, None], np.clip(1 - tree / 3.2, 0, 1)[..., None]), wood[..., None])
    riv = np.abs(y * .9 - x * .35 - 60 * np.sin(x / 95) - 14 * f1 + 30); c = mix(c, rgb('#d8c9a0')[None, None], (1 - smooth(11, 13.5, riv))[..., None]); c = mix(c, rgb('#9fd4e8')[None, None], (1 - smooth(9, 10.5, riv))[..., None])
    mist = np.clip(.30 + .40 * fbm(n, 2.4, 53, 5), 0, .92); c = mix(c, rgb(['#fff1e2', '#ffe2ea', '#dfeaff', '#fff1e2'][int(look)])[None, None], (.18 + .82 * smooth(.25, .95, mist))[..., None] * .86); save(out, 'land.png', nd.gaussian_filter(c, (1.6, 1.6, 0)))


def pond(out, look):
    n = 1500; h = 246.; x, y = grid(n, h); R = 132.; r = np.hypot(x, y) + 1e-3; a = np.arctan2(x, y); z = .16 * fbm(n, 7, 61, 3)
    for A, k, L in ((48, 1.15, 150), (9, .42, 34), (-7, .42, 34), (-23, .42, 34), (-39, .42, 40)):
        s = ((math.radians(A) - a + math.pi) % (2 * math.pi) - math.pi) * R + 10 * k; l = np.abs(r - R); b = s > 0; w = 3.2 * k + .085 * np.maximum(s, 0); arm = np.exp(-((l - .36 * np.maximum(s, 0) - 5 * k) / w) ** 2) * np.cos((s * .55 + l * .83) * .62 / k ** .4); mid = np.exp(-(l / (3 + .30 * np.maximum(s, 0))) ** 2) * np.cos(s * .52 / k ** .5) * .55; z += b * smooth(0, 14 * k, s) * np.exp(-np.maximum(s, 0) / L) * (arm + mid) * (.72 if k > 1 else .42) * k * smooth(30, 78, r)
        d = np.hypot(x - R * math.sin(math.radians(A)), y - R * math.cos(math.radians(A))); z += .5 * k * np.exp(-d / (26 * k)) * np.cos(d * .7 / k ** .5)
    np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32))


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
