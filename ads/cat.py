"""ads.cat: "Catwalk": the one time table. Pictures, words and sound read it.
30 pictures a second, film 1080 x 1920, 120 beats a minute. One unit = the radius of the dial. x right, y away from us, z up; the floor is z = 0.
A watch walks on its own strap: leg 0 is the lower strap (from 6 o'clock), leg 1 the upper one (from 12 o'clock, over the back of the case, with the buckle)."""
import bisect, math
from functools import lru_cache
import numpy as np
FPS, W, H, B = 30, 1080, 1920, .5
T = dict(fashion=(1.95, 3.95), seven=(16.0, 17.95), one=(21.0, 22.95), name=23.0, end=25.6)
N = round(T['end'] * FPS); CUTS = [0., 4., 7., 10., 14., 99.]; POSES = [2., 6., 8., 11.5, 16.]; HIT = 21.
NAMES = ['Camel', 'Silk', 'Tartan', 'Linen', 'Denim', 'Corduroy', 'Flannel']
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def soft(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)
fwd = lambda a: np.array((math.sin(a), -math.cos(a), 0.)); right = lambda a: np.array((math.cos(a), math.sin(a), 0.)); UP = np.array((0., 0., 1.)); rad = math.radians


class Curve:
    """a smooth line through points that never goes past them"""
    def __init__(s, P):
        P = sorted(P, key=lambda p: p[0]); q = []
        for p in P:
            if not q or p[0] > q[-1][0] + 1e-6: q.append(p)
        s.t = [p[0] for p in q]; s.v = np.array([p[1] for p in q], float).reshape(len(q), -1); h = np.diff(s.t)[:, None]; d = np.diff(s.v, axis=0) / h; m = np.zeros_like(s.v)
        for i in range(1, len(q) - 1):
            a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; ok = a * b > 0; m[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a, 1) + w2 / np.where(ok, b, 1)), 0)
        s.m = m
    def __call__(s, t):
        if t <= s.t[0]: return s.v[0]
        if t >= s.t[-1]: return s.v[-1]
        i = bisect.bisect_right(s.t, t) - 1; h = s.t[i + 1] - s.t[i]; u = (t - s.t[i]) / h; a = u * u * (3 - 2 * u); k = u * (1 - u)
        return s.v[i] * (1 - a) + s.v[i + 1] * a + h * k * (s.m[i] * (1 - u) - s.m[i + 1] * u)


# ---------- the body of a watch on its legs ----------
HIPZ, FOOT, THICK, ROUND, STEP = 2.42, .62, .115, .25, 1.22         # how high the lower edge of the case stands, length of a foot, thickness of the strap, ankle, one step
ZC = HIPZ + 1.30; MID = (-.17, .31)                             # the middle of the case; where the feet stand, left and right of the middle line
LEGLEN = (3.06, 3.12)
PRE = [np.array(q, float) for q in ([(0, -.98, -.19), (-.015, -1.10, -.235), (-.07, -1.22, -.31), (-.15, -1.34, -.37)],
                                    [(0, .98, -.19), (0, 1.14, -.215), (0, 1.285, -.30), (0, 1.345, -.45), (.005, 1.29, -.61), (.02, 1.12, -.70), (.09, .5, -.74), (.19, -.3, -.75), (.35, -1.0, -.73), (.43, -1.34, -.70)])]


def cat(P, n=10):
    Q = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; o = []; u = np.arange(n)[:, None] / n
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    return np.r_[np.concatenate(o), [P[-1]]]


PRE = [cat(p) for p in PRE]; unit = lambda v: v / max(1e-9, math.sqrt(float(v @ v))); long = lambda P: float(np.sqrt((np.diff(P, axis=0) ** 2).sum(1)).sum())
LENGTH = [long(PRE[i]) + LEGLEN[i] for i in (0, 1)]; ROWS = (120, 190)
KNEE = -np.tanh((np.linspace(0, 1, 60) - .47) / .20)


class Watch:
    def __init__(s, face, x, y, yaw=0., side=0):
        """stands at x, y from the beginning; the next step is made by leg `side`"""
        s.face, s.side, s.now = face, side, (-9., np.array((x, y, 0.)), yaw); s.feet = [[], []]; s.body, s.sway, s.bob, s.acc, s.hits = [(-9., (x, y, yaw))], [(-9., 0)], [(-9., 0)], [], []; s.looks = [(-9., face)]; s.show = (-9, 99); s.pops = []
        for i in (0, 1): s.feet[i].append((-9., s.now[1] + right(yaw) * MID[i], yaw, 0))

    def step(s, t, x, y, yaw=0., lead=None, out=0., toe=0., go=None, loud=1.):
        """at t the next foot comes down; then the body is at x, y. lead: how far in front of it the foot stands; out: how far to the side"""
        yaw = rad(yaw); t0, p0, a0 = s.now; p = np.array((x, y, 0.)); P = min(t - t0, .5); i = s.side; move = p - p0
        if lead is None: lead = float(np.linalg.norm(move)) / 2 * (1 if move @ fwd(yaw) >= 0 else -1)
        sg = (-1, 1)[i]; f = p + fwd(yaw) * lead + right(yaw) * (MID[i] + out * sg); s.feet[i].append((t, f, yaw + rad(toe) * sg, min(.80 * P, .42) if go is None else go)); s.body.append((t, (*p[:2], yaw)))
        k = min(1., (float(np.linalg.norm(move)) / STEP + .25)); q = -sg; s.sway += [(t - P * .5, q * k), (t, 0)]; s.bob += [(t - P * .5, .05 * k), (t + .02, -.05 * k)]; s.hits.append((t, i, loud * (.6 + .4 * k), f)); s.now = (t, p, yaw); s.side = 1 - i; return s

    def walk(s, t, n, to, yaw=0., P=B):
        """n steps, the first one lands at t, the last one at the place `to`"""
        a = s.now[1][:2].copy(); b = np.array(to, float)
        for k in range(1, n + 1): q = a + (b - a) * k / n; s.step(t + (k - 1) * P, *q, yaw)
        return s

    def rest(s, t): s.body.append((t, s.body[-1][1])); s.sway.append((t, 0)); s.bob.append((t, 0)); return s
    def pose(s, a, b, roll=0., yaw=0., pitch=0., hip=0., down=0., tilt=0., fast=.30): s.acc.append((a, b, fast, np.array((rad(roll), rad(yaw), rad(pitch), hip, down, tilt)))); return s

    def ready(s):
        s.B, s.S, s.Z = Curve(s.body), Curve(s.sway), Curve(s.bob); s.land = [q[0] for q in s.hits]; return s

    def extra(s, t):
        o = np.zeros(6)
        for a, b, f, v in s.acc:
            if a < t < b + f * 1.3: u = (t - a) / f; k = (1 - math.exp(-3.2 * u) * math.cos(2.6 * u)) * ease(u / .8) if t > a else 0; o += v * (k * (1 - soft((t - b) / (f * 1.3))))
        return o

    def frame(s, t):
        """middle of the case, the three directions of the case (right, up, to the front), heading"""
        x, y, a = s.B(t); w = float(s.S(t)); late = float(s.S(t - .07)); e = s.extra(t); nod = 0.
        for h in s.land:
            if 0 < t - h < .5: nod += math.exp(-(t - h) / .11) * math.sin((t - h) * 21)
        i = bisect.bisect_right(s.land, t - .0); turn = 0.
        if 0 < i < len(s.land): h0, h1 = s.land[i - 1], s.land[i]; u = ease((t - h0) / (h1 - h0)) if h1 - h0 < .7 else 1 - math.exp(-(t - h0) / .15) if t < h1 - .4 else 1; g = lambda k: -(-1, 1)[s.hits[k][1]] * min(1, .0 + s.hits[k][2]); turn = (g(i - 1) * (1 - u) + g(i) * u) if h1 - h0 < .7 else g(i - 1) * (1 - u)
        elif i: turn = -(-1, 1)[s.hits[-1][1]] * math.exp(-(t - s.land[-1]) / .15)
        ya, ro, pi_ = a + rad(5.5) * turn * .8 + e[1], rad(-5.2) * (.35 * w + .65 * late) + e[0], rad(-3.5) + rad(1.5) * nod + e[2]
        O = np.array((x, y, ZC + float(s.Z(t)) - e[4])) + right(a) * (.13 * w + e[3]); f, r = fwd(ya), right(ya); cr, sr, cp, sp = math.cos(ro), math.sin(ro), math.cos(pi_), math.sin(pi_)
        z = f * cp - UP * sp; u = UP * cp + f * sp; X, Y = r * cr + u * sr, u * cr - r * sr; O = O + right(a) * (.45 * math.sin(ro)) ; return O, np.stack([X, Y, z]), a

    def foot(s, i, t):
        """heel, toe, heading of a foot: still as long as it stands"""
        F = s.feet[i]; k = bisect.bisect_right([q[0] for q in F], t) - 1; t0, p, a, _ = F[k]; h = THICK / 2; body = float(s.B(t)[2]); nxt = F[k + 1] if k + 1 < len(F) else None
        def stand(p, a, pitch):
            d = fwd(a)
            if pitch >= 0: toe = p + d * FOOT / 2 + UP * h; return toe - d * FOOT * math.cos(pitch) + UP * FOOT * math.sin(pitch), pitch
            return p - d * FOOT / 2 + UP * h, pitch
        def swivel(a, t): d = body - a if t is None else float(s.B(t)[2]) - a; return a + math.copysign(max(0, abs(d) - rad(40)), d)
        off = nxt[0] - nxt[3] if nxt else 1e9; a1 = swivel(a, None) if t <= off else swivel(a, off); far = float(np.linalg.norm(nxt[1] - p)) if nxt else 0; hi = rad(46) * min(1, far / 1.6 + .25); pre = min(.20, .55 * nxt[3]) if nxt else .2
        strike = rad(-17) * min(1., float(np.linalg.norm(p - F[k - 1][1])) / 1.6) if k else 0
        if t <= off:
            pitch = strike * (1 - ease((t - t0) / .085)) + hi * ease((t - off + pre) / pre) ** 1.3; heel, pitch = stand(p, a1, pitch); g = a1
        else:
            u = (t - off) / nxt[3]; v = soft(u) * .6 + .4 * ease(u); h0, _ = stand(p, a1, hi); s2 = rad(-17) * min(1., far / 1.6); h1, _ = stand(nxt[1], nxt[2], s2); g = a1 + (nxt[2] - a1) * v
            pitch = hi * (1 - ease(u / .62)) * (1 + .35 * math.sin(math.pi * clamp(u / .5))) + s2 * ease((u - .55) / .45); arc = math.sin(math.pi * u); heel = h0 + (h1 - h0) * v + UP * (.20 * min(1, far / 1.2 + .3) * arc ** 1.2)
            mid = s.B(t); sg = (-1, 1)[i]; heel = heel + right(float(mid[2])) * sg * .40 * arc ** 1.3 * min(1, far / 1.5 + .2)
        d = fwd(g); toe = heel + d * FOOT * math.cos(pitch) - UP * FOOT * math.sin(pitch); return heel, toe, g

    def leg(s, i, t, fr=None):
        """the middle line of a strap, evenly spaced: points, directions along it, directions across it. Its length never changes."""
        O, R, a = fr or s.frame(t); heel, toe, g = s.foot(i, t); pre = PRE[i] @ R + O; p0 = pre[-1]; c = heel - p0; cu = unit(c); f = fwd(a) * .6 + fwd(g) * .6; f = unit(f - cu * float(f @ cu)); fd = unit(toe - heel); want = LEGLEN[i] - FOOT; n_ = math.sqrt(float(c @ c)); s.slack = want - n_; lo, hi = 0., 1.9
        for _ in range(20):                                 # the knee: how far it bends, so that the leg keeps its length
            m = (lo + hi) / 2; x, y = float(np.cos(m * KNEE).mean()), float(np.sin(m * KNEE).mean())
            if want * math.hypot(x, y) > n_: lo = m
            else: hi = m
        x, y = np.cumsum(np.cos(lo * KNEE)) / len(KNEE), np.cumsum(np.sin(lo * KNEE)) / len(KNEE); q = math.hypot(x[-1], y[-1]); co, si = x[-1] / q, y[-1] / q; k = n_ / q; u, v = (x * co + y * si) * k, (y * co - x * si) * k
        P = np.r_[pre, p0 + u[:-1, None] * cu + v[:-1, None] * f, [heel, toe]]; q = np.r_[0, np.cumsum(np.sqrt((np.diff(P, axis=0) ** 2).sum(1)))]; keep = np.r_[True, np.diff(q) > 1e-7]; P, q = P[keep], q[keep]; n = ROWS[i]; w = np.linspace(0, q[-1], n); Q = np.stack([np.interp(w, q, P[:, j]) for j in range(3)], 1)
        for r in (9, 7, 4):                                 # leather has no sharp corners
            Z = np.r_[2 * Q[0] - Q[r:0:-1], Q, 2 * Q[-1] - Q[-2:-r - 2:-1]]; cs = np.cumsum(np.r_[np.zeros((1, 3)), Z], axis=0); Q = (cs[2 * r + 1:] - cs[:-2 * r - 1]) / (2 * r + 1)
        q = np.r_[0, np.cumsum(np.sqrt((np.diff(Q, axis=0) ** 2).sum(1)))]; Q = np.stack([np.interp(np.linspace(0, q[-1], n), q, Q[:, j]) for j in range(3)], 1); Q[:, 2] = np.maximum(Q[:, 2], THICK / 2)
        D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; k = np.clip((w - LENGTH[i] + LEGLEN[i]) / (LEGLEN[i] * .8), 0, 1); k = (k * k * (3 - 2 * k))[:, None]; X = R[0] * (1 - k) + right(g) * k; X = X - (X * D).sum(1)[:, None] * D; X /= np.linalg.norm(X, axis=1)[:, None]; return Q, D, X

    def look(s, t): return [f for a, f in s.looks if a <= t][-1]
    def tilt(s, t): return float(s.extra(t)[5])


# ---------- the show ----------
@lru_cache(None)
def show():
    """for each scene its watches"""
    S = STEP; out = []
    # 0-4 Camel alone: feet first, then a pose
    c = Watch('Camel', 0, S * 5.1).walk(0 - B, 4, (0, S * 1.1)).step(1.5, 0, S * .22, lead=S * .44).step(2., .0, 0, lead=.30, out=.42, toe=20).rest(2.35).pose(1.86, 9, roll=9, yaw=-10, hip=-.15, down=.05, tilt=14)
    out.append([c.ready()])
    # 4-7 Camel turns and goes away at the side; Silk comes near
    c = Watch('Camel', -1.75, 1.2).step(4., -1.75, 1.3, 75, lead=.1).step(4.5, -1.85, 1.6, 180, lead=.2).walk(5., 5, (-2.3, 1.6 + S * 5), 180).pose(-5, 3.6, roll=6, yaw=-8, hip=-.1)
    k = Watch('Silk', .95, -1.2 + S * 4.3, side=1).walk(4., 3, (.25, -1.2 + S * 1.1)).step(5.5, .05, -1.2 + S * .2, lead=S * .44).step(6., 0, -1.2, lead=.28, out=.42, toe=20).rest(6.35).pose(5.86, 9, roll=-8, yaw=9, hip=.02, down=.05, tilt=-22)
    out.append([c.ready(), k.ready()])
    # 7-10 two in step, a mirror
    two = []
    for f, x, y, g in (('Tartan', -1.17, -.15, 1), ('Linen', 1.17, .5, -1)):
        w = Watch(f, x * 1.25, y + S * 3.2, side=0).walk(6.5, 2, (x * 1.06, y + S * 1.2)).step(7.5, x, y + S * .25, lead=S * .44).step(8., x, y, lead=.28, out=.38, toe=18).rest(8.35).pose(7.86, 8.62, roll=8.5 * g, yaw=-10 * g, hip=-.09 * g - .05, down=.05, tilt=12 * g).pose(8.72, 9.25, down=.075, fast=.18)
        w.step(9., x, y + .05, 80 * g, lead=.1).step(9.5, x * 1.02, y + .45, 180 * g, lead=.25).walk(10., 2, (x * 1.06, y + .45 + S * 2), 180 * g); two.append(w.ready())
    out.append(two)
    # 10-14 three; the one in the middle is late
    three = []
    for f, x, y, g in (('Denim', -1.88, 1.5, 1), ('Corduroy', 0, -.5, 0), ('Flannel', 1.88, 1.5, -1)):
        w = Watch(f, x * 1.1, y + S * 3.2 + S, side=1).walk(9.5, 3, (x * 1.03, y + S * 1.2)).step(11., x, y + S * .25, lead=S * .44).step(11.5, x, y, lead=.28, out=.38, toe=18).rest(11.85)
        if g: w.pose(11.36, 12.1, roll=7.5 * g, yaw=-9 * g, hip=-.08 * g - .05, down=.05).pose(12.22, 12.75, down=.075, fast=.18).step(12.5, x, y + .05, 80 * g, lead=.1).step(13., x * 1.01, y + .45, 180 * g, lead=.25).walk(13.5, 3, (x * 1.03, y + .45 + S * 3), 180 * g)
        else:
            w.pose(11.36, 12.5, roll=8, yaw=-7, hip=-.14, down=.05).pose(12.56, 12.78, yaw=-34, roll=-3, pitch=3, fast=.13).pose(12.84, 13.02, yaw=34, roll=3, pitch=3, fast=.13).pose(12.94, 13.12, down=.20, pitch=6, fast=.17)
            w.step(13.25, x, y + .1, -85, lead=.1).step(13.5, x, y + .5, -180, lead=.2).walk(13.75, 4, (0, y + .5 + .95 * 4), -180, P=.25)
        three.append(w.ready())
    out.append(three)
    # 14-18 all seven in a V; 18-21 they go into one line behind the first and become one; then it stands
    V = [('Camel', 0, 0), ('Silk', -1.55, 2.6), ('Tartan', 1.55, 2.6), ('Linen', -2.75, 5.5), ('Denim', 2.75, 5.5), ('Corduroy', -3.85, 8.6), ('Flannel', 3.85, 8.6)]; seven = []
    for n, (f, x, y) in enumerate(V):
        w = Watch(f, x, y + S * 4.2, side=1).walk(13.5, 4, (x, y + S * 1.2)).step(15.5, x, y + S * .25, lead=S * .44).step(16., x, y, lead=.30, out=.42, toe=20).rest(16.35); g = -1 if x > 0 else 1
        if not n:
            w.pose(15.86, 18.4, roll=9, yaw=-10, hip=-.15, down=.05, tilt=14)
            for m in range(1, 7): w.pose(18.97 + m * .25, 19.01 + m * .25, pitch=4.5, down=-.02, roll=2.5 * (-1) ** m, fast=.10); w.looks.append((19. + m * .25, NAMES[m]))
            w.looks.append((20.75, 'Camel')); w.pose(20.86, 99, roll=9, yaw=-10, hip=-.15, down=.05, tilt=14); w.pose(21.6, 99, tilt=-16, roll=-1.2, fast=1.3)
        else:
            w.pose(15.86, 17.95, roll=8 * g, yaw=-9 * g, hip=-.09 * g - .05, down=.05, tilt=12 * g); end = 19. + n * .25; w.show = (-9, end); m = 4 + n; lane = ease
            for j in range(1, m + 1): u = j / m; q = 1 - ease(u * 1.35); w.step(18. + j * .25, x * q, y + (.95 - y) * (.25 * u + .75 * u ** 1.3), lead=None if j < m else .25, loud=.55)
        seven.append(w.ready())
    out.append(seven); return out


def scene(t): return bisect.bisect_right(CUTS, t) - 1
def cast(t): return [w for w in show()[scene(t)] if w.show[0] <= t < w.show[1]]


def steps():
    """every foot that is heard: second, leg, how loud, where (x), which scene"""
    o = []
    for n, S in enumerate(show()):
        for w in S: o += [(t, i, v, float(p[0]), n, w.face) for t, i, v, p in w.hits if max(CUTS[n], 0) - 1e-6 <= t < min(CUTS[n + 1], T['end'])]
    return sorted(o)


# camera: second -> eye, where it looks, dots for one unit at the distance one
def follow(t): return float(show()[0][0].B(t)[1])
F0 = 2600.
def camera(t):
    """eye, target, focal length in dots; the picture stands upright"""
    n = scene(t); mix = lambda P, q=soft: _keys(P, t, q)
    if n == 0:
        y = follow(t); u = soft((t - .85) / 1.05); low_, hi_ = (np.array((1.35, y - 4.6, .40)), np.array((.10, y, .52))), (np.array((.0, -10.1, 2.9)), np.array((0., 0., 3.34))); return low_[0] * (1 - u) + hi_[0] * u, low_[1] * (1 - u) + hi_[1] * u, F0
    if n == 1: return *mix([(4., (-.9, -13.2, 2.3), (-.42, 0, 2.75)), (6., (.45, -9.9, 2.9), (.0, 0, 2.78)), (7., (.45, -9.9, 2.9), (.0, 0, 2.78))]), F0
    if n == 2: return *mix([(7., (-.8, -13.2, 1.5), (0, 0, 2.75)), (8., (-.25, -12.3, 2.0), (0, 0, 2.72)), (10., (.35, -12.3, 2.1), (0, 0, 2.72))]), F0
    if n == 3: return *mix([(10., (.9, -14.8, 3.6), (0, 0, 2.6)), (11.5, (.2, -13.9, 3.6), (0, 0, 2.5)), (14., (-.2, -13.9, 3.6), (0, 0, 2.5))]), F0
    end, v = ((.0, -10.1, 2.9), (0., 0., 3.34)), ((0., -7.0, 7.4), (0, .0, 4.55)); f = F0 + (1560. - F0) * (1 - soft((t - 18.) / 1.6)); return *mix([(14., (-.7, -8.4, 6.0), (0, .8, 3.9)), (16., *v), (18., *v), (19.6, *end), (99., *end)]), f      # near, with a wide lens: the first one is large, no head is cut


def _keys(P, t, q):
    for a, b in zip(P, P[1:]):
        if t <= b[0]: u = q((t - a[0]) / (b[0] - a[0])); return [np.array(a[i], float) * (1 - u) + np.array(b[i], float) * u for i in (1, 2)]
    return [np.array(P[-1][i], float) for i in (1, 2)]


def project(Q, cam):
    e, a, f = cam; d = unit(a - e); r = unit(np.cross(d, UP)); u = np.cross(r, d); q = np.asarray(Q) - e; z = q @ d; return np.stack([W / 2 + f * (q @ r) / z, H / 2 - f * (q @ u) / z, z], -1)


def half(i, s):
    """half the width of the strap at s (from the case on)"""
    L = LENGTH[i]; p = L - LEGLEN[i]; u = np.clip((s - p * .25) / (p * .9), 0, 1); w = .475 - .135 * u * u * (3 - 2 * u); w = w - .045 * np.clip((s - p) / LEGLEN[i], 0, 1); e = L - s
    return w * np.sqrt(np.maximum(.002, 1 - (1 - np.minimum(1, e / .30)) ** 2.2)) if i == 0 else w * np.where(e < .05, .96, 1.)


def clock(t): s = 10 * 3600 + 8 * 60 + 41 + t; return f'{int(s // 3600)}:{int(s // 60) % 60:02d}:{s % 60:07.4f}'
