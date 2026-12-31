"""Ice from Blender (a picture on black, one on white) -> pieces for the watch face. python icecut.py <folder> <out folder>"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
for i in range(5):
    B, W = (np.asarray(Image.open(glob.glob(f'{src}/**/ice{i}-{n}.png', recursive=True)[0]).convert('RGB'), float) / 255 for n in 'bw')
    a = np.clip(1 - (W - B).mean(2), 0, 1); a[a < .035] = 0
    body = np.asarray(Image.fromarray(((a > 0) * 255).astype('uint8')).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(1)), float) / 255
    ys, xs = np.nonzero(body > .5); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    deep = np.asarray(Image.fromarray((body * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(13)), float) / 255
    rim = np.clip((1 - deep) * 2, 0, 1) * body                                   # near the edge
    gy, gx = np.mgrid[0:1:B.shape[0] * 1j, 0:1:B.shape[1] * 1j]; day = np.clip(1.25 - (gx + gy) * .8, .25, 1) * body         # daylight in the ice, from the upper left
    B2 = np.clip(B * (1 + 1.1 * rim[..., None]) + .22 * rim[..., None] + .15 * day[..., None], 0, 1)   # the edge catches more light
    a2 = np.clip(np.maximum(a * 1.0 + .10 * rim, B2.max(2)), 0, 1)
    c = np.where(a2[..., None] > 0, B2 / np.maximum(a2, 1e-3)[..., None], 1)
    im = Image.fromarray((np.dstack((np.clip(c, 0, 1), a2)) * 255).round().astype('uint8'), 'RGBA')
    m = max(x1 - x0, y1 - y0) // 2 + 10; cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; print(i, m, cx, cy)
    im.crop((cx - m, cy - m, cx + m, cy + m)).save(f'{out}/ice{i}.png')
    Image.fromarray((body * 255).astype('uint8')).crop((cx - m, cy - m, cx + m, cy + m)).save(f'{out}/body{i}.png')
