"""pictures for VIEWFINDER: the sky of the morning, the heights of the mountains behind the lake"""
import json, os, sys
import numpy as np
from PIL import Image
from info_w2prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
save = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f))
SKY = [('#e2eef0', '#a8d0e4', '#4f97cc', '#1f66ac', '#ffffff', '#a9c3d8')] * 4; SKY = SKY[look]; W, H = 1560, 900
X, Y = np.meshgrid(np.linspace(-260, 260, W), np.linspace(270, -30, H)); a = ramp(Y, (-12, SKY[0]), (30, SKY[1]), (100, SKY[2]), (240, SKY[3])); w = fbm(X / 70, Y / 45, 71, 5); n = fbm(X / 74 + .8 * w, Y / 34 + .5 * w, 62, 8, .52); up = fbm(X / 74 + .8 * w - .05, (Y + 7) / 34 + .5 * w, 62, 8, .52)
band = .95 * np.exp(-((Y - 56) / 26) ** 2) + .55 * np.exp(-((Y - 226) / 26) ** 2) + .05; c = step(.47, .80, n) * band; lit = step(-.05, .07, n - up); a = lerp(a, lerp(lin(rgb(SKY[5])), lin(rgb(SKY[4])), lit[..., None]), np.clip(c, 0, .96)[..., None]); save(srgb(a), 'vf_sky.png')
x, y = np.meshgrid(np.linspace(-2900, 2900, 900), np.linspace(2300, 7600, 560), indexing='ij'); OX, OY, SD = (json.loads(sys.argv[3]) if len(sys.argv) > 3 else (14.4, 8.2, 51)); z = alps(x / 1250 + OX, y / 1250 + OY, SD); z = np.clip((z - np.percentile(z, 3)) / np.ptp(z), 0, 1); e = step(2350, 4400, y) * (1 - .5 * step(5600, 7000, y))
side = .22 + .78 * np.exp(-((x + 260) / 900) ** 2) + .40 * step(1100, 2500, x) + .2 * step(-1300, -2600, x); foot = (fbm(x / 420, y / 420, 12, 6) * 210 * step(2330, 2900, y)) * (1 - .4 * e)
z = e * z ** 1.1 * side * 900 + foot * (.35 + .65 * step(200, 1500, abs(x))) - 14 * (1 - step(2300, 2420, y)); el = ((z - 40) / y * 700)[abs(x / y * 700) < 240].max(); z = np.where(z > 0, z * 80 / el, z); np.savez(os.path.join(out, 'vf_far.npz'), X=x, Y=y, Z=z)
