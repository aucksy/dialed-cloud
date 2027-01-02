"""ads.cloth: seven cloths, woven thread by thread with numpy. Each gives an array (length, width, 4): linear colour and height 0..1.
One unit = the radius of the dial (about 2 cm); WIDE x LONG units, S dots for one unit. Row 0 lies at the case."""
import numpy as np
S, WIDE, LONG = 640, 1.2, 7.2; NW, NL = int(WIDE * S), int(LONG * S)
lin = lambda h: np.array([(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))], np.float32)
V, U = np.meshgrid((np.arange(NL) + .5) / S, (np.arange(NW) + .5) / S - WIDE / 2, indexing='ij'); V, U = V.astype(np.float32), U.astype(np.float32)


def noise(seed, su, sv, ang=0.):
    """soft noise, mean 0, spread 1; su, sv = how wide its clouds are across and along (units)"""
    r = np.random.default_rng(seed).standard_normal((NL, NW)).astype(np.float32); fv, fu = np.fft.fftfreq(NL, 1 / S)[:, None], np.fft.rfftfreq(NW, 1 / S)[None]; c, s = np.cos(ang), np.sin(ang); a, b = fu * c + fv * s, -fu * s + fv * c
    k = np.exp(-2 * np.pi ** 2 * ((a * su) ** 2 + (b * sv) ** 2)); o = np.fft.irfft2(np.fft.rfft2(r) * k, s=(NL, NW)).astype(np.float32); return (o - o.mean()) / o.std()


def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def weave(pu, pv, over, n, step, seed, slub=.12, wob=.12):
    """threads along the strap (warp) go over `over` of `n` threads across it (weft). -> height, is the warp on top, number of each thread"""
    u = U + noise(seed, .02, .30) * pu * wob; v = V + noise(seed + 1, .30, .02) * pv * wob; i, j = np.floor(u / pu).astype(int), np.floor(v / pv).astype(int); a, b = u / pu - i - .5, v / pv - j - .5
    rnd = np.random.default_rng(seed + 2); wa, we = rnd.normal(0, 1, 4096), rnd.normal(0, 1, 4096); fa, fe = np.maximum(.78, 1 + slub * (wa[i % 4096] * .6 + noise(seed + 3, .006, .35))), np.maximum(.78, 1 + slub * (we[j % 4096] * .6 + noise(seed + 4, .35, .006)))
    q = (v / pv + i * step) % n; top = smooth(q, 0, .7) * (1 - smooth(q, over, over + .7)); q2 = (u / pu * 1. + j * 0) ; ha = np.sqrt(np.clip(1 - (2.1 * a / fa) ** 2, 0, 1)) * (.30 + .70 * np.sin(np.pi * np.clip(q / (over + .7), 0, 1)) ** .6 * top)
    he = np.sqrt(np.clip(1 - (2.1 * b / fe) ** 2, 0, 1)) * (.30 + .62 * (1 - top)); return np.maximum(ha, he).astype(np.float32), ha >= he, i, j


def out(col, h): return np.dstack([np.clip(col, 0, 1), np.clip(h, 0, 1)]).astype(np.float32)
mix = lambda a, b, k: a + (b - a) * (k[..., None] if np.ndim(k) else k)


def camel():
    """suede: short soft hair, brushed this way and that"""
    hair = .55 * noise(1, .0025, .011, .5) + .45 * noise(2, .0022, .008, -.35); pile = noise(3, .010, .016); brush = noise(4, .10, .22, .4); cloud = noise(5, .30, .6)
    k = np.clip(.5 + .085 * hair + .05 * pile + .10 * np.tanh(brush * 1.3) + .04 * cloud, 0, 1); return out(mix(lin('#875831'), lin('#d9a771'), k), .5 + .13 * hair + .12 * pile)


def silk():
    """satin: long fine threads that shine, a few soft waves in it"""
    fine = noise(11, .0022, .16); wave = noise(13, .085, .30, .5) + .6 * noise(14, .05, .20, -.35); k = np.clip(.5 + .06 * fine + .05 * wave, 0, 1)
    return out(mix(lin('#03402d'), lin('#0c8560'), k), .5 + .012 * fine + .13 * wave)


def tartan():
    """wool, 2 over 2; the same colours along and across"""
    p = .0195; h, top, i, j = weave(p, p, 2, 4, 1, 21, .10, .22); plum, navy, deep, gold, teal = map(lin, ('#6b2f63', '#2b3156', '#2a1337', '#e0b04e', '#2d5668'))
    def sett(n):
        n = (n + 2048 + 21) % 42; c = np.zeros(n.shape + (3,), np.float32)
        for a, b, q in ((0, 15, plum), (15, 17, deep), (17, 26, navy), (26, 28, teal), (28, 37, navy), (37, 39, deep), (39, 42, plum)): c[(n >= a) & (n < b)] = q
        c[n == 7] = gold; return c
    c = np.where(top[..., None], sett(i), sett(j)); fuzz = noise(25, .0028, .006, .7); c = c * np.clip(.52 + .62 * h + .10 * fuzz, .2, 1.4)[..., None]; return out(c * 1.12, .62 * h + .05 * fuzz + .1)


def linen():
    """linen: threads of uneven strength, over and under"""
    p = .0225; h, top, i, j = weave(p, p * 1.06, 1, 2, 1, 31, .30, .30); t = np.random.default_rng(33).normal(0, 1, (2, 4096)); k = np.where(top, t[0][i % 4096], t[1][j % 4096]); c = mix(lin('#cdbf9f'), lin('#f4ecd8'), np.clip(.55 + .17 * k + .05 * noise(34, .003, .003), 0, 1)) * np.clip(.50 + .62 * h, 0, 1.1)[..., None]; return out(c, .8 * h + .06 * k)


def denim():
    """denim: 3 blue threads over one white one, the lines run askew; worn along the edges"""
    p = .0200; h, top, i, j = weave(p, p, 3, 4, 1, 41, .18, .20); t = np.random.default_rng(43).normal(0, 1, 4096)[i % 4096]; streak = noise(44, .012, .9); worn = np.clip(.02 + .14 * noise(45, .12, .18) + .20 * t + .07 * streak + .28 * smooth(np.abs(U), .24, .40) - .02, 0, 1) + .22 * smooth(h, .80, 1.)
    c = np.where(top[..., None], mix(lin('#16306b'), lin('#7c9dd0'), np.clip(worn, 0, 1)), lin('#8f9db4') * .55); return out(c * np.clip(.42 + .68 * h, 0, 1.15)[..., None], .85 * h)


RIB = .088
def corduroy():
    """velvet ribs along the strap (the ribs themselves are real shape, see cat3d)"""
    a = np.abs(((U / RIB) + .5) % 1 - .5) * 2; hair = noise(51, .0035, .0045); tick = noise(52, .016, .0045); k = np.clip(.56 + .10 * hair + .09 * tick + .05 * noise(53, .12, .3), 0, 1); deep = 1 - .80 * smooth(a, .55, .98); return out(mix(lin('#6e2710'), lin('#cf622c'), k) * deep[..., None], .5 + .10 * hair + .12 * tick)


def flannel():
    """flannel: a soft napped wool, its weave nearly gone, many greys in each thread"""
    p = .0225; h, top, i, j = weave(p, p, 2, 4, 1, 61, .12, .25); f = .6 * noise(62, .0026, .010, .8) + .6 * noise(63, .0026, .010, -.6); cloud = noise(64, .05, .05); k = np.clip(.5 + .13 * f + .05 * cloud + .16 * (h - .6) + .05 * np.where(top, 1, -1), 0, 1); return out(mix(lin('#3c3b40'), lin('#a3a1a5'), k), .34 * h + .13 * f + .25)


CLOTH = dict(Camel=camel, Silk=silk, Tartan=tartan, Linen=linen, Denim=denim, Corduroy=corduroy, Flannel=flannel)
def small(a, k):
    """k times coarser, each dot the middle of k x k (so nothing flickers far away)"""
    h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, 4).mean((1, 3)) if k > 1 else a


if __name__ == '__main__':                                  # python ads/cloth.py out.jpg: a look at all seven
    import sys, time, cv2
    o = []
    for n, f in CLOTH.items(): t = time.time(); a = f(); print(n, round(time.time() - t, 1)); b = a[600:1300]; gy, gx = np.gradient(b[..., 3]); sh = np.clip(1 - 2.2 * gx - 2.2 * gy, .3, 1.8); s = np.clip(b[..., :3] * sh[..., None], 0, 1); s = np.where(s < .0031, s * 12.92, 1.055 * s ** (1 / 2.4) - .055); o.append((s[..., ::-1] * 255).astype(np.uint8))
    while len(o) < 8: o.append(o[0] * 0)
    cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[:4]), np.hstack(o[4:])]))
