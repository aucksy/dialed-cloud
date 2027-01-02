"""the paper strip of the weather writer, unrolled: once round the drum = 36 hours, blue print, the violet ink line of the temperature.   python info_barograph_prep.py <look> <folder>"""
import sys
from info_b5_draw import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); Q, W, H = 3, 1332, 144; w, h = W * Q, H * Q
PAPER, GRID, PEN = [(rgb(a), rgb(b), rgb(c)) for a, b, c in (('#fbf6e8', '#2f74c4', '#5a1fa8'), ('#f7eedd', '#c2562c', '#12326e'), ('#eef4f0', '#1f8a68', '#a3182c'), ('#f6e9ea', '#a84a78', '#1d2a5c'))][look]
v = (np.arange(w) + .5) / Q - W / 2; u = H / 2 - (np.arange(h) + .5) / Q; X, Y = np.meshgrid(v, u); hx = lambda t: (t - 12) * W / 36                             # hour t -> place; 12 o'clock is the front
T = [(-6, 16), (-3, 14.6), (0, 15), (3, 14.2), (5, 14), (7, 16), (8.5, 19), (10.15, 21), (12, 22.6), (13.6, 23.3), (15, 24), (16.6, 23.4), (18, 21), (20, 18.4), (22, 17), (24, 16), (27, 14.8), (30, 14.6)]
from numpy import interp
def temp(t): q = np.linspace(-6, 30, 1441); z = blur(interp(q, [a for a, b in T], [b for a, b in T]), 14, mode='nearest'); return interp(t, q, z)
ty = lambda c: (c - 12.6) / 13.2 * (H - 38) - H / 2 + 27                                                   # temperature -> height
if __name__ == '__main__':
    G, K, V = Ink(Q, W, H), Ink(Q, W, H), Ink(Q, W, H); bow = lambda y: 5.5 * (y / 60) ** 2
    for c in range(12, 27):
        if -H / 2 + 22 < ty(c) < H / 2 - 5: G.line([(-W / 2, ty(c)), (W / 2, ty(c))], 1.5 if c % 5 == 0 else .7)
    KIT = 'kit' in sys.argv or os.environ.get('GITHUB_REF_NAME', '').startswith('model/b1')      # for the watch: only the paper with the lines that lie; all that turns with the drum is drawn by the watch
    for t in () if KIT else np.arange(-6, 30.01, .5): ys = np.linspace(-H / 2 + 23, H / 2 - 5, 14); G.line([(hx(t) + bow(y), y) for y in ys], 1.6 if t % 2 == 0 else .7)
    for y in (-H / 2 + 23, H / 2 - 5): G.line([(-W / 2, y), (W / 2, y)], 1.6)
    for t in () if KIT else range(-6, 30, 2): K.text(str(t % 24), hx(t) + 4, -H / 2 + 11, 22, 'jost_600')
    R = np.random.default_rng(2); q = np.linspace(-5.5, 29.5, 2600); y = ty(temp(q)) + .9 * blur(R.standard_normal(2600), 5) * 3 ** .5; V.line(list(zip([hx(a) + bow(b) for a, b in zip(q, y)], y)), 3.1)
    V.text('24°', hx(15) + 4, ty(24) - 19, 27, 'jost_600'); V.text('14°', hx(5) + 2, ty(14) + 21, 27, 'jost_600')
    f1 = np.hstack([fibres(max(w, 1500), 3, 5000)[:h, :w]]); paper = PAPER * (1 + .012 * cloud((h, w), 300, 1)[..., None] + .012 * cloud((h, w), 6, 2, n=3)[..., None]) - .04 * f1[..., None]; a = lay(paper, GRID, bite(G.out(), 3, .1, 4) * .62); a = lay(a, GRID * .75, bite(K.out(), 4, .1, 4) * .95); a = a if KIT else lay(a, PEN, bite(V.out(), 5, .14, 5) * .96); save(a, f'{out}/strip{"_kit" if KIT else ""}.png')
    json.dump(dict(y=float(ty(temp(10.15)))), open(f'{out}/pen.json', 'w'))
