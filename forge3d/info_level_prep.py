"""the fine wire mesh of the display: a honeycomb, white wires on black"""
import os, sys
import numpy as np
from PIL import Image
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
N = 2400; k = 480 / N; y, x = np.mgrid[0:N, 0:N] * k; s = 5.4; b = s * 3 ** .5            # s = width of a comb
def far(px, py): qx = (px + s / 2) % s - s / 2; qy = (py + b / 2) % b - b / 2; return qx, qy
A, B = far(x, y), far(x - s / 2, y - b / 2); d = lambda q: np.maximum(np.abs(q[0]), np.maximum(np.abs(q[0] * .5 + q[1] * 3 ** .5 / 2), np.abs(q[0] * .5 - q[1] * 3 ** .5 / 2)))
e = s / 2 - np.minimum(d(A), d(B)); w = np.clip((.30 - e) / .16 + .5, 0, 1); Image.fromarray((w * 255).astype('uint8')).save(os.path.join(out, 'mesh.png'))
