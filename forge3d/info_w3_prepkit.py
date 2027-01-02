import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as G, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); N = 1440; rng = np.random.default_rng(7)
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X, Y = (xx + .5) / 3 - 240, 240 - (yy + .5) / 3; Rr, An = np.hypot(X, Y), np.degrees(np.arctan2(X, Y)) % 360


def nz(s, seed=None, n=N):
    """soft noise -1 .. 1; s = size in dial px (one number or (y, x))"""
    r = np.random.default_rng(seed) if seed is not None else rng; s = (np.array(s if isinstance(s, (tuple, list)) else (s, s), float) * 3); k = np.maximum(1, (s / 3).astype(int)); a = r.standard_normal((n // k[0] + 8, n // k[1] + 8)).astype(np.float32); a = G(a, s / k, mode='wrap'); a = a[:n // k[0] + 2, :n // k[1] + 2]
    i = np.array(Image.fromarray(a).resize((a.shape[1] * k[1], a.shape[0] * k[0]), Image.BICUBIC))[:n, :n]; return i / (i.std() * 2 + 1e-9)


def fb(s, k=4, seed=None): o = np.zeros((N, N), np.float32); [o.__iadd__(nz(s / 2 ** i, None if seed is None else seed + i) / 1.7 ** i) for i in range(k)]; return o / 1.8
def st(a, b, x): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def mixc(a, b, k): return a + (b - a) * np.clip(k, 0, 1)[..., None]
def save(f, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f)
def arg(): look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); return look, out
