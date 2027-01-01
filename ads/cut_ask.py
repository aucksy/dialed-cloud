"""ads.cut_ask: joins "Ask your wrist".   python ads/cut_ask.py <straps> <dials> <out> [SCALE=.5] [LOOK=pictures,...]      python ads/cut_ask.py check <straps> <dials>"""
import math, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import ask as A
Z = float(os.environ.get('SCALE', 1)); W, H = int(A.W * Z), int(A.H * Z); CREAM, INK = (255, 247, 230), (22, 20, 26)
lin = lambda a: np.where(a <= .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4).astype(np.float32)
srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055).astype(np.float32)
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
clamp = lambda v, a=0., b=1.: max(a, min(b, v))
ease = lambda t: (t := clamp(t)) * t * (3 - 2 * t)
def back(t, s=1.9): t = clamp(t) - 1; return 1 + (s + 1) * t ** 3 + s * t * t      # a little too far, and home


# ---------- words ----------
@lru_cache(None)
def font(size, mark=False):
    f = ImageFont.truetype(os.path.join(H_, '..', 'tools', 'fonts', 'marcellus_regular.ttf' if mark else 'bricolage.ttf'), max(4, int(round(size * Z * 2))))
    if not mark: f.set_variation_by_axes([96, 800, 100])
    return f


@lru_cache(maxsize=400)
def word(text, size, color, mark=False, track=0.):
    """picture (RGBA, twice as fine) of one line, and where its base line is"""
    f = font(size, mark); p = int(size * Z * .6); t = track * size * Z * 2; w = int(f.getlength(text) + t * (len(text) - 1)) + 2 * p; a, d = f.getmetrics(); im = Image.new('RGBA', (w, a + d + 2 * p), color + (0,)); D = ImageDraw.Draw(im); x = p
    for c in ([text] if not t else text): D.text((x, p), c, color + (255,), font=f); x += f.getlength(c) + t
    return np.asarray(im, np.float32), p + a, p


def wide(text, size, mark=False, track=0.): return font(size, mark).getlength(text) / Z / 2 + track * size * (len(text) - 1)
def fit(text, room, most): return min(most, most * room / wide(text, most))


def paint(img, layer, M):
    """a picture with its own shape on the film; M = from its dots to the film"""
    r = cv2.warpAffine(layer, M, (W, H), flags=cv2.INTER_AREA if abs(M[0, 0]) < .5 else cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)); a = r[..., 3:4] / 255; img[:] = img * (1 - a) + r[..., :3] * 1 * np.where(a > 0, 1, 0) * a


def put(img, text, x, y, size, color=CREAM, align='l', rot=0., k=1., alpha=1., mark=False, track=0.):
    """x, y = the place on the base line, in dots of the full film"""
    if k <= .02 or alpha <= .01: return
    L, base, p = word(text, round(size, 1), color, mark, track); L = L if alpha >= 1 else L * np.float32([1, 1, 1, alpha]); w = L.shape[1] - 2 * p; ax = p + {'l': 0, 'c': w / 2, 'r': w}[align]
    c, s = math.cos(math.radians(rot)) * k / 2, math.sin(math.radians(rot)) * k / 2; M = np.float32([[c, s, 0], [-s, c, 0]]); M[0, 2] = x * Z - (M[0, 0] * ax + M[0, 1] * base); M[1, 2] = y * Z - (M[1, 0] * ax + M[1, 1] * base); paint(img, L, M)


@lru_cache(maxsize=40)
def label(text, color, size):
    """the answer: a sticker in the colour of the strap"""
    f = font(size); q = int(2 * Z); w = int(f.getlength(text)); px, py = int(size * Z * .62), int(size * Z * .30); a, d = f.getmetrics(); cap = int(size * Z * 2 * .72); hh = cap + 2 * int(size * Z * .62); m = int(60 * Z); r = int(hh * .30); im = Image.new('RGBA', (w + 2 * px + 2 * m, hh + 2 * m), (0, 0, 0, 0))
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((m, m + int(22 * Z), m + w + 2 * px, m + hh + int(22 * Z)), r, fill=120); sh = np.asarray(sh, np.float32); sh = cv2.GaussianBlur(sh, (0, 0), 16 * Z)
    D = ImageDraw.Draw(im); c = rgb(color); D.rounded_rectangle((m, m, m + w + 2 * px, m + hh), r, fill=c + (255,)); lum = .3 * c[0] + .59 * c[1] + .11 * c[2]
    D.text((m + px, m + hh / 2 + cap / 2), text, (INK if lum > 120 else CREAM) + (255,), font=f, anchor='ls'); o = np.asarray(im, np.float32); al = o[..., 3:] / 255; base = np.dstack([np.zeros(o.shape[:2] + (3,), np.float32), sh]); k = al + base[..., 3:] / 255 * (1 - al)
    return np.dstack([np.where(k > 0, o[..., :3] * al / np.maximum(k, 1e-4), 0), k[..., 0] * 255]).astype(np.float32)


def stick(img, text, color, x, y, size, rot, k):
    if k <= .02: return
    L = label(text, color, round(size, 1)); h, w = L.shape[:2]; c, s = math.cos(math.radians(rot)) * k / 2, math.sin(math.radians(rot)) * k / 2; M = np.float32([[c, s, 0], [-s, c, 0]]); M[0, 2] = x * Z - (M[0, 0] * w / 2 + M[0, 1] * h / 2); M[1, 2] = y * Z - (M[1, 0] * w / 2 + M[1, 1] * h / 2); paint(img, L, M)


# ---------- the watch ----------
@lru_cache(maxsize=5)
def plate(d, k, name): return lin(cv2.cvtColor(cv2.imread(os.path.join(d, f'{k}-{name}.png')), cv2.COLOR_BGR2RGB).astype(np.float32) / 255)


def watch(P, D, f, k, u, cam):
    """cam = (dots of the film for one radius, the place of the middle of the dial in dots of the full film)"""
    R, x, y = cam; m = R / A.PX; big = u == 1. and m > 1.15 or not os.path.exists(os.path.join(P, f'{k}-{u:+.2f}.png')); bend = u == 0. and m > 1.15 and os.path.exists(os.path.join(P, k + '-bend.png')); a = plate(P, k, 'bend' if bend else 'big' if big else f'{u:+.2f}'); q = a.shape[1] / A.W; s = m * Z / q
    if s < .55: a = cv2.resize(a, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); q /= 2; s *= 2
    M = np.float32([[s, 0, x * Z - s * A.CX * q], [0, s, y * Z - s * A.CY * q]]); im = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = lin(cv2.cvtColor(cv2.imread(os.path.join(D, A.clock(f)[0] + '.png')), cv2.COLOR_BGR2RGB).astype(np.float32) / 255); n = d.shape[0]; r = R * Z; t = 2 * r / n
    while t < .55: d = cv2.resize(d, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); n = d.shape[0]; t = 2 * r / n
    yy, xx = np.ogrid[:H, :W]; c = np.clip(r * .998 - np.hypot(xx + .5 - x * Z, yy + .5 - y * Z) + .5, 0, 1)[..., None].astype(np.float32); d = cv2.warpAffine(d, np.float32([[t, 0, x * Z - r], [0, t, y * Z - r]]), (W, H), flags=cv2.INTER_CUBIC if t > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = np.clip(r * 1.056 - np.hypot(xx + .5 - x * Z, yy + .5 - y * Z) + .5, 0, 1)[..., None].astype(np.float32); return 255 * srgb(np.clip(im * (1 - g) + np.maximum(d, 0) * c, 0, 1))      # no grey shine on the glass


HOME = (A.PX, A.CX, A.CY)
def at(px, py, R, sx=540, sy=1130): return (R, sx - px * R, sy + py * R)      # the camera so that the place px, py of the dial stands at sx, sy
def go(a, b, t):
    """from one camera to the next: the size in equal steps for the eye"""
    if t <= 0: return a
    R = a[0] * (b[0] / a[0]) ** t; v = t if abs(b[0] - a[0]) < 1 else (1 / R - 1 / a[0]) / (1 / b[0] - 1 / a[0]); c = [((540 - a[i]) / a[0] if i == 1 else (960 - a[i]) / a[0]) * (1 - v) + ((540 - b[i]) / b[0] if i == 1 else (960 - b[i]) / b[0]) * v for i in (1, 2)]; return (R, 540 - c[0] * R, 960 - c[1] * R)


CATV = at(.27, .40, 760, 540, 1010); STAGE = (96, 540, 850)


def camera(f):
    s = A.shot(f)
    if s is None: g = f - A.END; return (STAGE[0] * (.82 + .18 * back(g / 7)) * (1 + .05 * math.exp(-(g - 14) / 3) * (g >= 14)), *STAGE[1:])
    if s['k'] == 'library':
        if f < s['s']: return (HOME[0] * (1 + .10 * ease((f - s['a']) / 56)), HOME[1], HOME[2])
        if f < A.TELL:
            i = (f - s['s']) // 14; v = lambda j: at(A.FACTS[j][1] * .86, A.FACTS[j][2], 860) if j >= 0 else (198, HOME[1], HOME[2]); return go(v(i - 1), v(i), back((f - s['s'] - 14 * i + 1) / 6, 1.1))
        if f < A.CAT: return go(at(A.FACTS[-1][1] * .86, A.FACTS[-1][2], 860), HOME, back((f - A.TELL + 1) / 8, .9)) if f < A.TELL + 12 else HOME
        return go(HOME, CATV, ease((f - A.CAT) / 20))
    if s['near']:
        x, y, R = s['near']; g = f - s['s'] - 2; return go(HOME, at(x, y, R * (1 + .0011 * max(0, g))), back((g + 1) / 8, .8))
    g = f - s['s']; return (HOME[0] * (1 + (.09 * math.exp(-g / 3.5) if g >= 0 else 0)), HOME[1], HOME[2])


# ---------- the film ----------
RIGHT = 584                                 # the words end here, the strap is their "?" and "!"
PILED = [('Mail', 60, 330, 170, -8), ('Steps', 500, 1765, 150, 4), ('Warm', 40, 1560, 150, -6), ('Pulse', 40, 610, 122, 6), ('Rain', 690, 270, 135, 7), ('Lunch', 30, 1060, 140, -4), ('Battery', 30, 1300, 108, 6), ('Date', 745, 425, 112, -5)]


def lines(img, rows, f, a, size, y, gap, step=3):
    for i, r in enumerate(rows): g = f - a - i * step; put(img, r, RIGHT, y + i * gap + 60 * (1 - back(g / 6)), size, align='r', k=.6 + .4 * back(g / 6), alpha=clamp(g / 2.5))


def picture(a):
    f, P, D, out = a; s = A.shot(f); k = (s or A.S[-1])['k']; u = A.u(f); img = watch(P, D, f, k, u, camera(f)).copy()
    if s is None:
        g = f - A.END - 14
        if g >= 0: put(img, 'DIALED', 540, 1100, 118, align='c', mark=True, track=.16, alpha=clamp((g + 1) / 4), k=.9 + .1 * back(g / 6)); put(img, 'Living watch faces', 540, 1164, 42, align='c', alpha=clamp((g - 5) / 5)); put(img, 'For watches with Wear OS 6 or later.', 540, 1212, 27, align='c', alpha=.9 * clamp((g - 9) / 5)); put(img, 'Free to start, with in-app purchases.', 540, 1246, 27, align='c', alpha=.9 * clamp((g - 9) / 5))
    elif k == 'library':
        if f < s['s'] + 5:
            for i, (w, x, y, z, r) in enumerate(PILED):
                g = f - s['a'] - 7 * i; o = max(0, f - s['s'] + 1) / 5; dx, dy = x + 200 - 640, y - 1150
                if g >= 0: put(img, w + '?', x + dx * 1.6 * o, y + dy * 1.6 * o, z, CREAM if i % 2 == 0 else (255, 214, 60) if i % 4 == 1 else (255, 150, 190), rot=r, k=.5 + .5 * back((g + 1) / 6, 2.6), alpha=clamp(1.2 - 1.2 * o))
        if s['s'] <= f < A.TELL: i, g = divmod(f - s['s'], 14); stick(img, ('Two!', '6,432!', '21\u00b0!', '68!', '12:30!', 'Nope!')[i], s['strap'], 540, 470, 150, -4 if i % 2 else 4, back((g + 1) / 5, 2.4) * (1 if g < 12 else .8))
        if A.TELL + 2 <= f < A.DOOR: lines(img, ['Ask', 'your', 'wrist'], f, A.TELL + 3, 150, 900, 135, 9)
        if A.DOOR + 14 <= f < A.CAT + 4: lines(img, ['Did I lock', 'the door'], f, A.DOOR + 16, 100, 1116, 104, 8)
        if f >= A.LAST: stick(img, 'Ask the cat.', s['strap'], 540, 470, 118, -3, back((f - A.LAST + 1) / 7, 2.))
    else:
        g = f - s['s']; q = s['q']; z = fit(q, 530, 225)
        if g < (3 if s['near'] else 0): h = f - s['a'] + (9 if s['a'] == 0 else 0); put(img, q, RIGHT, 1165, z, align='r', k=(1 + .7 * max(0, A.u(f)) * (s['a'] == 0 and g < 0)) * (.5 + .5 * back((h + 1) / 6, 2.4)) * (1 - .3 * clamp(g / 3)), alpha=clamp(1 - g / 3), rot=(1 - back((h + 1) / 7)) * 10)
        elif not s['near']: put(img, s['r'], RIGHT, 1165, fit(s['r'], 530, 225), align='r', k=.6 + .4 * back((g + 1) / 5, 2.8))
        if s['near'] and g >= 4: stick(img, s['r'], s['strap'], 540, 440, fit(s['r'], 720, 190), -4, back((g - 3) / 6, 2.4))
    im = np.clip(img + np.random.default_rng(f).normal(0, .8, img.shape[:2])[..., None], 0, 255).astype(np.uint8); p = os.path.join(out, f'{f:04d}.jpg'); cv2.imwrite(p, cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96]); return p


def check(P, D):
    """is each picture there, for EVERY picture of the film?"""
    miss = [n for f in range(A.N) for n in (os.path.join(D, A.clock(f)[0] + '.png'), os.path.join(P, f"{(A.shot(f) or A.S[-1])['k']}-{A.u(f):+.2f}.png")) if not os.path.exists(n)] + [n for s in A.S if not os.path.exists(n := os.path.join(P, s['k'] + '-big.png'))]
    print('missing', len(miss), sorted(set(miss))[:20]); return bool(miss)


if __name__ == '__main__':
    if sys.argv[1] == 'check': sys.exit(check(*sys.argv[2:4]))
    P, D, out = sys.argv[1:4]; look = os.environ.get('LOOK'); t = os.path.join(out, 'pictures'); os.makedirs(t, exist_ok=True)
    if not look and check(P, D): sys.exit(1)
    with ProcessPoolExecutor(int(os.environ.get('CORES', os.cpu_count()))) as ex: list(ex.map(picture, [(f, P, D, t) for f in ([int(x) for x in look.split(',')] if look else range(A.N))], chunksize=6))
    if not look: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(t, '%04d.jpg'), '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(out, 'ask.mp4')], check=True)
