"""wow_prep3.py: shapes and prints for the third set (wow3.py). Called by wow_prep.py"""
from wow_prep import *


def grid(n, half): q = np.linspace(-half, half, n, dtype=np.float32); return np.meshgrid(q, q[::-1])          # x, y (y up, row 0 = top)
def blur_to(a, n): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((n, n), Image.BICUBIC))


def caravan(out, look):
    n = 1500; h = 262.; x, y = grid(n, h); w1, w2 = fbm(n, 2.6, 31, 3), fbm(n, 2.6, 32, 3)
    u = (x * .62 + y * .78) / 118 + .62 * w1; f = u - np.floor(u); dune = np.where(f < .68, f / .68, (1 - f) / .32); dune = nd.gaussian_filter(dune, 5) * (15 + 5 * w2) + 6 * fbm(n, 2.2, 33, 3)
    k = n / (2 * h); m = Image.new('L', (n, n)); g = ImageDraw.Draw(m); F = fontf('outfit_600', 176 * k)
    for t, yy in (('10', 84), ('08', -84)):
        L = [F.getlength(c) + 12 * k for c in t]; px = (h * k) - (sum(L) - 12 * k) / 2; b = F.getbbox('0')
        for c, q in zip(t, L): g.text((px, (h - yy) * k - (b[1] + b[3]) / 2), c, font=F, fill=255); px += q
    m = nd.gaussian_filter(np.asarray(m, np.float32) / 255, 1.5); drift = nd.gaussian_filter(m, 16); top = smooth(.22, .78, m)
    dune = dune * (1 - .72 * np.clip(nd.gaussian_filter(m, 26) * 1.7, 0, 1)); rip = np.sin((x * .30 + y * .95) / 6.0 * 6.283 + 2.6 * w1 + 1.3 * fbm(n, 9, 34, 3)); rip = np.where(rip > 0, rip ** 1.2 if False else np.abs(rip) ** 1.2, -np.abs(rip) ** .8)
    z = dune + .62 * rip * (1 - .75 * top) + 2.6 * drift + 8.2 * top + .10 * fbm(n, 90, 35, 3) + .5 * top * fbm(n, 26, 36, 3)
    np.save(os.path.join(out, 'z.npy'), z.astype(np.float32)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32)); save(out, 'top.png', np.repeat(top[..., None], 3, 2) * 255)


def shell(out, look):
    n = 1500; h = 242.; x, y = grid(n, h); x0, y0 = 37., -51.; X, Y = x - x0, y - y0; r = np.hypot(X, Y) + 1e-3; a = np.arctan2(X, Y); K = 2 * math.pi; G = 2.95; q = math.log(G) / K; R0 = 250. / G
    A0 = (a - math.radians(15)) % K; W = np.floor((np.log(R0 / r) / q + A0) / K) + 1; P = A0 - K * W; lo = R0 * np.exp(q * P); hi = lo * G; bad = lo > r; P = np.where(bad, P - K, P); lo = np.where(bad, lo / G, lo); hi = lo * G; t = np.clip((r - lo) / (hi - lo), 0, 1); w = hi - lo          # P: the way along the shell, 0 = the mouth. The room of hour h looks to h on the clock
    c = (P + 1.15 * (t - .5) ** 2 - .30 * t + .02) / (K / 12); cell = np.floor(c); s2 = c - cell; along = np.minimum(s2, 1 - s2) * r * (K / 12) * .94; across = np.minimum(t, 1 - t) * w
    wall = np.clip(1.1 + .014 * w, 1.0, 3.2); e = np.minimum(along - wall * .55, across - wall); R = w * .36; k = np.clip(e / R, 0, 1); deep = -np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1)) * R * .95
    inside = (cell < 0) & (P <= .35) & (r > 1.2); edge = ~inside & (P > 0) & (r - lo < 3.6 * np.clip((K - P) * 2.5, 0, 1) * np.clip(P * 4, 0, 1)); z = np.where(inside, np.where(e < 0, 0., deep), np.where(edge, 0., -60.)); d = np.hypot(x, y)[z > -1].max(); print('## the shell reaches', round(float(d)))
    ci = np.where(inside & (e > .4), cell, -99); np.save(os.path.join(out, 'z.npy'), nd.gaussian_filter(z, .7).astype(np.float32)); np.save(os.path.join(out, 'cell.npy'), ci.astype(np.int16)); np.save(os.path.join(out, 'half.npy'), np.array([h], np.float32)); np.save(os.path.join(out, 'mask.npy'), inside | edge)
    f = fbm(n, 5, 8, 4); band = np.sin(P * 9 + 2.2 * t * 6.28 + 1.4 * f) * .5 + .5; b2 = np.sin(P * 4 - 3 * t * 3.14 + 2 * f + 1) * .5 + .5
    col = mix(rgb('#f6ece4')[None, None], rgb('#f3b9c6')[None, None], band[..., None] * .75); col = mix(col, rgb('#9fdccf'), (b2 ** 2 * .7)[..., None]); col = mix(col, rgb('#c3b4f0'), ((1 - band) ** 3 * .5)[..., None]); save(out, 'nacre.png', col)
    save(out, 'chk.png', np.repeat((((np.clip(z, -60, 0) + 60) * 4.2) * (np.hypot(x, y) < 240) + 40 * (ci == -3))[..., None], 3, 2))


def lens(out, look): pass


def radio(out, look):
    n = 2400; k = n / 480; im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); red = Image.new('L', (n, n)); C = lambda a, r: ((240 + r * math.sin(math.radians(a))) * k, (240 - r * math.cos(math.radians(a))) * k)
    def ring(r, w, a0=0, a1=360, im=g): b = [(240 - r) * k, (240 - r) * k, (240 + r) * k, (240 + r) * k]; im.arc(b, a0 - 90, a1 - 90, fill=255, width=int(w * k))
    def put(t, a, r, size, font, flip=False, dst=im, track=0):
        f = fontf(font, size * k); L = [f.getlength(c) + track * k for c in t]; W = int(sum(L)) + 20; H = int(size * k * 1.5); q = Image.new('L', (W, H)); d = ImageDraw.Draw(q); px = 10; b = f.getbbox('H')
        for c, l in zip(t, L): d.text((px, H / 2 - (b[1] + b[3]) / 2), c, font=f, fill=255); px += l
        q = q.rotate(-a + (180 if flip else 0), expand=True, resample=Image.BICUBIC); x, y = C(a, r); dst.paste(255, (int(x - q.width / 2), int(y - q.height / 2)), q)
    ring(226, 1.); ring(188, .8); ring(146, .8); ring(112, 1.)
    for i in range(60): g.line([C(i * 6, 226), C(i * 6, 214 if i % 5 == 0 else 219.5)], fill=255, width=int((1.8 if i % 5 == 0 else .9) * k))
    for i in range(12): put(str((i * 5) or 60), i * 30, 203, 17, 'barlow_condensed_semibold', 3 < i < 9)
    for i in range(48): g.line([C(i * 7.5, 146), C(i * 7.5, 137 if i % 4 == 0 else 141)], fill=255, width=int(1. * k))
    for i in range(12): put(str(i or 12), i * 30, 125, 20, 'barlow_condensed_semibold', 3 < i < 9)
    for i, t in enumerate('PARIS TOKYO CAIRO LIMA OSLO DELHI SYDNEY ROME DAKAR BERLIN HAVANA SEOUL'.split()): put(t, i * 30 + 15, 167, 14.5, 'barlow_condensed_medium', 3 <= i < 9, track=1.4); x, y = C(i * 30, 167); g.ellipse((x - 2.2 * k, y - 2.2 * k, x + 2.2 * k, y + 2.2 * k), fill=255)
    ink = np.asarray(im, np.float32) / 255; v, u = np.mgrid[0:n, 0:n].astype(np.float32); x, y = u / k - 240, 240 - v / k; r = np.hypot(x, y); a = np.arctan2(x, y); glow = np.zeros((n, n), np.float32)
    for b in range(6): A = math.radians(b * 60 + 20); glow += np.exp(-((x - 172 * math.sin(A)) ** 2 + (y - 172 * math.cos(A)) ** 2) / (2 * 62 ** 2))
    glow = .30 + .62 * np.clip(glow / glow.max(), 0, 1) + .03 * fbm(n, 12, 3, 4); A, B = [('#ff8a1e', '#ffe0a0'), ('#38c6a6', '#e4fff2'), ('#ff5a3c', '#ffe2c8'), ('#6aa8ff', '#eef6ff')][int(look)]
    back = rgb(A)[None, None] / 255 * (glow ** 1.5 * .42)[..., None]; c = mix(back, rgb(B)[None, None] / 255 * (glow * 1.25)[..., None], ink[..., None]); c *= smooth(60, 78, r)[..., None]; save(out, 'scale.png', np.clip(c, 0, 1) * 255)
    # the magic eye: a green fan with a dark gap
    e = np.clip(1 - np.abs(np.degrees(np.arctan2(x, y))) / 180, 0, 1); ang = np.abs(np.degrees(np.arctan2(x, -y))); fan = smooth(30, 33, ang); core = smooth(17, 20, r) * (1 - smooth(49, 53, r)); lum = (.55 + .45 * smooth(20, 52, r)) * (1 - .10 * np.abs(np.sin(np.arctan2(x, y) * 60))); over = np.exp(-((ang - 33) / 5) ** 2) * .6; eye = core * (fan * lum + over + .05); G, G2 = [('#19ff8a', '#c8ffd8'), ('#ffb52e', '#fff0c0'), ('#19ff8a', '#c8ffd8'), ('#ffb52e', '#fff0c0')][int(look)]
    save(out, 'eye.png', np.clip(mix(rgb(G)[None, None], rgb(G2)[None, None], np.clip(over + .25 * smooth(40, 52, r), 0, 1)[..., None]) * eye[..., None], 0, 255))
