"""pictures for RAIN: the street outside (sharp, and out of focus), the fog with its writing, when each place of the last figure and of each track is touched"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from info_w2prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(5)
save = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f))
LK = [dict(top='#0d2447', mid='#2f5f96', low='#8fb0c4', wall='#0c1a30', lamp='#ffa63d', warm='#ffbf66', cold='#7fb6ff', fog='#bccbd8', k=1.)] * 4; C = LK[look]

# ---------- the street in the blue hour: 640 x 640 dial units, 1600 points ----------
S, F = 1600, 640.; u = S / F; X, Y = np.meshgrid((np.arange(S) + .5) / u - 320, 320 - (np.arange(S) + .5) / u); VP = (-18., -62.)
sky = ramp(Y + 26 * fbm(X / 90, Y / 40, 3), (-70, C['low']), (20, C['mid']), (230, C['top'])); im = Image.fromarray((srgb(sky) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); q = lambda x, y: ((x + 320) * u, (320 - y) * u)
to = lambda x, y, k: (VP[0] + (x - VP[0]) * k, VP[1] + (y - VP[1]) * k); glow = np.zeros((S, S, 3)); G = ImageDraw.Draw(gi := Image.new('RGB', (S, S), 0))
hexm = lambda a, b, k: tuple(int(v) for v in (srgb(lerp(lin(rgb(a)), lin(rgb(b)), k)) * 255))
for side, x0 in ((-1, -300.), (1, 290.)):                                                     # two rows of houses that run to the far end
    k = 1.25
    while k > .07:
        w = rng.uniform(.14, .22) * k; k2 = k - w; h = rng.uniform(150, 265) if k > .5 else rng.uniform(170, 300); far = 1 - k / 1.25; wall = hexm(C['wall'], C['low'], .04 + .5 * far ** 1.8); a, b = [q(*to(x0, v, t)) for v, t in ((h, k), (-150, k))], [q(*to(x0, v, t)) for v, t in ((-150, k2), (h, k2))]
        d.polygon(a + b, fill=wall); d.line([a[0], b[1]], fill=hexm(C['wall'], C['low'], .25 + .5 * far), width=3)
        n = 3
        for r in range(7):
            for c in range(n):
                y0 = -95 + r * 38
                if y0 + 26 > h - 10: continue
                t0, t1 = k - w * (c + .24) / n, k - w * (c + .76) / n; P = [q(*to(x0, v, t)) for v, t in ((y0, t0), (y0 + 24, t0), (y0 + 24, t1), (y0, t1))]; on = rng.random() < (.42 if r else .8); warm = rng.random() < .86
                if on: f = hexm('#3a2410', C['warm'] if warm else C['cold'], rng.uniform(.45, 1)); d.polygon(P, fill=f); G.polygon(P, fill=f)
                else: d.polygon(P, fill=hexm(C['wall'], C['mid'], .3 + .2 * far))
        k = k2 - .004
road = [q(*to(-300, -150, 1.3)), q(*VP), q(*to(290, -150, 1.3)), q(330, -330), q(-330, -330)]; d.polygon(road, fill=hexm(C['wall'], C['mid'], .30))
for side, x0 in ((-1, -205.), (1, 198.)):                                                     # street lamps
    for k in (1., .66, .46, .33, .245, .185, .14):
        x, y = to(x0, 78, k); bx, by = to(x0, -140, k); d.line([q(x, y), q(bx, by)], fill=(10, 16, 28), width=max(2, int(9 * k))); r = 7.5 * k + 1.2; d.ellipse([*q(x - r, y + r), *q(x + r, y - r)], fill=(255, 226, 170)); G.ellipse([*q(x - r * 1.6, y + r * 1.6), *q(x + r * 1.6, y - r * 1.6)], fill=(255, 196, 110))

A = lin(np.asarray(im, float) / 255); L = lin(np.asarray(gi, float) / 255); iy = np.arange(S); line = int((320 + 88) * u)
mir = np.clip(2 * line - iy - (rng.normal(0, 1, S) * 0).astype(int), 0, S - 1); R = nd.gaussian_filter(A[mir] + 1.6 * L[mir], (34, 5, 0)); wob = nd.gaussian_filter(rng.normal(size=(S, S)), (3, 60)); wob /= wob.std(); rm = np.asarray(Image.new('L', (S, S), 0)); rm = Image.new('L', (S, S), 0); ImageDraw.Draw(rm).polygon(road, fill=255); rm = nd.gaussian_filter(np.asarray(rm, float) / 255, 2)[..., None]; A = A * (1 - rm) + rm * (A * .5 + R * (.75 + .22 * wob[..., None]))
A = A + .9 * L + 1.0 * nd.gaussian_filter(L, (14, 14, 0)) + 1.1 * nd.gaussian_filter(L, (50, 50, 0)); sharp = nd.gaussian_filter(A, (2.2, 2.2, 0)); bright = sharp.max(-1, keepdims=True); low_ = (.34 + .66 * step(-80, -40, Y))[..., None]; save(srgb(sharp * (.42 + .5 * step(.35, 1.1, bright)) * low_), 'rain_out.png')
hot = disc_blur((A * (A.max(-1, keepdims=True) > .55))[::2, ::2] * 2.2, 21); soft = nd.gaussian_filter(A[::2, ::2], (26, 26, 0)); B = soft * .9 + nd.gaussian_filter(hot, (1.5, 1.5, 0)) * .75
fog = lin(rgb(C['fog'])); B = B / (1 + .35 * B.max(-1, keepdims=True)); g_ = B.mean(-1, keepdims=True); B = np.clip(g_ + (B - g_) * 1.45, 0, None); save(srgb(B * .66 + fog * .46), 'rain_fog.png')

# ---------- the writing ----------
N, k = 1440, 3.; GL = json.load(open(os.path.join(HERE, 'info_rain.json'), encoding='utf8'))


def curve(P, n=60):
    """a smooth line through points"""
    P = np.array(P, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * P[i] + (P[i + 1] - P[i - 1]) * t + (2 * P[i - 1] - 5 * P[i] + 4 * P[i + 1] - P[i + 2]) * t ** 2 + (3 * P[i] - P[i - 1] - 3 * P[i + 1] + P[i + 2]) * t ** 3) for i in range(1, len(P) - 2)]; return np.vstack(o + [P[-2:-1]])


def stroke(M, T, strokes, x, y, w, h, t0=0., t1=1.):
    """draws lines of a finger into the fog: M = how clean (0..1), T = when"""
    J = [curve([(x + p[0] * h, y + p[1] * h) for p in s]) for s in strokes]; n = sum(len(j) for j in J); c = 0
    for j in J:
        for i, (a, b) in enumerate(j):
            f = i / max(1, len(j) - 1); r = w / 2 * (1.06 - .12 * f + .05 * math_sin(c * .09)) * k; px, py = (a + 240) * k, (240 - b) * k; i0, i1, j0, j1 = int(py - r - 3), int(py + r + 4), int(px - r - 3), int(px + r + 4)
            if i0 < 0 or j0 < 0 or i1 > N or j1 > N: continue
            yy, xx = np.ogrid[i0:i1, j0:j1]; v = np.clip(r + .5 - np.hypot(xx - px, yy - py), 0, 1); m = M[i0:i1, j0:j1]; new = v > m; T[i0:i1, j0:j1][new & (m < .5)] = t0 + (t1 - t0) * c / n; m[new] = v[new]; c += 1


math_sin = np.sin; blank = lambda: (np.zeros((N, N)), np.ones((N, N)))
H, W_, GAP, BY = 124., 17., 19., -34.; word = '10:0'; wid = {g: max(p[0] for s in GL[g] for p in s) * H for g in GL}; total = sum(wid[c] for c in '10:09') + 4 * GAP; x = -total / 2; M, T = blank(); ends = []
for c in word:
    stroke(M, T, GL[c], x, BY, W_, H); ends.append((x, c)); x += wid[c] + GAP
M8, T8 = blank(); stroke(M8, T8, GL['8'], x, BY, W_, H); M9, T9 = blank(); stroke(M9, T9, GL['9'], x, BY, W_, H, 0., .74); X0 = x


def track(M, T, x, y, L, w=4.6, seed=0, t0=.0, t1=1.):
    """the clean way of a drop that ran down"""
    g = np.random.default_rng(seed); n = max(4, int(L / 14)); P = [(x + (g.normal(0, 1.5) if i else 0), y - L * i / (n - 1)) for i in range(n)]; stroke(M, T, [P], 0, 0, w, 1., t0, t1); return P[-1]


drops = []                                                                     # x, y, r of the drops that hang at the end of a track
def run(x, y, L, r, seed, M=M, T=T, t0=0.): a = track(M, T, x, y, L, r * .95, seed, t0); drops.append((a[0], a[1], r))


o = [e[0] for e in ends]
run(o[0] + .30 * H, BY + 2, 26, 4.2, 1); run(o[1] + .22 * H, BY + 0, 15, 3.4, 2); run(o[3] + .40 * H, BY + 4, 27, 4.6, 3); drops8 = len(drops); run(X0 + .20 * H, BY + 2, 20, 4., 4, M8, T8); run(X0 + .30 * H, BY - 2, 27, 4., 5, M9, T9, .78)
small = ImageFont.truetype(os.path.join(HERE, 'fonts', 'handwriting_700.ttf'), int(41 * k)); FACTS = json.load(open(os.path.join(HERE, 'info_rain_facts.json'), encoding='utf8'))
for w, x, y, s, al in FACTS['words']:
    f = small.font_variant(size=int(s * k)); I = Image.new('L', (N, N), 0); ImageDraw.Draw(I).text(((x + 240) * k, (240 - y) * k), w, font=f, fill=255, anchor={'c': 'mm', 'l': 'lm'}[al], stroke_width=3, stroke_fill=255); M = np.maximum(M, nd.gaussian_filter(np.asarray(I, float) / 255, .8))
for s, x, y, h in FACTS['signs']: stroke(M, T, GL[s], x - h * .5, y - h * .5, 4.9, h)
TR = []                                                                       # the ways of three running drops
ways = []
for i, (x, y, L) in enumerate(((-148, 196, 330), (57, 226, 372), (186, 130, 250))):
    Mi, Ti = blank(); g = np.random.default_rng(20 + i); n = 26; w = np.cumsum(g.normal(0, 2.1, n)); w -= np.linspace(0, w[-1] * .6, n); P = [(x + w[j], y - L * j / (n - 1)) for j in range(n)]; stroke(Mi, Ti, [P], 0, 0, 5.6, 1.); TR.append((Mi, Ti)); ways.append(curve(P, 12).tolist())


def rough(M):
    """water does not keep a line exactly: a little waver at the edge, small beads inside"""
    a, b = [nd.gaussian_filter(rng.normal(size=(N, N)), 16) * 16 * 3.54 * 1.5 for _ in '12']; y, x = np.mgrid[0:N, 0:N]; return nd.map_coordinates(M, [y + a, x + b], order=1)


M, M8, M9 = [rough(q) for q in (M, M8, M9)]; grain_ = nd.gaussian_filter(rng.normal(size=(N, N)), 1.1); grain_ /= grain_.std(); big = nd.gaussian_filter(rng.normal(size=(N, N)), 60); big /= big.std()
save(np.stack([M, M8, M9], -1), 'rain_ink.png'); save(np.stack([T8 * 0, T8, T9], -1), 'rain_when.png'); save(np.stack([t[0] for t in TR], -1), 'rain_run.png'); save(np.stack([t[1] for t in TR], -1), 'rain_runwhen.png')
xx, yy = np.meshgrid((np.arange(N) + .5) / k - 240, 240 - (np.arange(N) + .5) / k); thick = 1 + .05 * big + .035 * grain_; thick *= .93 + .07 * step(-170, 60, yy); save(np.clip(thick * .965, 0, 1), 'rain_thick.png')       # how thick the fog is: thinner low down
# beads: many tiny ones that stand on the glass where no writing is, more at the lower edge of each stroke
ink = np.maximum(M, np.maximum(M8, M9)); beads = []
for _ in range(6000):
    x, y = rng.uniform(-236, 236, 2); i, j = int((240 - y) * k), int((x + 240) * k); up = ink[max(0, i - 14):i, j].max() if i > 14 else 0; inside = ink[i, j] > .5; r = rng.uniform(.5, 1.25)
    if inside: keep = rng.random() < .10; r *= .8
    elif up > .5: keep = rng.random() < .5; r *= 1.25
    else: keep = rng.random() < .055
    if keep: beads.append((x, y, r, int(M8[max(0, i - 14):i + 1, j].max() > .5 and not M9[max(0, i - 14):i + 1, j].max() > .5)))
json.dump(dict(beads=beads, drops=drops, n8=drops8, ways=ways), open(os.path.join(out, 'rain.json'), 'w'))
if len(sys.argv) > 3:                                                         # a quick look on the laptop
    s = lambda f, n=N: np.asarray(Image.open(os.path.join(out, f)).convert('RGB').resize((n, n)), float) / 255
    a = s('rain_out.png', 1920)[240:1680, 240:1680]; b = s('rain_fog.png', 1920)[240:1680, 240:1680]; c = np.maximum(M, M8)[..., None]; f = np.clip(thick * .965, 0, 1)[..., None] * (1 - c); Image.fromarray(((a * (1 - f) + b * f) * 255).astype(np.uint8)).resize((480, 480)).save(sys.argv[3]); Image.fromarray((s('rain_out.png', 480) * 255).astype(np.uint8)).save(sys.argv[3][:-4] + 'o.png')
