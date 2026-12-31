"""ads.cut_closer: the endless dive of ads/closer.py. Out: dialed-closer.mp4 (1080 x 1920), closer-square.mp4, closer-wide.mp4 (1920 x 1080), covers and a sheet.
LOOK=30,55 draws only these pictures. PART=2/6 one part, PART=join puts the parts together."""
import cmath, faulthandler, math, multiprocessing, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import cv2
import numpy as np
import shots
import closer as K, words as T
from cut_pop import ink
from cut_tick import tone, untone, GLASS
from cut_story import jpg
from dials import bare, lin, srgb

FPS, N = 30, int(K.END * 30)
# width, height, middle of the watch, size of the dial, middle of the words, their base line and size
FORM = {'tall': (1080, 1920, 540, 1062, 354, 540, 424, 168), 'square': (1080, 1080, 540, 655, 290, 540, 190, 132), 'wide': (1920, 1080, 1250, 540, 398, 392, 470, 168)}
rgb = lambda h: np.float32([int(h[i:i + 2], 16) for i in (1, 3, 5)])
smooth = lambda v: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(1., max(0., v)))


def arrive(k): return K.W[k % K.N]['at'] + K.END * (k // K.N)


def hole(k): x, y, r = K.W[k % K.N]['hole']; return complex(x, -y), r


def place(t, form):
    """The world k that is round us, how far we are on the way to the next one, and where both stand: screen = A * w + B."""
    k = max(i for i in range(-1, K.N) if arrive(i) <= t + 1e-9); D = arrive(k + 1) - arrive(k); W, H, cx, cy, s0, *_ = FORM[form]
    c, r = hole(k); lam = K.WIN / r * cmath.exp(-1j * math.radians(K.W[k % K.N]['roll'])); C = complex(cx, cy); f = (C - lam * (C + s0 * c)) / (1 - lam)
    u = t - arrive(k); d = K.DIVE[k % K.N]; slow = .045 * D / abs(math.log(abs(lam))); e = slow * u / D + (1 - slow) * smooth((u - D + d) / d) ** 1.0
    z = cmath.exp(e * cmath.log(lam)); A, B = z * s0, f + z * (C - f)
    v = (u - D + d + .16) / .34; o = 0. if v <= 0 else 1. if v >= 1 else 1 + 2.4 * (v - 1) ** 3 + 1.4 * (v - 1) ** 2
    return k, (A, B), (A * r / K.WIN * cmath.exp(1j * math.radians(K.W[k % K.N]['roll'])), A * c + B), o


def pyr(a):
    L = [a]
    while L[-1].shape[0] > 90: L.append(cv2.resize(L[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return L


NAME = 'closer'
FAR, NEARPX = 3000, 1800
TO_LIGHT = lin(np.arange(256, dtype=np.float32) / 255)
u8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8)


def spot(im, half):
    """The part of the picture where the dial stands, as light without the last tone, ready for the dial of each moment."""
    s = im.shape[0]; R = s / 2 / half; x0 = int(s / 2 - R) - 2; m = s - 2 * x0; yy, xx = np.mgrid[:m, :m].astype(np.float32); h = np.hypot(xx - m / 2 + .5, yy - m / 2 + .5)
    return x0, m, R, untone(lin(np.float32(im[x0:x0 + m, x0:x0 + m]) / 255)), np.clip(R * .997 - h + .5, 0, 1)[..., None].astype(np.float32)


@lru_cache(4)
def plate(src, k):
    w = K.W[k]; out = []
    for n, px in ((w.get('pic', k), FAR), (getattr(K, 'NEARNO', 10) + w.get('pic', k), NEARPX)):
        im = cv2.imread(os.path.join(src, f'{getattr(K, "NAME", "closer")}-{n:04d}.png'))
        if im is None:
            im = np.full((800, 800, 3), rgb(w['room']), np.float32); q = 400 / (K.NEAR if n >= getattr(K, 'NEARNO', 10) else K.HALF)
            cv2.rectangle(im, (int(400 - .5 * q), 0), (int(400 + .5 * q), 800), rgb(w['strap']).tolist(), -1); cv2.circle(im, (400, 400), int(1.22 * q), [190, 190, 195], -1, cv2.LINE_AA); cv2.circle(im, (400, 400), int(1.06 * q), [3, 3, 3], -1, cv2.LINE_AA)
        else: im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
        out.append(im.astype(np.uint8))
    far = cv2.resize(out[0], (FAR, FAR), interpolation=cv2.INTER_CUBIC); g = int(round(FAR * K.NEAR / K.HALF / 2)) * 2; n = cv2.resize(out[1], (g, g), interpolation=cv2.INTER_AREA).astype(np.float32)
    x = np.clip(np.minimum(np.arange(g) + .5, g - np.arange(g) - .5) / (g * .04), 0, 1); a = np.minimum(x[:, None], x[None]); a = (a * a * (3 - 2 * a)).astype(np.float32)[..., None]; o = (FAR - g) // 2      # the near picture has finer metal
    far[o:o + g, o:o + g] = np.clip(far[o:o + g, o:o + g] * (1 - a) + n * a + .5, 0, 255).astype(np.uint8); near = cv2.resize(out[1], (NEARPX, NEARPX), interpolation=cv2.INTER_AREA)
    return far, spot(far, K.HALF), near, spot(near, K.NEAR)


@lru_cache(12)
def words(src, k, form):
    """The words stand in the room, over the watch: they come nearer with it and fly past us. A piece of the far picture with the words on it, and where it belongs."""
    W, H, cx, cy, s0, x, y, z = FORM[form]; w = K.W[k]; q = FAR / 2 / K.HALF / s0; c = ink(w['room']); L = []
    if w['say'] is None:
        y0, b, g, m = {'tall': (384, 122, (74, 134, 178), (42, 31)), 'square': (158, 84, (50, 92, 124), (32, 24)), 'wide': (470, 122, (76, 142, 186), (42, 31))}[form]
        L = [('DIALED', y0, b, 'mark', .20), ('Living watch faces', y0 + g[0], m[0], 'strong', 0), ('For watches with Wear OS 6 or later.', y0 + g[1], m[1], 'strong', 0), ('Free to start, with in-app purchases.', y0 + g[2], m[1], 'strong', 0)]
    elif w['say']:
        rows = w['say'] if form == 'wide' else (' '.join(w['say']),); y0 = y + (.36 * z if form == 'wide' and len(rows) == 1 else 0); L = [(s, y0 + i * z, z, 'strong', -.022) for i, s in enumerate(rows)]
    if not L: return None
    o = np.zeros((int(H * q), int(W * q), 3), np.float32)
    for s, yy, z, f, tr in L: T.line(o, s, (x + (z * tr / 2 if tr > 0 else 0)) * q, yy * q, f, int(round(z * q)), tr, (1, 1, 1), 'c')
    m = o[..., 0]; r, l = np.where(m.max(1) > 0)[0], np.where(m.max(0) > 0)[0]; m = m[r[0]:r[-1] + 1, l[0]:l[-1] + 1, None]; X, Y = int(round(FAR / 2 + l[0] - cx * q)), int(round(FAR / 2 + r[0] - cy * q)); h, v = m.shape[:2]
    assert X >= 0 and Y >= 0 and X + v <= FAR, (form, k, X, Y, v)
    return X, Y, np.clip(plate(src, k)[0][Y:Y + h, X:X + v] * (1 - m) + np.float32(c) * m + .5, 0, 255).astype(np.uint8)


def alive(src, k, t, close):
    """The room k (or the watch in it, near) with the dial of this moment."""
    j = k % K.N; far, sf, near, sn = plate(src, j); im, (x0, m, R, base, disc) = (near, sn) if close else (far, sf); w = K.W[j]; u = t - arrive(k); s = int(2 * round(R)); tilt = round(w['sway'] * math.sin(2 * math.pi * u / 4) * 2) / 2
    d = np.float32(bare(w['face'], K.tm(w['sec'] + u), tilt, s, tuple(sorted(w['conf'].items())), w.get('date', '2026-06-17'), False)[..., :3]); o = m / 2 - s / 2; d = cv2.warpAffine(d, np.float32([[1, 0, o], [0, 1, o]]), (m, m), flags=cv2.INTER_LINEAR)
    im = im.copy(); im[x0:x0 + m, x0:x0 + m] = u8(srgb(np.clip(tone(base + GLASS * d * disc), 0, 1))); return im


@lru_cache(3)
def grid(W, H): y, x = np.mgrid[:H, :W].astype(np.float32); return x, y


def room(L, half, A, B, W, H):
    """The room L (a picture and its smaller copies) as light. It stands at A, B."""
    s = L[0].shape[0]; k = s / 2 / half; z = abs(A) / k; i = 0
    while z < .72 and i < len(L) - 1: i += 1; z *= 2
    f = 2 ** i; g = A / k * f; h = A * (complex(.5 * f - .5, .5 * f - .5) - complex(s / 2 - .5, s / 2 - .5)) / k + B
    return cv2.LUT(cv2.warpAffine(L[i], np.float32([[g.real, -g.imag, h.real], [g.imag, g.real, h.imag]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), TO_LIGHT)


def draw(src, t, form, get):
    W0, H0, *_ = FORM[form]; beat = lambda t: 1 + .011 * math.exp(-((t + 1e-6) % K.BEAT) * 9); C = complex(FORM[form][2], FORM[form][3])
    stop = arrive(place(t, form)[0] + 1) - 1e-6; a, b = place(t, form), place(min(t + .6 / FPS, stop), form); ext = abs(b[1][0] - a[1][0]) / abs(a[1][0]) * math.hypot(W0, H0) / 2 * .8
    q = .5 if ext > 44 else 1.; W, H = int(W0 * q), int(H0 * q); n = int(min(32, max(1, ext * q / 2.2))); acc = np.zeros((H, W, 3), np.float32)      # what is fast is soft: then half the size is enough
    for j in range(n):
        g = min(t + .6 / FPS * (j / n), stop); k, (A, B), (A2, B2), o = place(g, form); z = beat(t); A, A2, B, B2 = A * z * q, A2 * z * q, (C + (B - C) * z) * q, (C + (B2 - C) * z) * q
        rad = abs(A) * hole(k)[1] * o; full = o >= 1 and rad > max(abs(complex(x, y) - B2) for x in (0, W) for y in (0, H)) + 2
        def one(k, A, B):
            close = max(abs(complex(x, y) - B) for x in (0, W) for y in (0, H)) < abs(A) * (K.NEAR - .02); return room(get(k, close, form), K.NEAR if close else K.HALF, A, B, W, H)
        if full: acc += one(k + 1, A2, B2); continue
        im = one(k, A, B)
        if o > 0 and rad > .5:
            rim = max(1.2, .030 * rad); e = rad + rim + 2; x0, x1, y0, y1 = max(0, int(B2.real - e)), min(W, int(B2.real + e) + 1), max(0, int(B2.imag - e)), min(H, int(B2.imag + e) + 1)
            if x1 > x0 and y1 > y0:
                i = one(k + 1, A2, B2)[y0:y1, x0:x1]; x, y = grid(W, H); dx, dy = x[y0:y1, x0:x1] - B2.real, y[y0:y1, x0:x1] - B2.imag; h = np.sqrt(dx * dx + dy * dy); side = (-dx * .6 - dy * .8) / (h + 1e-3)         # the light comes from the top left
                m = np.clip(rad - h + .5, 0, 1); mr = np.clip(rad + rim - h + .5, 0, 1); d = (rad - h) / rad
                sh = np.clip(1 - d / (.10 + .10 * np.clip(side, 0, 1)), 0, 1); sh = sh * np.sqrt(sh) * (.42 + .30 * side); ring = (.50 - .34 * side + .30 * np.clip(-side, 0, 1) ** 3)[..., None] * np.float32((1., .93, .84))
                im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - mr[..., None]) + (ring * (1 - m[..., None]) + i * ((1 - sh) * m)[..., None]) * mr[..., None]
        acc += im
    o = 255 * srgb(np.clip(acc / n, 0, 1)); o = o if q == 1 else cv2.resize(o, (W0, H0), interpolation=cv2.INTER_CUBIC); return T.bloom(o, .05, W0)


def pool(n):
    """Each worker starts clean. A copy of a process that has used OpenCV threads can stand still for ever (31 Dec: 4 hours lost)."""
    return ProcessPoolExecutor(n, mp_context=multiprocessing.get_context('spawn'), initializer=cv2.setNumThreads, initargs=(1,))


def one(a):
    f, src, forms = a; faulthandler.dump_traceback_later(400, exit=True); t = f / FPS; memo = {}
    def get(k, close, form):
        if (k, close) not in memo: memo[k, close] = alive(src, k, t, close)
        if close: return memo.setdefault((k, close, 'p'), None) or memo.__setitem__((k, close, 'p'), [memo[k, close]]) or memo[k, close, 'p']
        if (k, form) not in memo:
            im = memo[k, close]; w = words(src, k % K.N, form)
            if w: im = im.copy(); X, Y, p = w; im[Y:Y + p.shape[0], X:X + p.shape[1]] = p
            memo[k, form] = pyr(im)
        return memo[k, form]
    return [np.clip(T.grain(draw(src, t, form, get), f, .8) + .5, 0, 255).astype(np.uint8) for form in forms]


def film(src, mus, dst, only=None):
    os.makedirs(dst, exist_ok=True)
    n = int(os.environ.get('CORES') or os.cpu_count()); forms = os.environ.get('FORMS', 'tall,square,wide').split(','); small = lambda a, h: cv2.resize(a, (a.shape[1] * h // a.shape[0], h), interpolation=cv2.INTER_AREA)
    only = only or [int(x) for x in os.environ.get('LOOK', '').split(',') if x]; name = lambda k: f'dialed-{NAME}.mp4' if k == 'tall' else f'{NAME}-{k}.mp4'
    if only:
        S = {k: [] for k in forms}
        with pool(n) as ex:
            for f, r in zip(only, ex.map(one, [(f, src, forms) for f in only])):
                for k, a in zip(forms, r): jpg(os.path.join(dst, f'{NAME}-test-{f:04d}-{k}.jpg'), a); S[k].append(small(a, 480))
                print('drawn', f, flush=True)
        for k, v in S.items(): v += [np.zeros_like(v[0])] * (-len(v) % 8); jpg(os.path.join(dst, f'{NAME}-sheet-{k}.jpg'), np.vstack([np.hstack(v[i:i + 8]) for i in range(0, len(v), 8)]), 90)
        return
    part = os.environ.get('PART', '')
    if '/' in part:
        i, m = map(int, part.split('/')); R = range(N * i // m, N * (i + 1) // m)
        P = [subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FORM[k][0]}x{FORM[k][1]}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', os.path.join(dst, f'{k}-{i:02d}.mkv')], stdin=subprocess.PIPE) for k in forms]
        with pool(n) as ex:
            for f, r in zip(R, ex.map(one, [(f, src, forms) for f in R], chunksize=2)):
                for q, x in zip(P, r): q.stdin.write(x.tobytes())
                if f % 10 == 0: print('drawn', f, flush=True)
        for q in P: q.stdin.close(); assert q.wait() == 0
        return
    assert part == 'join', 'use parts'
    for k in forms:
        L = sorted(x for x in os.listdir(src) if x.startswith(k + '-') and x.endswith('.mkv')); open('list.txt', 'w').write(''.join(f"file '{os.path.abspath(os.path.join(src, x))}'\n" for x in L)); o = os.path.join(dst, name(k))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'list.txt', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', o], check=True)
        c = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', o], capture_output=True, text=True).stdout.strip().strip(',')); assert c == N, (k, c)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-vf', 'fps=3,scale=-2:300,tile=12x4', '-frames:v', '1', os.path.join(dst, f'{NAME}-sheet-{k}.jpg')], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.1', '-i', o, '-frames:v', '1', '-q:v', '1', os.path.join(dst, f'{NAME}-cover-{k}.jpg')], check=True); print(k, c)


if __name__ == '__main__': film(*sys.argv[1:4])
