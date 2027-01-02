"""marks.py: the logo ideas without letters, as exact flat shapes. 480 wide, 0,0 = the middle, y goes UP. Used by the flat sheets, the SVG files and Blender (wow_logo.py).
A mark is a list of steps (on, kind, data): on = True paints, False cuts away. kind: 'disc' (x, y, r), 'poly' points, 'line' (points, width)."""
import math
import numpy as np

T2 = 2 * math.pi
at = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a)))
arc = lambda x, y, r, a0, a1, n=120: [(x + r * math.sin(a), y + r * math.cos(a)) for a in np.radians(np.linspace(a0, a1, n))]


def turn(P, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [(x * c + y * s, -x * s + y * c) for x, y in P]


# ---- one endless line ----
def round_off(P, w=14.):
    """a closed line with softer turns: every point becomes the mean of its neighbours along the line"""
    n = len(P); C = np.r_[P, P[:1]]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; q = np.linspace(0, s[-1], n, endpoint=False); Q = np.stack([np.interp(q, s, C[:, i]) for i in (0, 1)], 1); f = np.fft.fftfreq(n, s[-1] / n); return np.fft.ifft(np.fft.fft(Q, axis=0) * np.exp(-2 * (np.pi * f * w) ** 2)[:, None], axis=0).real


def knot(p=3, q=8, a=98., b=54., n=4800, pts=None):
    """a closed line: p times round, q petals. Gives the points and where it goes over (+1) and under (-1), always in turn"""
    t = np.linspace(0, T2, n, endpoint=False); r = a + b * np.cos(q * t); P = np.stack([r * np.sin(p * t), r * np.cos(p * t)], 1) if pts is None else pts; P = round_off(P)
    k = 6; C = []; S = P[::k]; m = len(S); A, B = S, np.roll(S, -1, 0); d = B - A
    for i in range(m):
        j = np.arange(i + 2, m if i else m - 1); w = A[j] - A[i]; den = d[i, 0] * d[j, 1] - d[i, 1] * d[j, 0]; den = np.where(np.abs(den) < 1e-9, 1e-9, den); u = (w[:, 0] * d[j, 1] - w[:, 1] * d[j, 0]) / den; v = (w[:, 0] * d[i, 1] - w[:, 1] * d[i, 0]) / den
        for g in np.flatnonzero((u >= 0) & (u < 1) & (v >= 0) & (v < 1)): C.append(((i + u[g]) * k, (j[g] + v[g]) * k))
    E = sorted([(x, c) for c, xy in enumerate(C) for x in xy]); return P, [(x, 1 if i % 2 else -1) for i, (x, c) in enumerate(E)]


def cut_line(P, X, gap):
    """the pieces of the line that can be seen: it stops where it goes under"""
    n = len(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]; L = s[-1]; at_ = lambda d: np.stack([np.interp(d % L, s, np.r_[P[:, k], P[0, k]]) for k in (0, 1)], 1); U = [np.interp(x, range(n + 1), s) for x, o in X if o < 0]
    return [at_(np.linspace(a + gap, (b if b > a else b + L) - gap, 90)) for a, b in zip(U, U[1:] + U[:1])]


def three(r=(156., 106., 56.), top=0.):
    c = r[0]; return [(1 - i % 2, 'disc', (0, c - top * i - q, q)) for i, q in enumerate(r)]


def petal(r0, r1, w, n=60, k=.5):
    q = np.linspace(0, 1, n); f = np.sin(np.pi * q ** (math.log(.5) / math.log(k))); s = r0 + (r1 - r0) * q; return [(w / 2 * a, b) for a, b in zip(f, s)] + [(-w / 2 * a, b) for a, b in zip(f[::-1], s[::-1])]


def twelve(now=1, out=16.):
    return [(1, 'poly', turn(petal(34, 146, 46, k=.60), k * 30)) for k in range(12) if k != now] + [(1, 'poly', turn(petal(34 + out, 146 + out, 46, k=.60), now * 30))]


def spring(turns=4.25, r0=26., R=150., w=10.):
    t = np.linspace(0, 1, 900); r = r0 + (R - r0) * t; a = 360 * turns * t; e = a[-1]; return [(1, 'line', ([at(x - e + 60, y) for x, y in zip(a, r)], w)), (1, 'disc', (0, 0, 17)), (1, 'disc', (*at(60, R), 11))]


def leaf_at(u, v, R=206., foot=(0., -76.), tilt=0.):
    """a point of the ginkgo leaf: u -1 .. 1 from the left side to the right side, v 0 .. 1 from the foot to the edge"""
    u, v = np.asarray(u, float), np.asarray(v, float); f = 1 - .40 * np.exp(-(np.abs(u) / .085) ** 1.3) + .010 * np.cos(u * 17); f = f * (1 - np.abs(u) ** 14 * .16) * (1 - .04 * u ** 2)
    r = R * f * v; t = np.radians(tilt + u * (20 + 62 * v ** .8)); return foot[0] + r * np.sin(t), foot[1] + r * np.cos(t)


def ginkgo(veins=9, w=5., lean=-16.):
    q = np.linspace(0, 1, 60); u = np.linspace(-1, 1, 500); P = list(zip(*leaf_at(-1, q))) + list(zip(*leaf_at(u, 1))) + list(zip(*leaf_at(1, q[::-1]))); s = np.linspace(0, 1, 40); M = [(1, 'poly', P), (1, 'taper', ([(30 * k ** 2, -66 - 92 * k) for k in s], 12., 8.5))]
    for k in range(1, veins + 1): x = -1 + 2 * k / (veins + 1); abs(x) > .02 and M.append((0, 'taper', (list(zip(*leaf_at(x, np.linspace(.36, .92, 40)))), w * .5, w)))
    return [(o, k, [(x + 8, y + 6) for x, y in turn(d, lean)] if k == 'poly' else ([(x + 8, y + 6) for x, y in turn(d[0], lean)], *d[1:])) for o, k, d in M]


def sun(n=24, R=156., gap=(66, 78), cut=(100, 7.)):
    a = np.linspace(0, T2, 2880, endpoint=False); e = R - 13 + 13 * np.abs(np.cos(a * n / 2)) ** .8; M = [(1, 'poly', [(r * math.sin(x), r * math.cos(x)) for x, r in zip(a, e)])]
    for k in range(n): M.append((0, 'taper', ([at((k + .5) * 360 / n, r) for r in (cut[0], R)], .8, cut[1])))
    return M + [(0, 'disc', (0, 0, gap[1])), (1, 'disc', (0, 0, gap[0]))]


LINE = dict(q=7, p=3, a=95., b=58.); BEAD = (360 / 7, 0, 18.)      # the bead: angle, distance, size
SKY = dict(R=172., m=64., mx=49., my=-22., cy=-50., h=106., hx=93., hy=-164.); SKY = {k: v * .91 for k, v in SKY.items()}; STARS = [(-58, 16, 9.2), (-95, -30, 5.6), (-20, 55, 5.6)]


def bead(P): d = np.array(at(BEAD[0], 1.)); return P[np.argmax(P @ d)]


def one_line(w=13., gap=15., **k):
    k = k or LINE; P, X = knot(**k); x, y = bead(P); r = BEAD[2]; return [(1, 'line', (c, w)) for c in cut_line(P, X, gap)] + [(0, 'disc', (x, y, r + 5)), (1, 'disc', (x, y, r))]


def window(gap=9.):
    """the opening for the moon in a fine watch: a round sky, two hills cut into it from below"""
    s = SKY; hill = lambda on, g=0.: [(on, 'disc', (q * s['hx'], s['hy'], s['h'] + g)) for q in (-1, 1)]; low = [(-300, s['hy'] + 30), (300, s['hy'] + 30), (300, -400), (-300, -400)]
    return [(1, 'disc', (0, s['cy'], s['R'])), (0, 'disc', (s['mx'], s['my'], s['m']))] + hill(1, gap) + hill(0) + [(0, 'ring', (0, s['cy'], s['R'], 420)), (0, 'poly', low)] + [(0, 'disc', q) for q in STARS]


ALL = dict(moon=window(), ginkgo=ginkgo(), noon=three((156, 110, 60)), twelve=twelve(), line=one_line(), spring=spring(3.25, 34, 150, 12), crown=sun(20), line_b=one_line(q=7, p=3, a=104., b=47.), line_c=one_line(q=5, p=2, a=92., b=59.))
