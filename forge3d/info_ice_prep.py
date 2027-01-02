"""ON ICE: the deep light of the lake, frost and old blade lines on top, cracks (also as lines for real sheets in the ice), the soft figures. 1440 px"""
from info_w3_prepkit import *
import json
look, out = arg(); C = [('#a6d6e2', '#3f8fb0', '#e2f3f4', '#041a33'), ('#b9d8d2', '#4f8f8c', '#e4f3ee', '#0c3a3c'), ('#e9cfd6', '#9a86ae', '#f8eaec', '#2c2150'), ('#2d5f8a', '#123253', '#7fb2d0', '#eaf6ff')][look]; lo, dk, hi, ink = map(hexa, C)
def rgba(f, c, a): save(f, np.dstack([np.broadcast_to(c, (N, N, 3)) if np.ndim(c) == 1 else c, np.clip(a, 0, 1)]))
k = .50 + .34 * (X + Y) / 340 + .20 * fb(95, 4, 21) + .05 * fb(22, 3, 5); g = mixc(dk, lo, st(0, .8, k)); g = mixc(g, hi, .8 * st(.62, 1.25, k)); save(f'{out}/deep.png', g)
# cracks: long lines that wander and split
r = np.random.default_rng(12); Ls = []
def walk(x, y, a, n, w, lvl):
    P = [(x, y)]; turn = 0.
    for i in range(n):
        turn = turn * .75 + r.normal(0, 3.2); a += turn + (r.normal(0, 17) if r.random() < .14 else 0); x += 5 * np.sin(np.radians(a)); y += 5 * np.cos(np.radians(a)); P.append((x, y))
        if lvl < 2 and r.random() < .055: walk(x, y, a + r.choice((-1, 1)) * r.uniform(28, 70), int(n * r.uniform(.2, .5)), w * .6, lvl + 1)
        if np.hypot(x, y) > 262: break
    Ls.append(dict(p=P, w=w, tilt=float(r.uniform(-1, 1)), deep=float(r.uniform(14, 34) * (1 if lvl == 0 else .6))))
for a0, a1, w in ((292, 118, 1.25), (20, 205, 1.1), (236, 78, 1.0), (150, 322, .8)): walk(245 * np.sin(np.radians(a0)), 245 * np.cos(np.radians(a0)), a1, 110, w, 0)
json.dump(Ls, open(f'{out}/cracks.json', 'w')); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); T = lambda p: [((x + 240) * 3, (240 - y) * 3) for x, y in p]
for q in Ls:
    P = T(q['p']); m = len(P)
    for i in range(m - 1): d.line([P[i], P[i + 1]], fill=int(255 * min(1, q['w']) * (1 - .6 * i / m)), width=max(1, int(round(3.0 * q['w'] * (1 - .6 * i / m)))))
cr = np.asarray(im, np.float32) / 255; cr = np.maximum(G(cr, .8), .5 * G(cr, 5)) * (.55 + .45 * st(-.6, .8, nz(12, 3)))
calm = 1 - .62 * st(165, 120, Rr); frost = .13 + .30 * st(.3, 1.5, fb(34, 4, 31) + .25 * nz(1.1, 4)) * st(-.5, .8, fb(90, 2, 8)) + .10 * np.clip(nz(.6, 6), 0, 2)
im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)                                                                                              # old blade lines: long flat bows
for i in range(95): a, R, t, L = r.uniform(0, 360), r.uniform(90, 420), r.uniform(0, 360), r.uniform(8, 40); cx, cy = 240 * np.sin(a) * r.uniform(.5, 1.6), 240 * np.cos(a) * r.uniform(.5, 1.6); d.arc([(cx - R + 240) * 3, (240 - cy - R) * 3, (cx + R + 240) * 3, (240 - cy + R) * 3], t, t + L, fill=int(r.uniform(40, 150)), width=2)
old = G(np.asarray(im, np.float32) / 255, .7) * (.4 + .6 * st(-.5, .7, nz(5, 15))); frost = frost + .62 * st(142, 190, Rr + 9 * nz(18, 41)) * (.72 + .28 * st(-.8, .8, nz(6, 42)) + .12 * nz(.7, 43)); rgba(f'{out}/top.png', hexa('#ffffff'), (frost * .55 + .42 * old) * calm + .95 * cr * st(140, 172, Rr)); rgba(f'{out}/behind.png', hexa('#ffffff'), .9 * cr * st(185, 160, Rr))
def figs(f, t, cap, x, y, blur, font='barlowsemicondensed_700', gap=0., c=ink, box=None):
    """figures with melted edges; each at its own place (x = list of middles)"""
    F = ImageFont.truetype(f'{HERE}/fonts/{font}.ttf', 1000); b = F.getbbox('0'); F = ImageFont.truetype(f'{HERE}/fonts/{font}.ttf', int(1000 * cap * 3 / (b[3] - b[1]))); im = Image.new('L', (N, N)); d = ImageDraw.Draw(im); b0 = F.getbbox('0')
    for q, X0 in zip(t, x): b = F.getbbox(q); d.text(((X0 + 240) * 3 - (b[0] + b[2]) / 2, (240 - y) * 3 - (b0[1] + b0[3]) / 2), q, fill=255, font=F)
    a = np.asarray(im, np.float32) / 255; a = st(.30, .70, G(a, blur * 3 * 1.5)); a = G(a, blur * 3 * .55); edge = np.clip(G(a, 9) - .75, 0, .25) * 4; rgba(f, mixc(c * 1.25 + .03, c, edge + .12 * nz(7, 2)), a * (.95 + .03 * nz(16, 1)))
cap = 112; XX = (-131, -65, 50, 124); figs(f'{out}/fix.png', '10:0', cap, (XX[0], XX[1], -7, XX[2]), 0, 1.15); figs(f'{out}/eight.png', '8', cap, (XX[3],), 0, 1.15); figs(f'{out}/nine.png', '9', cap, (XX[3],), 0, 1.15)
rgba(f'{out}/glow.png', hexa('#fff3df'), np.exp(-(Rr / 95) ** 2)); rgba(f'{out}/milk.png', hexa('#e6f4f8'), (.05 + .16 * st(-.2, 1.4, fb(60, 4, 77))) * (.25 + .75 * st(120, 190, Rr)))
