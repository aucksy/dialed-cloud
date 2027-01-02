"""koi.py: a koi fish from above, painted. koi(size, bend, seed, patch, spot) -> float RGBA picture (head up)"""
import numpy as np
from scipy import ndimage as nd


def koi(H=720, bend=.35, seed=1, body=(252, 244, 234), patch=(240, 84, 30), spot=(28, 26, 32)):
    W = int(H * .62); y, x = np.mgrid[0:H, 0:W].astype(np.float32); x = (x - W / 2) / H; y = y / H; g = np.random.default_rng(seed); sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    t = np.linspace(0, 1, 400); sx = bend * (.115 * t ** 1.9 - .012 * np.sin(t * 6.3)) - .03 * bend; sy = .05 + .81 * t; dx, dy = np.gradient(sx), np.gradient(sy); L = np.hypot(dx, dy); nx, ny = dy / L, -dx / L
    d = np.full(x.shape, 9., np.float32); i = np.zeros(x.shape, np.int32)
    for j in range(400): e = (x - sx[j]) ** 2 + (y - sy[j]) ** 2; m = e < d; d[m] = e[m]; i[m] = j
    d = np.sqrt(d); T = t[i]; S = (x - sx[i]) * nx[i] + (y - sy[i]) * ny[i]; end = (y > sy[-1]) & (T > .995)
    w = .082 * np.interp(T, [0, .012, .03, .06, .10, .16, .26, .38, .55, .70, .80, .86, .93, 1], [.30, .44, .56, .68, .79, .90, 1., .99, .80, .50, .28, .17, .07, .0]); w = np.where(T < .10, .082 * .79 * np.sqrt(np.maximum(1 - ((.10 - T) / .10) ** 2, 0)) ** .9, w); nz = lambda s, k: (lambda q: (q - q.min()) / (np.ptp(q) + 1e-6))(nd.gaussian_filter(np.random.default_rng(k).normal(size=(H // 4, W // 4)), s))
    up = lambda q: nd.zoom(q, (H / q.shape[0], W / q.shape[1]), order=1)[:H, :W]; n1, n2 = up(nz(13, seed)), up(nz(5, seed + 9)); rgb = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    def over(c, a): nonlocal rgb, al; a = np.clip(a, 0, 1); o = a + al * (1 - a); rgb = np.where(o[..., None] > 1e-4, (np.asarray(c, np.float32) * a[..., None] + rgb * (al * (1 - a))[..., None]) / np.maximum(o, 1e-4)[..., None], rgb); al = o
    white, red, ink = (np.array(c, np.float32) for c in (body, patch, spot)); pf = np.clip(sm(.53, .575, n1 + .13 * np.sin(T * 15 + seed)), 0, 1)
    # fins: fans of soft rays
    def fan(cx, cy, a0, a1, r, side, base=.0):
        u, v = x - cx, y - cy; R = np.hypot(u, v); A = np.degrees(np.arctan2(u * side, -v)); m = np.clip((A - a0) / (a1 - a0), 0, 1); inside = sm(a0 - 3, a0 + 3, A) * (1 - sm(a1 - 3, a1 + 3, A)); edge = r * (.80 + .20 * np.sin(np.pi * m) + .035 * np.sin(m * 50)); a = inside * (1 - sm(edge * .93, edge, R)) * (.62 + .15 * np.cos(m * np.pi * 17) + .05 * np.cos(m * 90)) * np.interp(R / r, [0, .2, 1], [1, .95, .62]); over(white * .4 + np.array([255, 240, 226]) * .6, a)
    for s_ in (-1, 1): j = 105; fan(sx[j] + s_ * .055, sy[j], 78, 148, .175, s_); j = 235; fan(sx[j] + s_ * .035, sy[j], 105, 160, .085, s_)
    # tail: two long lobes
    ex, ey = sx[330], sy[330]; tx, ty = sx[-1] - sx[330], sy[-1] - sy[330]; q = np.arctan2(tx, ty)
    for s_ in (-1, 1):
        u = (x - ex) * np.cos(q) - (y - ey) * np.sin(q); v = (x - ex) * np.sin(q) + (y - ey) * np.cos(q); k = np.clip(v / .24, 0, 1); mid = s_ * (.010 + .100 * k ** 1.15 - .016 * k ** 3); wd = .009 + .042 * np.sin(np.pi * np.clip(k, 0, 1) ** .72) ** 1.1 * (1 - .25 * k); l = (u - mid) / wd; a = (1 - sm(.80, 1.02, np.abs(l))) * (v > 0) * (k < 1) * (.66 + .13 * np.cos(l * 15 + k * 3) + .05 * np.cos(l * 34)) * np.interp(k, [0, .3, .8, 1], [1, .92, .6, .15]); over(white * .4 + np.array([255, 236, 220]) * .6, a)
    # the body: round, with scales
    a = (1 - sm(w - .0035, w + .0015, np.abs(S))) * (T < .94) * (d < np.maximum(w, .0) + .0015) * (y > sy[0]); f = np.clip(np.abs(S) / np.maximum(w, 1e-4), 0, 1); sh = .60 + .40 * np.sqrt(1 - f ** 2 * .96); cu, cv = T * 46, S * 52 / (.62 + .38 * np.sin(np.pi * np.clip(T, .2, .9))); row = np.floor(cu); fu = cu - row; fv = (cv + .5 * (row % 2)) % 1 - .5; sc = 1 - .20 * sm(.50, .92, np.hypot(1 - fu - .12, fv * 1.55)) * sm(.17, .24, T) * (1 - sm(.80, .90, T)); c = white * (1 - pf[..., None]) + red * pf[..., None]; bl = sm(.70, .74, n2) * sm(.2, .3, T); c = c * (1 - bl[..., None]) + ink * bl[..., None]
    head = sm(.155, .165, T) - sm(.165, .185, T); c = c * (1 - .22 * head[..., None]); over(c * (sh * sc)[..., None] + 255 * .16 * np.exp(-((S / np.maximum(w, 1e-4) + .30) / .20) ** 2)[..., None] * (T > .03)[..., None], a)
    fin = (1 - sm(.0035, .0065, np.abs(S + .012 * np.sin((T - .3) * 9)))) * sm(.30, .34, T) * (1 - sm(.60, .66, T)); over(white * .92, fin * .8)
    for s_ in (-1, 1): j = 34; e = np.hypot(x - sx[j] - s_ * .046, (y - sy[j]) * .8); over(ink, 1 - sm(.0065, .0095, e)); u = np.hypot(x - sx[j] - s_ * .046 + .002, y - sy[j] + .002); over(white, (1 - sm(.0015, .0028, u)) * .9)
    return np.dstack([np.clip(rgb, 0, 255), al * 255]).astype(np.uint8)


if __name__ == '__main__':
    from PIL import Image
    A, B = Image.fromarray(koi(bend=1.5, seed=4)), Image.fromarray(koi(bend=-1.4, seed=21)); o = Image.new('RGB', (900, 720), (7, 68, 61)); o.paste(A, (0, 0), A); o.paste(B, (450, 0), B); o.save('../../../tmp/wow/koi.jpg')
