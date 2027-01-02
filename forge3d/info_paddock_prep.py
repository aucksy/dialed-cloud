"""Paddock: the weave of the carbon (colour and height).   python info_paddock_prep.py <look> <folder>"""
import os, sys
import numpy as np
from PIL import Image
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); N = 2400; T = 7 * N / 480                      # one bundle of threads = 7 wide
y, x = np.mgrid[0:N, 0:N].astype(np.float32); i, j = np.floor(x / T).astype(int), np.floor(y / T).astype(int); up = ((i + j) % 4) < 2; u, v = x / T % 1, y / T % 1                       # 2 over, 2 under
r = np.random.default_rng(4); a, b = r.normal(0, 1, N).astype(np.float32), r.normal(0, 1, N).astype(np.float32)
sm = lambda q, k: np.convolve(q, np.ones(k) / k, 'same') * k ** .5
fx, fy = sm(a, 5)[None, :].repeat(N, 0), sm(b, 5)[:, None].repeat(N, 1)
along = np.where(up, ((j + i) % 2 + v) / 2, ((i + j) % 2 + u) / 2); across = np.where(up, u, v); belly = 1 - (2 * across - 1) ** 4; arch = np.sin(np.pi * np.clip(along, 0, 1)) ** .5
h = .5 * belly + .22 * arch + .05 * np.where(up, fx, fy); Image.fromarray((h.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'weave_h.png'))
tone = np.where(up, .21, .10) * (.55 + .45 * belly) * (.8 + .35 * arch) * (1 + .12 * np.where(up, fx, fy)); tint = np.array([(1, 1.02, 1.06), (1., .55, .5), (.6, .9, 1.25), (1.2, 1., .7)][look], np.float32); Image.fromarray(((tone[..., None] * tint).clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'weave.png'))
