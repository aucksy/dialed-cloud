"""ads.cut_broke: words, a soft glow and the film.   python ads/cut_broke.py <pictures> <out> [SCALE=.66667] [LOOK=pictures]      python ads/cut_broke.py check <pictures>"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import broke as A
Z = float(os.environ.get('SCALE', 1)); W, H = int(round(A.W * Z)), int(round(A.H * Z)); INK = np.float32((0x19, 0x39, 0x78)); FONTS = os.path.join(H_, '..', 'tools', 'fonts'); T = A.T
# from, to, line, base line, size
WORDS = [(*T['broke'], 'It broke.', 475, 146), (*T['used'], 'So we used gold.', 520, 132), (*T['tells'], 'Now every piece', 392, 112), (*T['tells'], 'tells you something.', 504, 112), (*T['better'], 'It broke.', 372, 122), (T['better'][0] + .35, T['better'][1], 'Now it is better.', 494, 122)]


@lru_cache(None)
def font(size, mark=False): return ImageFont.truetype(os.path.join(FONTS, 'marcellus_regular.ttf' if mark else 'cormorant_garamond_semibold.ttf'), int(round(size * Z)))


def words(img, t):
    L = Image.new('L', (W, H), 0); D = ImageDraw.Draw(L)
    def put(s, y, F, u, track=0.):
        w = F.getlength(s) + track * (len(s) - 1); x = W / 2 - w / 2
        for c in s if track else [s]: D.text((x, y * Z), c, fill=int(255 * u), font=F, anchor='ls'); x += F.getlength(c) + track
    for a, b, s, y, size in WORDS:
        u = A.ease((t - a) / .30) * A.ease((b - t) / .16)
        if u > 0: put(s, y, font(size), u)
    g = t - T['name']
    if g > 0:
        put('DIALED', 372, font(118, True), A.ease(g / .4), .16 * 118 * Z); put('Living watch faces', 448, font(66), A.ease((g - .12) / .4))
        for i, s in enumerate(('For watches with Wear OS 6 or later.', 'Free to start, with in-app purchases.')): put(s, 502 + 40 * i, font(33, True), A.ease((g - .24) / .4))
    m = (np.asarray(L, np.float32) / 255)[..., None]; return img if not m.any() else img * (1 - m) + INK * m


def picture(a):
    f, P, out = a; i = cv2.imread(os.path.join(P, f'{f:04d}.png')); i = cv2.cvtColor(cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA if i.shape[1] > W else cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).astype(np.float32); t = f / A.FPS
    hot = np.maximum(i - 205, 0); i = i + .22 * cv2.GaussianBlur(hot, (0, 0), 12 * Z) + .16 * cv2.GaussianBlur(hot, (0, 0), 46 * Z); g = t - T['minute']; flash = A.ease(g / .2) * (1 - A.ease((g - .5) / .7)) if g > 0 else 0
    if flash:
        gold = np.where((i[..., 0] > i[..., 2] + 60)[..., None], i, 0); yy, xx = np.mgrid[:H, :W]; gold *= (np.hypot(xx - W / 2, yy - 1000 * Z) < 292 * Z)[..., None]; i = i + flash * (.34 * cv2.GaussianBlur(gold, (0, 0), 9 * Z) * np.float32((1., .78, .4)) + .07 * gold)
    i = words(i, t); i = np.clip(i + np.random.default_rng(f).normal(0, 1.4, i.shape[:2])[..., None], 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(out, f'{f:04d}.jpg'), cv2.cvtColor(i, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])


if __name__ == '__main__':
    if sys.argv[1] == 'check': miss = [f for f in range(A.N) if not os.path.exists(f'{sys.argv[2]}/{f:04d}.png')]; print('missing', len(miss), miss[:20]); sys.exit(bool(miss))
    P, out = sys.argv[1:3]; look = os.environ.get('LOOK'); t = os.path.join(out, 'pictures'); os.makedirs(t, exist_ok=True); F = [int(x) for x in look.split(',')] if look else list(range(A.N)); cv2.setNumThreads(1)
    with ProcessPoolExecutor(os.cpu_count()) as ex: list(ex.map(picture, [(f, P, t) for f in F], chunksize=4))
    if not look: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(t, '%04d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'broke.mp4')], check=True)
