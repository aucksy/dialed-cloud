"""ads.cut_love: words, soft glow and the film.   python ads/cut_love.py <pictures> <out> [SCALE=.66667] [LOOK=pictures]      python ads/cut_love.py check <pictures> <dials>"""
import os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import love as A
Z = float(os.environ.get('SCALE', 1)); W, H = int(A.W * Z), int(A.H * Z); INKS = ((255, 243, 222), (58, 30, 26)); T = os.path.join(H_, '..', 'tools', 'fonts')


@lru_cache(None)
def font(size, mark=False): return ImageFont.truetype(os.path.join(T, 'marcellus_regular.ttf' if mark else 'cormorant_garamond_semibold_italic.ttf'), int(round(size * Z)))


def fit(lines, size, room=880):
    w = max(font(size).getlength(l) for l in lines) / Z; return size * min(1, room / w)


def words(img, f):
    L = Image.new('L', (W, H), 0); D = ImageDraw.Draw(L); ink = 0; shade = .0
    for a, b, lines, where, k in A.WORDS:
        if not a <= f < b: continue
        ink = k; out = A.clamp((b - f) / 6) if b not in (72,) and b != 40 else 1; size = fit(lines, 104 if len(lines) == 1 or where == 'top' else 98); gap = size * .98
        y = (388 if len(lines) == 1 else 316) if where == 'top' else (1165 if len(lines) == 1 else 1142); n = 0
        for i, l in enumerate(lines):
            F = font(size); x = W / 2 - F.getlength(l) / 2
            for w in l.split(' '):
                late = a + 3 * n; late = a - 30 if a == 40 and i == 0 else late - (6 if a == 40 else 0); u = A.ease((f - late + 1) / 12); n += 1
                D.text((x, (y + i * gap + 14 * (1 - u)) * Z), w, fill=int(255 * u * out), font=F, anchor='ls'); x += F.getlength(w + ' ')
    if f >= A.END:
        ink = 1; g = f - A.END
        for t, y, z, at, m, al in (('DIALED', 1130, 116, 8, 1, 1), ('Living watch faces', 1184, 50, 16, 0, 1)):
            u = A.ease((g - at) / 14); F = font(z, m); tr = .16 * z * Z if m else 0; w = F.getlength(t) + tr * (len(t) - 1); x = W / 2 - w / 2
            for c in t if m else [t]: D.text((x, y * Z), c, fill=int(255 * u * al), font=F, anchor='ls'); x += F.getlength(c) + tr
        F = ImageFont.truetype(os.path.join(T, 'marcellus_regular.ttf'), int(26 * Z)); u = A.ease((g - 22) / 14)
        for i, t in enumerate(('For watches with Wear OS 6 or later.', 'Free to start, with in-app purchases.')): D.text((W / 2, (1219 + 30 * i) * Z), t, fill=int(230 * u), font=F, anchor='ms')
    m = np.asarray(L, np.float32) / 255
    if not m.any(): return img
    if not ink: s = cv2.GaussianBlur(m, (0, 0), 16 * Z); img = img * (1 - np.clip(1.5 * s * (1.5 if A.shot(f)['k'] == 'pool' else 1), 0, .8 if A.shot(f)['k'] == 'pool' else .55))[..., None]
    return img * (1 - m[..., None]) + np.float32(INKS[ink]) * m[..., None]


def picture(a):
    f, P, out = a; i = cv2.imread(os.path.join(P, f'{f:04d}.png')); i = cv2.cvtColor(cv2.resize(i, (W, H), interpolation=cv2.INTER_AREA if i.shape[1] > W else cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).astype(np.float32)
    s = A.shot(f); hot = np.maximum(i - 150, 0); day = s['room'] == 'morning'; i = i + (.10 if day else .26) * cv2.GaussianBlur(hot, (0, 0), 14 * Z) + (.04 if day else .16) * cv2.GaussianBlur(hot, (0, 0), 48 * Z)
    k = A.ease((f + 4) / 14) if f < 12 else 1 - .85 * A.ease((f - 640) / 8) if s['k'] == 'saturn' else 1.
    if s['k'] not in ('stones', 'court'): k *= .55 + .45 * A.ease((f - s['a'] + 3) / 8)
    i = i * k
    if s['k'] == 'court': g = f - s['a']; i = i * (.12 + .88 * A.ease((g + 1) / 14)); i = i + (255 - i) * .5 * A.ease(g / 10) * (1 - A.ease((g - 10) / 16))                 # soft sunrise, no flash
    i = words(i, f); i = np.clip(i + np.random.default_rng(f).normal(0, 1.5, i.shape[:2])[..., None], 0, 255).astype(np.uint8); cv2.imwrite(os.path.join(out, f'{f:04d}.jpg'), cv2.cvtColor(i, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        miss = [f'{d}/{f:04d}.png' for d in sys.argv[2:4] for f in range(A.N) if not os.path.exists(f'{d}/{f:04d}.png')]; print('missing', len(miss), miss[:20]); sys.exit(bool(miss))
    P, out = sys.argv[1:3]; look = os.environ.get('LOOK'); t = os.path.join(out, 'pictures'); os.makedirs(t, exist_ok=True); F = [int(x) for x in look.split(',')] if look else list(range(A.N)); cv2.setNumThreads(1)
    with ProcessPoolExecutor(int(os.environ.get('CORES', os.cpu_count()))) as ex: list(ex.map(picture, [(f, P, t) for f in F], chunksize=4))
    if not look: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(t, '%04d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'love.mp4')], check=True)
