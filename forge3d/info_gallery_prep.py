"""ten small oil paintings, made stroke by stroke: each has its colour picture and the height of its paint. The big one also has a second state (10:09) and the order of its strokes.   python info_gallery_prep.py <look> <folder>"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
look, out = int(sys.argv[1]), sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)); K = 8; os.makedirs(out, exist_ok=True); R = np.random.default_rng(11)
lerp = lambda a, b, t: np.array(a, float) + (np.array(b, float) - np.array(a, float)) * t


class Canvas:
    """a first drawing with plain shapes; coordinates 0 .. 1, y goes down"""
    def __init__(s, w, h, top, low): s.w, s.h = w * K, h * K; t = np.linspace(0, 1, s.h)[:, None, None]; s.im = Image.fromarray((np.repeat(np.array(top, float) * (1 - t) + np.array(low, float) * t, s.w, 1)).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def p(s, q): return [(x * s.w, y * s.h) for x, y in q]
    def poly(s, q, c): s.d.polygon(s.p(q), fill=tuple(int(v) for v in c))
    def oval(s, x, y, rx, ry, c): s.d.ellipse([(x - rx) * s.w, (y - ry) * s.h, (x + rx) * s.w, (y + ry) * s.h], fill=tuple(int(v) for v in c))
    def glow(s, x, y, r, c, k=1.): Y, X = np.mgrid[0:s.h, 0:s.w]; g = np.exp(-(((X - x * s.w) ** 2 + (Y - y * s.h) ** 2) / (r * s.w) ** 2))[..., None] * k; s.im = Image.fromarray((np.asarray(s.im, float) * (1 - g) + np.array(c, float) * g).clip(0, 255).astype(np.uint8)); s.d = ImageDraw.Draw(s.im)
    def ball(s, x, y, rx, ry, c, light=(-.35, -.4), dark=.35, hot=(255, 240, 220)):
        """a round thing with a light and a dark side"""
        for i in range(24): t = i / 23; s.oval(x + light[0] * rx * t * .75, y + light[1] * ry * t * .75, rx * (1 - t * .92), ry * (1 - t * .92), lerp(np.array(c) * dark, c, min(1, t * 1.5)) if t < .8 else lerp(c, hot, (t - .8) * 2.6))
    def hill(s, base, amp, f, ph, c): X = np.linspace(0, 1, 60); s.poly([(0, 1)] + [(x, base + amp * math.sin(f * x + ph)) for x in X] + [(1, 1)], c)


def paint(src, sizes, state=None, region=None, jitter=9, seed=1, order=None):
    """strokes from large to small that follow the forms; state = (colour, height) to paint over"""
    g = np.random.default_rng(seed); S = np.asarray(src, float); h, w = S.shape[:2]; col_, hei = (state[0].copy(), state[1].copy()) if state else (Image.fromarray((S.mean((0, 1)) * np.ones_like(S)).astype(np.uint8)), Image.new('L', (w, h), 90)); dc, dh = ImageDraw.Draw(col_), ImageDraw.Draw(hei); do = ImageDraw.Draw(order[0]) if order else None; jobs = []
    for r, need in sizes:
        r = r * K; B = np.asarray(src.filter(ImageFilter.GaussianBlur(r * .45)), float); L = B @ (.3, .59, .11); gy, gx = np.gradient(np.asarray(Image.fromarray(L.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(max(1.5, r * .5))), float)); E = np.abs(np.asarray(src.filter(ImageFilter.GaussianBlur(1.5)), float) - np.asarray(src.filter(ImageFilter.GaussianBlur(r * 1.6)), float)).sum(2); step = max(2, r * .8); P = [(x, y) for y in np.arange(0, h + step, step) for x in np.arange(0, w + step, step)]; g.shuffle(P)
        for x, y in P:
            x, y = x + g.normal(0, r * .35), y + g.normal(0, r * .35); X, Y = int(min(w - 1, max(0, x))), int(min(h - 1, max(0, y)))
            if region and not (region[0] <= x <= region[2] and region[1] <= y <= region[3]) or need and E[max(0, int(Y - r)):int(Y + r) + 1, max(0, int(X - r)):int(X + r) + 1].max() < need: continue
            c0 = B[Y, X]; c = (c0 + g.normal(0, jitter, 3) * (.5 + .5 * g.random()) + g.normal(0, jitter)).clip(0, 255); q = [(x, y)]; dx = dy = 0.; n = int(g.integers(4, 9))
            for i in range(n):
                X, Y = int(min(w - 1, max(0, x))), int(min(h - 1, max(0, y))); vx, vy = -gy[Y, X], gx[Y, X]; m = math.hypot(vx, vy)
                if m < .12: a = math.sin(X / 90.) * .7 + math.cos(Y / 70.) * .6 + g.normal(0, .15); vx, vy, m = math.cos(a), math.sin(a), 1.
                vx, vy = vx / m, vy / m
                if vx * dx + vy * dy < 0: vx, vy = -vx, -vy
                dx, dy = .55 * vx + .45 * dx, .55 * vy + .45 * dy; m = math.hypot(dx, dy) + 1e-6; dx, dy = dx / m, dy / m; x, y = x + dx * r * .75, y + dy * r * .75; X, Y = int(min(w - 1, max(0, x))), int(min(h - 1, max(0, y)))
                if i > 1 and np.abs(B[Y, X] - c0).sum() > 70: break
                q.append((x, y))
            jobs.append((q, r, c))
    for k, (q, r, c) in enumerate(jobs):
        a = math.atan2(q[-1][1] - q[0][1], q[-1][0] - q[0][0]) if len(q) > 1 else 0.; nx, ny = -math.sin(a), math.cos(a); f = tuple(int(v) for v in c); top = g.integers(80, 150)
        dc.line(q, fill=f, width=max(1, int(r * 1.7)), joint='curve'); dh.line(q, fill=int(top), width=max(1, int(r * 1.7)), joint='curve')
        if do: do.line(q, fill=int(1 + 254 * k / len(jobs)), width=max(1, int(r * 1.7)), joint='curve')
        for t in (0, -1): e = r * .85; b = [q[t][0] - e, q[t][1] - e, q[t][0] + e, q[t][1] + e]; dc.ellipse(b, fill=f); dh.ellipse(b, fill=int(top)); do and do.ellipse(b, fill=int(1 + 254 * k / len(jobs)))
        m = max(3, int(r / 2.2))
        for i in range(m):                                                              # the lines of the bristles
            o = ((i + .5) / m - .5) * 1.6 * r; z = g.normal(0, 1); e = [(x + nx * o, y + ny * o) for x, y in q]; dc.line(e, fill=tuple(int(v) for v in (c + z * 7).clip(0, 255)), width=max(1, int(r * .16))); dh.line(e, fill=int(np.clip(top + 42 * z, 0, 255)), width=max(1, int(r * .2)))
        for o in (-.85, .85): dh.line([(x + nx * o * r, y + ny * o * r) for x, y in q], fill=int(min(255, top + 75)), width=max(1, int(r * .16)))      # paint that stands up at the side of a stroke
    return col_, hei


def save(n, c, h): c.filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(out, n + '.png')); h.filter(ImageFilter.GaussianBlur(1.2)).save(os.path.join(out, n + '_h.png'))
FINE = [(3.2, 0), (1.7, 26), (.9, 44)]

# 1 the weather: a summer field
c = Canvas(62, 52, (74, 140, 186), (244, 222, 176)); c.glow(.68, .34, .22, (255, 236, 160), .8); c.oval(.68, .34, .115, .137, (255, 214, 92))
for x, y, s in ((.2, .22, .13), (.33, .27, .11), (.12, .3, .1), (.9, .5, .09)): c.oval(x, y, s, s * .42, (250, 244, 232))
c.hill(.60, .035, 6, .5, (124, 154, 148)); c.hill(.68, .03, 5, 2.2, (92, 134, 82)); c.hill(.76, .02, 7, 1., (222, 180, 74)); c.hill(.90, .02, 6, 4., (188, 134, 48))
for x, h in ((.16, .3), (.24, .38), (.30, .26)): c.poly([(x - .035, .80), (x + .035, .80), (x + .02, .80 - h * .7), (x, .80 - h), (x - .02, .80 - h * .7)], (34, 66, 44))
save('sun', *paint(c.im, FINE, seed=2))
# 2 the heart: a ripe strawberry
c = Canvas(62, 52, (44, 40, 46), (72, 50, 42)); c.poly([(0, .74), (1, .70), (1, 1), (0, 1)], (188, 150, 104)); c.oval(.54, .86, .3, .07, (84, 56, 42)); t = np.linspace(0, 2 * np.pi, 80)
for k in range(16): q = 1 - k / 15 * .85; c.poly([(.5 - .05 * (1 - q) + q * .30 * math.sin(a) ** 3 * 1.02, .53 - .06 * (1 - q) - q * .034 * (11 * math.cos(a) - 4.2 * math.cos(2 * a) - 1.6 * math.cos(3 * a) - .6 * math.cos(4 * a))) for a in t], lerp((112, 14, 22), (232, 50, 44), min(1, k / 9)) if k < 13 else lerp((232, 50, 44), (255, 150, 128), (k - 12) / 4))
for i in range(5):
    for j in range(4): x, y = .32 + .09 * i + .04 * (j % 2), .36 + .115 * j; (abs(x - .5) < .27 - .1 * max(0, j - 1)) and c.oval(x, y, .010, .018, (255, 214, 120))
for a in (-70, -35, 0, 35, 70): b = math.radians(a); c.poly([(.5 - .03, .22), (.5 + .03, .22), (.5 + .2 * math.sin(b), .25 - .16 * math.cos(b))], (84, 138, 62))
save('heart', *paint(c.im, FINE, seed=3))
# 3 the steps: a white road and somebody who walks
c = Canvas(62, 52, (150, 186, 196), (246, 224, 188)); c.hill(.46, .04, 5, 1.4, (118, 146, 158)); c.hill(.54, .03, 6, .2, (96, 140, 98)); c.hill(.66, .02, 4, 2., (124, 160, 84)); X = np.linspace(0, 1, 40); mid = [.52 + .13 * math.sin(5.2 * t) * (1 - t) - .02 * t for t in X]; wd = [.17 * (1 - t) ** 1.4 + .012 for t in X]; c.poly([(m - w, 1 - .46 * t) for m, w, t in zip(mid, wd, X)] + [(m + w, 1 - .46 * t) for m, w, t in list(zip(mid, wd, X))[::-1]], (244, 232, 208))
for x, y, h in ((.12, .74, .34), (.86, .80, .42), (.76, .68, .25)): c.poly([(x - .04, y), (x + .04, y), (x + .025, y - h * .7), (x, y - h), (x - .025, y - h * .7)], (38, 76, 58))
c.oval(.60, .60, .024, .034, (70, 44, 34)); c.poly([(.572, .63), (.628, .63), (.645, .77), (.555, .77)], (206, 52, 40)); c.poly([(.572, .77), (.592, .77), (.575, .88), (.555, .87)], (40, 44, 62)); c.poly([(.606, .77), (.628, .77), (.652, .87), (.632, .88)], (40, 44, 62)); save('road', *paint(c.im, FINE, seed=4))
# 4 the battery: a candle, burnt down a little (the flame is a real light)
c = Canvas(62, 52, (34, 26, 30), (52, 34, 28)); c.glow(.5, .3, .42, (206, 122, 44), .85); c.poly([(0, .80), (1, .78), (1, 1), (0, 1)], (112, 66, 40)); c.oval(.5, .87, .28, .075, (196, 160, 92)); c.oval(.5, .855, .2, .05, (142, 104, 56))
for i in range(14): x = i / 13; c.poly([(.43 + .14 * x, .40), (.43 + .14 * (x + .08), .40), (.43 + .14 * (x + .08), .85), (.43 + .14 * x, .85)], lerp((250, 226, 178), (170, 116, 70), abs(x - .3) * 1.3))
c.oval(.5, .40, .07, .022, (255, 236, 180)); c.poly([(.44, .40), (.462, .40), (.46, .56), (.448, .57)], (255, 240, 200)); save('candle', *paint(c.im, FINE, seed=5))
for k, dy in enumerate((0, .09, .19, .29)):                                             # for the watch: it burns down with the battery (the wax ends lower, the light goes with it)
    c = Canvas(62, 52, (34, 26, 30), (52, 34, 28)); c.glow(.5, .3 + dy, .42, (206, 122, 44), .85); c.poly([(0, .80), (1, .78), (1, 1), (0, 1)], (112, 66, 40)); c.oval(.5, .87, .28, .075, (196, 160, 92)); c.oval(.5, .855, .2, .05, (142, 104, 56))
    for i in range(14): x = i / 13; c.poly([(.43 + .14 * x, .40 + dy), (.43 + .14 * (x + .08), .40 + dy), (.43 + .14 * (x + .08), .85), (.43 + .14 * x, .85)], lerp((250, 226, 178), (170, 116, 70), abs(x - .3) * 1.3))
    c.oval(.5, .40 + dy, .07, .022, (255, 236, 180)); c.poly([(.44, .40 + dy), (.462, .40 + dy), (.46, min(.84, .56 + dy)), (.448, min(.84, .57 + dy))], (255, 240, 200)); save(f'candle{k}', *paint(c.im, FINE, seed=5))
# 5 the mail: two letters with a red seal
c = Canvas(62, 52, (64, 104, 122), (92, 132, 140)); c.poly([(0, .62), (1, .66), (1, 1), (0, 1)], (158, 108, 70)); c.poly([(.24, .24), (.82, .14), (.90, .56), (.32, .68)], (176, 196, 204)); c.poly([(.14, .40), (.76, .34), (.81, .80), (.18, .88)], (74, 50, 40)); c.poly([(.13, .37), (.75, .31), (.80, .77), (.17, .85)], (248, 236, 210)); c.d.line(c.p([(.13, .37), (.475, .62), (.75, .31)]), fill=(176, 152, 116), width=7); c.ball(.475, .60, .075, .09, (196, 34, 40)); save('mail', *paint(c.im, FINE, seed=6))
# 6 the rain: a red umbrella in a grey street
c = Canvas(62, 52, (132, 150, 160), (186, 188, 180)); c.poly([(0, .30), (.24, .40), (.24, .78), (0, .9)], (98, 108, 118)); c.poly([(1, .24), (.74, .38), (.74, .78), (1, .92)], (112, 116, 118)); c.poly([(0, .9), (.24, .78), (.74, .78), (1, .92), (1, 1), (0, 1)], (146, 152, 154)); c.oval(.5, .93, .14, .04, (176, 80, 72)); t = np.linspace(math.pi, 2 * math.pi, 40); c.poly([(.5 + .30 * math.cos(a), .50 + .32 * math.sin(a)) for a in t] + [(.5 + .30 - .1 * i, .50 - (.035 if i % 2 else 0)) for i in range(7)], (206, 40, 40)); c.poly([(.5 + .29 * math.cos(a), .49 + .31 * math.sin(a)) for a in t[8:20]] + [(.46, .46), (.36, .47)], (238, 96, 78)); c.poly([(.45, .50), (.56, .50), (.60, .80), (.41, .80)], (46, 54, 74)); c.poly([(.45, .80), (.485, .80), (.48, .92), (.455, .92)], (30, 32, 42)); c.poly([(.525, .80), (.56, .80), (.56, .92), (.53, .92)], (30, 32, 42)); save('rain', *paint(c.im, FINE, seed=7))
# 7 the next event, lunch: a lemon and a pear on a white plate
c = Canvas(62, 52, (96, 128, 134), (120, 150, 150)); c.poly([(0, .52), (1, .50), (1, 1), (0, 1)], (232, 220, 200)); c.oval(.5, .77, .43, .19, (168, 168, 168)); c.oval(.5, .745, .42, .18, (250, 246, 236)); c.oval(.5, .75, .3, .12, (226, 222, 212)); c.ball(.62, .62, .17, .16, (246, 202, 44)); c.poly([(.775, .60), (.82, .62), (.775, .67)], (238, 190, 40)); c.ball(.36, .58, .145, .20, (150, 176, 62)); c.ball(.365, .38, .075, .13, (160, 184, 70)); c.poly([(.36, .27), (.375, .27), (.41, .16), (.39, .15)], (86, 56, 34)); save('lunch', *paint(c.im, FINE, seed=8))
# 8 the other city, where it is night: an owl (its eyes are real and look at you)
c = Canvas(62, 52, (20, 34, 66), (44, 62, 92)); c.glow(.84, .2, .16, (232, 226, 196), .6); c.oval(.84, .2, .075, .09, (246, 240, 214)); c.poly([(0, .90), (1, .84), (1, .94), (0, 1)], (74, 50, 38)); c.ball(.46, .66, .25, .36, (150, 104, 66), dark=.5, hot=(200, 160, 110)); c.ball(.46, .38, .25, .25, (172, 124, 80), dark=.6, hot=(206, 164, 116)); c.poly([(.23, .30), (.25, .06), (.42, .20)], (120, 80, 52)); c.poly([(.69, .30), (.67, .06), (.50, .20)], (120, 80, 52)); c.oval(.36, .38, .125, .15, (240, 220, 180)); c.oval(.56, .38, .125, .15, (240, 220, 180)); c.oval(.36, .38, .075, .09, (244, 168, 40)); c.oval(.56, .38, .075, .09, (244, 168, 40)); c.poly([(.43, .44), (.49, .44), (.46, .54)], (60, 44, 38))
for j in range(4):
    for i in range(4): c.oval(.34 + .08 * i + .04 * (j % 2), .64 + .075 * j, .022, .03, (222, 190, 140))
save('owl', *paint(c.im, FINE, seed=9))
# the big one: the time
w, h = 232, 108; A, B = [((176, 40, 34), (126, 22, 40)), ((26, 62, 92), (16, 34, 62)), ((230, 180, 74), (208, 138, 44)), ((34, 34, 38), (20, 20, 24))][look]; INK_ = [(255, 243, 216), (255, 240, 206), (44, 34, 40), (240, 214, 150)][look]; f = ImageFont.truetype(os.path.join(H, 'fonts', 'barlowsemicondensed_700.ttf'), int(119 * K)); st = []
for d_ in ('1008', '1009'):
    c = Canvas(w, h, A, B); c.glow(.2, .1, .5, lerp(A, (255, 150, 90), .45), .7)
    for x, y, s in ((.1, .8, .12), (.9, .15, .14), (.5, .95, .2)): c.glow(x, y, s, lerp(B, (0, 0, 0), .3), .6)
    for i, t in enumerate(d_): c.d.text(((.116, .352, .640, .884)[i] * c.w, .5 * c.h), t, font=f, fill=INK_, anchor='mm')
    for y in (.36, .64): c.oval(.5, y, .017, .017 * w / h, INK_)
    st.append(c.im)
BIG = [(5., 0), (2.6, 30), (1.3, 60)]; one = paint(st[0], BIG, seed=21, jitter=8); save('time0', *one); o = Image.new('L', one[0].size); two = paint(st[1], BIG, one, (.77 * w * K, 0, w * K, h * K), 8, 22, [o]); save('time1', *two); o.save(os.path.join(out, 'order.png'))
# for the watch: the empty painting, and each figure painted over it at the third place, where no frame throws a shadow on it (d = the two dots)
def ground():
    c = Canvas(w, h, A, B); c.glow(.2, .1, .5, lerp(A, (255, 150, 90), .45), .7)
    for x, y, s in ((.1, .8, .12), (.9, .15, .14), (.5, .95, .2)): c.glow(x, y, s, lerp(B, (0, 0, 0), .3), .6)
    return c
zero = paint(ground().im, BIG, seed=21, jitter=8); save('fige', *zero)
for t in '0123456789d':
    c = ground(); t == 'd' or c.d.text((.640 * c.w, .5 * c.h), t, font=f, fill=INK_, anchor='mm')
    for y in (.36, .64) if t == 'd' else (): c.oval(.5, y, .017, .017 * w / h, INK_)
    save('fig' + t, *paint(c.im, BIG, zero, ((.44 if t == 'd' else .52) * w * K, 0, (.56 if t == 'd' else .76) * w * K, h * K), 8, 22))
