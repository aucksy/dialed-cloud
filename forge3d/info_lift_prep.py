"""pictures for LIFT: the veins of the cream marble"""
import os, sys
import numpy as np
from PIL import Image
from info_w2prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
X, Y = np.meshgrid(np.linspace(-240, 240, 1200), np.linspace(240, -240, 1200)); w = fbm(X / 90, Y / 90, 5, 6); v = abs(fbm(X / 130 + 1.6 * w, Y / 60 + 1.2 * w, 9, 7) - .5); v2 = abs(fbm(X / 60 + 2 * w, Y / 110 - 1.2 * w, 19, 7) - .5); a = ramp(fbm(X / 100, Y / 100, 2, 5), (.3, '#e6dac4'), (.7, '#f3ebdb')); a = lerp(a, lin(rgb('#b08f63')), (.55 * np.exp(-v / .006) + .22 * np.exp(-v / .03) + .30 * np.exp(-v2 / .005))[..., None] * .7)
Image.fromarray((np.clip(srgb(a), 0, 1) * 255).astype(np.uint8)).save(os.path.join(out, 'lift_marble.png'))
