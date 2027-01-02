"""logo_flat.py <out.png> <mark> ...: the marks flat, at 512, 48 and 24 px, white on black and black on white. draw() and svg() are used by the last sheet too."""
import sys
import numpy as np
from PIL import Image, ImageDraw
import marks


def draw(M, px, wide=480., ss=4):
    n = max(1024, px * ss) if px < 300 else px * ss; k = n / wide; im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); C = lambda x, y: (n / 2 + x * k, n / 2 - y * k); D = lambda x, y, r, f: g.ellipse([n / 2 + (x - r) * k, n / 2 - (y + r) * k, n / 2 + (x + r) * k, n / 2 - (y - r) * k], fill=f)
    for on, kind, d in M:
        f = 255 if on else 0
        if kind == 'disc': D(*d, f)
        elif kind == 'poly': g.polygon([C(*p) for p in d], fill=f)
        elif kind == 'ring': m = Image.new('L', (n, n)); h = ImageDraw.Draw(m); x, y, a, b = d; [h.ellipse([n / 2 + (x - r) * k, n / 2 - (y + r) * k, n / 2 + (x + r) * k, n / 2 - (y - r) * k], fill=v) for r, v in ((b, 255), (a, 0))]; im.paste(f, (0, 0), m)
        else: P, w0, w1 = (d[0], d[1], d[1]) if kind == 'line' else d; [D(x, y, w / 2, f) for (x, y), w in zip(dense(P), np.linspace(w0, w1, len(dense(P))))]
    return im.resize((px, px), Image.LANCZOS)


def dense(P, step=.6):
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, s[-1], int(s[-1] / step) + 2); return np.stack([np.interp(q, s, P[:, i]) for i in (0, 1)], 1)


def sheet(names, out, big=300, cols=5):
    rows = (len(names) + cols - 1) // cols; W, H = big + 20, big * 2 + 70; S = Image.new('RGB', (cols * W, rows * H), '#777'); g = ImageDraw.Draw(S)
    for i, n in enumerate(names):
        x, y = i % cols * W + 10, i // cols * H + 6; M = marks.ALL[n]
        for j, (a, b) in enumerate((('#000', '#fff'), ('#fff', '#000'))):
            z = y + j * big; g.rectangle([x, z, x + big, z + big], fill=a); S.paste(b, (x - 10, z - 10 + 4), draw(M, big)); S.paste(b, (x + 2, z + big - 52), draw(M, 60)); S.paste(b, (x + big - 32, z + big - 32), draw(M, 30))
        g.text((x + 4, y + 2 * big + 4), n, fill='#fff')
    S.save(out)


if __name__ == '__main__': sheet(sys.argv[2:] or list(marks.ALL), sys.argv[1])
