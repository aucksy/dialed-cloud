"""pictures for NIGHT TRAIN: the sky of four hours, mist, the heights of the far mountains and the hills, the lamp that mirrors in the glass"""
import os, sys
import numpy as np
from PIL import Image
from info_w2prep import *
look, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True)
save = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(out, f))
#            horizon, a little higher, middle, top, cloud light, cloud shade
SKY = [('#ffc79a', '#f0a08f', '#8f7fae', '#2f4580', '#ffc3a2', '#a98aa8'), ('#d5e8f2', '#a9d0ea', '#5f9fd6', '#2767ae', '#ffffff', '#b9cfe2'), ('#ffb45e', '#ee7a4f', '#8a4f7c', '#2a2f63', '#ff9a5c', '#7c4a74'), ('#3a5070', '#263a5e', '#14233f', '#0a1228', '#5a6f92', '#1a2b48')][look]
W, H = 1440, 780; X, Y = np.meshgrid(np.linspace(-260, 260, W), np.linspace(250, -31, H)); a = ramp(Y, (-20, SKY[0]), (22, SKY[1]), (95, SKY[2]), (225, SKY[3]))
n = fbm(X / 120 + .35 * fbm(X / 60, Y / 30, 9), Y / 17 - X / 400, 11, 7, .55); band = np.exp(-((Y - 186) / 24) ** 2) * .9 + np.exp(-((Y - 24) / 15) ** 2) * .8 + .12; c = step(.46, .84, n) * band; lit = step(.02, .10, n - fbm(X / 120 + .35 * fbm(X / 60, Y / 30, 9), (Y + 4) / 17 - X / 400, 11, 7, .55) + .05); a = lerp(a, lerp(lin(rgb(SKY[5])), lin(rgb(SKY[4])), lit[..., None]), np.clip(c, 0, .85)[..., None])
if look == 3:
    g = np.random.default_rng(3); s = np.zeros((H, W)); k = 420; s[g.integers(0, H - 1, k), g.integers(0, W - 1, k)] = g.uniform(.2, 1, k) ** 3 * 5; a += (nd.gaussian_filter(s, .8) * 1.6 * step(0, 90, Y))[..., None] * np.array([.9, .95, 1.1]); r = np.hypot(X - 150, Y - 160); a = lerp(a, np.array([.86, .84, .74]) * (.82 + .18 * fbm(X / 7, Y / 7, 5))[..., None], np.clip((13 - r) * 2 + .5, 0, 1)[..., None]); a += (np.exp(-r / 26) * .22)[..., None] * np.array([.7, .8, 1])
save(srgb(a), 'nt_sky.png')
m = np.exp(-((np.linspace(1, -1, 200)) / .42) ** 2)[:, None] * step(.36, .78, fbm(np.linspace(0, 9, 1800)[None] * np.ones((200, 1)), np.linspace(0, 1.3, 200)[:, None] * np.ones((1, 1800)), 31, 5)); C = lin(rgb(('#f6c9b8', '#eef6fb', '#e0a08c', '#5f789c')[look])); save(np.dstack([np.broadcast_to(srgb(C), (200, 1800, 3)), m * .8]), 'nt_mist.png')
x, y = np.meshgrid(np.linspace(-2900, 2900, 760), np.linspace(2900, 6700, 420), indexing='ij'); z = alps(x / 820 + 3.1, y / 820 + 8.2, 40); z = np.clip((z - np.percentile(z, 4)) / np.ptp(z), 0, 1); e = step(2900, 4300, y); z = e * (z ** 1.15 * 520 * (.72 + .28 * np.cos(x / 1500 - .9)) + 20) - 12 * (1 - e); el = ((z - 60) / y * 748).max(); z *= 58 / el; np.savez(os.path.join(out, 'nt_far.npz'), X=x, Y=y, Z=z)
x, y = np.meshgrid(np.linspace(-2000, 2000, 500), np.linspace(1250, 2500, 160), indexing='ij'); n = fbm(x / 620 + 4, y / 700, 17, 4); z = (step(.44, .68, n) * 86 + (fbm(x / 90, y / 90, 19, 4) - .5) * 9) * step(1250, 1500, y) * (1 - .6 * step(2000, 2500, y)) - 9; np.savez(os.path.join(out, 'nt_mid.npz'), X=x, Y=y, Z=z)
x, y = np.meshgrid(np.linspace(-1250, 1250, 620), np.linspace(560, 1900, 240), indexing='ij'); z = (fbm(x / 420, y / 300, 23, 5) - .5) * 46 * step(560, 1100, y) + 4 - 46 * step(1350, 1900, y); np.savez(os.path.join(out, 'nt_near.npz'), X=x, Y=y, Z=z)
# the lamp of the compartment in the dark glass
X, Y = np.meshgrid(np.linspace(-240, 240, 720), np.linspace(240, -240, 720)); w = 30 + .42 * (118 - Y); sh = step(0, 7, w - abs(X - 78)) * step(62, 68, Y) * step(0, 6, 122 - Y); im = np.zeros((720, 720, 3)); im += (nd.gaussian_filter(sh * (1.15 - .006 * abs(Y - 80) * 3), 4))[..., None] * np.array([1., .62, .26]) * .9; im += (np.exp(-np.hypot(X - 78, (Y - 85) * 1.1) / 80) * .30)[..., None] * np.array([1., .5, .2]); im += (step(0, 5, 3.5 - abs(X - 78)) * step(-60, -50, Y) * step(0, 6, 64 - Y) * .25)[..., None] * np.array([1, .7, .4]); im += np.array([.012, .009, .010]); save(srgb(nd.gaussian_filter(im, (2, 2, 0))), 'nt_lamp.png')
