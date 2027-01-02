"""the red clay court: brushed in round lines, white tape lines under a little dust, slides and ball marks. 1440 px + the height of the brush lines"""
from info_w3_prepkit import *
look, out = arg(); C = [('#c9653a', '#a84a28', '#e39a6c'), ('#3f7f63', '#2c6650', '#7fb39a'), ('#4b78a8', '#345f8e', '#8fb0d0'), ('#b9826a', '#9a6550', '#dcb49c')][look]; a, b, c = map(hexa, C)
wob = 3.2 * nz(46) + 1.2 * nz(14); q = 8.; el = lambda cx, cy, kx: np.hypot((X - cx) * kx, Y - cy); d1, d2 = el(0, 262, 1.35), el(0, -262, 1.35); d = np.minimum(d1, d2) + wob; ph = d / 2.35 * 2 * np.pi; fine = np.sin(ph) * (.55 + .45 * nz((9, 9))) + .5 * nz(.9) + .35 * nz(.5); broad = np.sin(d / 23 * np.pi)
h = .5 + .11 * fine; g = mixc(b, a, .62 + .10 * broad + .10 * fb(80) + .085 * fine); g = mixc(g, c, .16 * st(.5, 1.6, fb(26)) + .05 * np.clip(nz(.45), 0, 3))
T = np.zeros_like(X); r = np.random.default_rng(5)
def stroke(x, y, an, L, w, k):
    global T; s, co = np.sin(np.radians(an)), np.cos(np.radians(an)); u, v = (X - x) * s + (Y - y) * co, (X - x) * co - (Y - y) * s; f = np.clip(u / L + .5, 0, 1); T = np.maximum(T, k * st(w, w * .55, np.abs(v) + .5 * np.abs(nz(1.5, 9))) * st(-L / 2 - 1, -L / 2 + 3, u) * st(L / 2 + 1, L / 2 - 2, u) * (.35 + .65 * f))
for i in range(30): s = r.choice((-1, 1)); stroke(r.normal(0, 52), s * r.uniform(176, 214), r.choice((90, -90)) + r.normal(0, 24), r.uniform(7, 24), r.uniform(1.5, 2.6), r.uniform(.35, .8))
for i in range(16): s = r.choice((-1, 1)); stroke(r.uniform(-76, 76), s * r.uniform(122, 172), r.normal(0, 14) + 180 * (s < 0), r.uniform(4, 7), 1.3, .8)
g = mixc(g, b * .82, T * .75); h -= .18 * T; L = np.zeros_like(X); lw = 1.75
for x in (-108, 108, -81, 81): L = np.maximum(L, st(lw, lw - .5, np.abs(X - x)) * (np.abs(Y) < 219 + lw))
for y in (-219, 219): L = np.maximum(L, st(2.3, 1.8, np.abs(Y - y)) * (np.abs(X) < 108 + lw))
for y in (-118, 118): L = np.maximum(L, st(lw, lw - .5, np.abs(Y - y)) * (np.abs(X) < 81))
L = np.maximum(L, st(lw, lw - .5, np.abs(X)) * (np.abs(Y) < 118)); dust = np.clip(.10 + .22 * st(.2, 1.3, nz(7)) + .18 * st(.3, 1.5, nz(1.2)) + .5 * T, 0, .8); g = mixc(g, hexa('#fffaf0'), L * (1 - dust)); h += .12 * L
save(f'{out}/ground.png', g); Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(f'{out}/height.png')
