"""ads.cut_cat: words, the soft photo flash, a little glow and the film.   python ads/cut_cat.py <pictures> <out> [SCALE=.66667] [LOOK=seconds]      python ads/cut_cat.py check <pictures>"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import cat as A
Z = float(os.environ.get('SCALE', 1)); W, H = int(round(A.W * Z)), int(round(A.H * Z)); INK = np.float32((0x1d, 0x1a, 0x1c)); FONTS = os.path.join(H_, '..', 'fonts'); T = A.T
WORDS = [(*T['fashion'], 'Watch face week.', 446, 112), (*T['seven'], 'Seven faces.', 446, 146), (*T['one'], 'One watch.', 446, 158)]      # from, to, line, base line, size


@lru_cache(None)
def font(size, mark=False): return ImageFont.truetype(os.path.join(FONTS, 'marcellus_regular.ttf' if mark else 'bodonimoda_600.ttf'), int(round(size * Z)))


def words(img, t):
    L = Image.new('L', (W, H), 0); D = ImageDraw.Draw(L)
    def put(s, y, F, u, track=0.):
        w = F.getlength(s) + track * (len(s) - 1); x = W / 2 - w / 2
        for c in s if track else [s]: D.text((x, y * Z), c, fill=int(255 * u), font=F, anchor='ls'); x += F.getlength(c) + track
    for a, b, s, y, size in WORDS:
        u = A.ease((t - a) / .24) * A.ease((b - t) / .16)
        if u > 0: put(s, y, font(size), u)
    g = t - T['name']
    if g > 0:
        put('DIALED', 350, font(118, True), A.ease(g / .4), .16 * 118 * Z); put('Living watch faces', 426, font(60), A.ease((g - .10) / .4))
        for i, s in enumerate(('For watches with Wear OS 6 or later.', 'Free to start, with in-app purchases.')): put(s, 492 + 54 * i, font(45, True), A.ease((g - .20) / .4))
    m = (np.asarray(L, np.float32) / 255)[..., None]; return img if not m.any() else img * (1 - m) + INK * m


def flash(t):
    """one soft photo light at each pose: up in two pictures, gone in a third of a second"""
    return max([0.] + [A.ease((t - p + .045) / .05) * (1 - A.ease((t - p - .02) / .34)) for p in A.POSES])


def picture(a):
    t, P, out = a; f = round(t * A.FPS); i = cv2.imread(os.path.join(P, f'{f:04d}.png')); i = cv2.cvtColor(cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA if i.shape[1] > W else cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).astype(np.float32)
    hot = np.maximum(i - 225, 0); i = i + .30 * cv2.GaussianBlur(hot, (0, 0), 10 * Z) + .22 * cv2.GaussianBlur(hot, (0, 0), 40 * Z); k = flash(t)
    if k: yy, xx = np.mgrid[:H, :W]; far = np.exp(-(((xx - W * .5) / (W * .9)) ** 2 + ((yy - H * .45) / (H * .55)) ** 2))[..., None]; i = 255 - (255 - i) * (1 - .20 * k * far); i = i * (1 + .05 * k)
    i = words(i, t); i = np.clip(i + np.random.default_rng(f).normal(0, 1.2, i.shape[:2])[..., None], 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(out, f'{f:04d}.jpg'), cv2.cvtColor(i, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])


if __name__ == '__main__':
    if sys.argv[1] == 'check': miss = [f for f in range(A.N) if not os.path.exists(f'{sys.argv[2]}/{f:04d}.png')]; print('missing', len(miss), miss[:20]); sys.exit(bool(miss))
    P, out = sys.argv[1:3]; look = os.environ.get('LOOK'); d = os.path.join(out, 'pictures'); os.makedirs(d, exist_ok=True); F = [float(x) for x in look.split(',')] if look else [f / A.FPS for f in range(A.N)]; cv2.setNumThreads(1)
    with ProcessPoolExecutor(os.cpu_count()) as ex: list(ex.map(picture, [(t, P, d) for t in F], chunksize=4))
    if not look: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(d, '%04d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'cat.mp4')], check=True)
