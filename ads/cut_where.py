"""ads.cut_where: one place in the open window of the other, words, a little glow, and the film.   python ads/cut_where.py <pictures> <out> [SCALE=.66667] [LOOK=seconds]      python ads/cut_where.py check <pictures>"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import where as A
Z = float(os.environ.get('SCALE', 1)); W, H = int(round(A.W * Z)), int(round(A.H * Z)); FONTS = os.path.join(H_, '..', 'fonts'); T = A.T
WHITE, INK = np.float32((255, 253, 248)), np.float32((0x3a, 0x1c, 0x18)); COLOR = (WHITE, INK, WHITE, WHITE, WHITE, WHITE, WHITE)
WORDS = [(*T['ask'], 'Where are\nyou today?', 300, 122, 0)] + [(*T['places'][k], s, 372, 122, k) for k, s in enumerate(A.PLACE)] + [(*T['work'], 'At work.', 300, 122, 7), (*T['sort'], 'Sort of.', 426, 122, 7)]      # from, to, line, base line, size, place
DARK = np.float32((0x22, 0x26, 0x2b))


@lru_cache(None)
def font(size, mark=False): return ImageFont.truetype(os.path.join(FONTS, 'marcellus_regular.ttf' if mark else 'outfit_600.ttf'), int(round(size * Z)))


def words(img, t):
    def lay(items, color, shade):
        L = Image.new('L', (W, H), 0); D = ImageDraw.Draw(L)
        for s, y, F, u, track in items:
            w = F.getlength(s) + track * (len(s) - 1); x = W / 2 - w / 2
            for c in s if track else [s]: D.text((x, y * Z), c, fill=int(255 * u), font=F, anchor='ls'); x += F.getlength(c) + track
        m = np.asarray(L, np.float32) / 255
        if not m.any(): return img
        if shade: g = np.clip(cv2.GaussianBlur(m, (0, 0), 26 * Z) * 1.5, 0, 1)[..., None]; q = img * (1 - shade * g)      # a very soft shade, so that white stands on a bright sky
        else: q = img
        return q * (1 - m[..., None]) + color * m[..., None]
    for a, b, s, y, size, k in WORDS:
        u = A.ease((t - a) / .28) * A.ease((b - t) / .20)
        if u > 0: img = lay([(q, y + 128 * i, font(size), u, 0) for i, q in enumerate(s.split('\n'))], DARK if k == 7 else COLOR[k], 0 if k in (1, 7) else .22)
    g = t - T['name']
    if g > 0: e = [A.ease((g - q) / .35) for q in (0, .08, .16)]; img = lay([('DIALED', 300, font(112, True), e[0], .16 * 112 * Z), ('Living watch faces', 364, font(54), e[1], 0), ('For watches with Wear OS 6 or later.', 416, font(38), e[2], 0), ('Free to start, with in-app purchases.', 462, font(38), e[2], 0)], DARK, 0)
    return img


def load(P, t, k):
    i = cv2.imread(os.path.join(P, f'{round(t * A.FPS):04d}-{k}.png')); return cv2.cvtColor(cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA if i.shape[1] > W else cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).astype(np.float32)


def picture(a):
    t, P, out = a; f = round(t * A.FPS); S = A.seen(t); i = load(P, t, S[0])
    if len(S) > 1:
        # the window: a round hole that grows from the middle of the dial to its rim; a thin line of light runs at its edge
        px = A.FOC / A.dist(S[0], t) * Z; q = A.iris(S[0], t); rr = q * 1.005 * px; yy, xx = np.mgrid[:H, :W].astype(np.float32); d = np.hypot(xx + .5 - W / 2, yy + .5 - A.MID * Z); e = max(1.2 * Z, .10 * px * (1 - q) + 1.2 * Z); m = np.clip((rr - d) / e + .5, 0, 1); m = (m * m * (3 - 2 * m))[..., None]
        line = np.exp(-((d - rr) / (.030 * px)) ** 2)[..., None] * np.sin(np.pi * min(1., q)) * 105; j = load(P, t, S[1]); i = i * (1 - m) + j * m; i = 255 - (255 - np.minimum(i, 255)) * (1 - line / 255)
    hot = np.maximum(i - 215, 0); i = i + .30 * cv2.GaussianBlur(hot, (0, 0), 9 * Z) + .25 * cv2.GaussianBlur(hot, (0, 0), 38 * Z)
    i = words(i, t); i = np.clip(i + np.random.default_rng(f).normal(0, 1.1, i.shape[:2])[..., None], 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(out, f'{f:04d}.jpg'), cv2.cvtColor(i, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])


if __name__ == '__main__':
    if sys.argv[1] == 'check': miss = [(f, k) for f in range(A.N) for k in A.seen(f / A.FPS) if not os.path.exists(f'{sys.argv[2]}/{f:04d}-{k}.png')]; print('missing', len(miss), miss[:20]); sys.exit(bool(miss))
    P, out = sys.argv[1:3]; look = os.environ.get('LOOK'); d = os.path.join(out, 'pictures'); os.makedirs(d, exist_ok=True); F = [float(x) for x in look.split(',')] if look else [f / A.FPS for f in range(A.N)]; cv2.setNumThreads(1)
    with ProcessPoolExecutor(int(os.environ.get('CPUS', os.cpu_count()))) as ex: list(ex.map(picture, [(t, P, d) for t in F], chunksize=4))
    if not look: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(d, '%04d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'where.mp4')], check=True)
