"""ads.apart: the two straps of a watch never cut into each other: where one passes the other they give way to the side.   python ads/apart.py = check of the whole film"""
import numpy as np
import cat as A
ZG = np.linspace(.0, 3.1, 90); GAP = .035; _k = np.exp(-np.linspace(-2.2, 2.2, 45) ** 2); _k /= _k.sum()
sm = lambda x: (x := np.clip(x, 0, 1)) * x * (3 - 2 * x)


def side(L, a):
    """lateral place, depth and half width of both legs at the heights ZG"""
    r, f, o = A.right(a), A.fwd(a), []
    for i in (0, 1):
        Q = L[i][0]; s = np.linspace(0, A.LENGTH[i], len(Q)); ok = s > A.LENGTH[i] - A.LEGLEN[i] - .25; q, s = Q[ok], s[ok]; z = np.minimum.accumulate(q[:, 2])[::-1]; x = L[i][2][ok]; h = A.half(i, s) * np.abs(x @ r)
        o.append([np.interp(ZG, z, v[::-1]) for v in (q @ r, q @ f, h)])
    return o


def legs(w, t, fr):
    """both legs of watch w at the second t, moved apart"""
    L = [list(w.leg(i, t, fr)) for i in (0, 1)]; a = fr[2]
    for _ in range(4):
        (x0, y0, h0), (x1, y1, h1) = side(L, a); p = np.maximum(0, h0 + h1 + GAP - (x1 - x0)) * sm(1.6 - np.abs(y1 - y0) / .30); p = np.convolve(np.pad(p, 22, mode='edge'), _k, 'valid')
        for i in (0, 1):
            Q = L[i][0]; s = np.linspace(0, A.LENGTH[i], len(Q)); b = A.LENGTH[i] - A.LEGLEN[i]; k = sm((s - b + .25) / .45) * sm((A.LENGTH[i] - .15 - s) / .95); L[i][0] = Q + A.right(a) * ((-1, 1)[i] * .60 * np.interp(Q[:, 2], ZG, p) * k)[:, None]
    for i in (0, 1):
        D = np.gradient(L[i][0], axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; X = L[i][2]; X = X - (X * D).sum(1)[:, None] * D; X /= np.linalg.norm(X, axis=1)[:, None]; L[i][1:] = [D, X]
    return L


if __name__ == '__main__':
    for n, S in enumerate(A.show()):
        for w in S:
            bad = [[], []]
            for f in range(int(A.CUTS[n] * 30), int(min(A.CUTS[n + 1], 25.5) * 30)):
                t = f / 30
                if not w.show[0] <= t < w.show[1]: continue
                fr = w.frame(t)
                for j, L in enumerate(([w.leg(i, t, fr) for i in (0, 1)], legs(w, t, fr))): (x0, y0, h0), (x1, y1, h1) = side(L, fr[2]); q = np.where((np.abs(y1 - y0) < A.THICK * 1.15) & (ZG > .15), h0 + h1 - (x1 - x0), 0).max(); bad[j].append((q, t)) if q > .02 else None
            print(n, w.face, 'before', len(bad[0]), [round(v, 2) for v in max(bad[0], default=(0, 0))], 'after', len(bad[1]), [round(v, 2) for v in max(bad[1], default=(0, 0))])
