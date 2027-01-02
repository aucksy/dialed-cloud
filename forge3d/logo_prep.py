"""logo_prep.py <scene> <look> <folder>: outlines for the logo scenes in wow_logo.py, taken from marks.py"""
import math, os, sys
import numpy as np
from scipy import ndimage as nd
from skimage import measure
import marks
from logo_flat import draw

name, look, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)


def rings(M, off, n=2400, step=1.):
    """the outlines of a mark, moved out by `off`, as closed lines"""
    m = np.asarray(draw(M, n, ss=1), np.float32) / 255 > .5; k = n / 480; d = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) / k; d = nd.gaussian_filter(d, 2.); O = []
    for c in measure.find_contours(d, -off):
        if len(c) < 200: continue
        P = np.stack([(c[:, 1] + .5) / k - 240, 240 - (c[:, 0] + .5) / k], 1)[:-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]; q = np.linspace(0, s[-1], max(12, int(s[-1] / step)), endpoint=False); O.append(np.stack([np.interp(q, s, np.r_[P[:, i], P[0, i]]) for i in (0, 1)], 1))
    return O


if name == 'moon':
    s = marks.SKY; sky = [m for m in marks.window() if m[1] != 'disc' or m[2] == (0, s['cy'], s['R']) or m[2][2] == s['h']]
    np.savez(os.path.join(out, 'window.npz'), **{f'w{i}': rings(sky, o)[0] for i, o in enumerate((0., 5.5))})
print('## prep', name)
