"""ads.cut_closer: the endless dive of ads/closer.py. Out: dialed-closer.mp4 (1080 x 1920), closer-square.mp4, closer-wide.mp4 (1920 x 1080), covers and a sheet.
LOOK=30,55 draws only these pictures. PART=2/6 one part, PART=join puts the parts together."""
import cmath, math, os, subprocess, sys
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


@lru_cache(4)
def plate(src, k):
    w = K.W[k]; out = []
    for n in (k, 10 + k):
        p = os.path.join(src, f'closer-{n:04d}.png'); im = cv2.imread(p)
        if im is None:
            im = np.full((800, 800, 3), rgb(w['room']), np.float32); q = 400 / (K.NEAR if n >= 10 else K.HALF)
            cv2.rectangle(im, (int(400 - .5 * q), 0), (int(400 + .5 * q), 800), rgb(w['strap']).tolist(), -1); cv2.circle(im, (400, 400), int(1.22 * q), [190, 190, 195], -1, cv2.LINE_AA); cv2.circle(im, (400, 400), int(1.06 * q), [3, 3, 3], -1, cv2.LINE_AA)
        else: im = cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32)
        out.append(im / 255)
    far = pyr(lin(out[0])); n = out[1]; s = n.shape[0]; x = np.minimum(np.arange(s) + .5, s - np.arange(s) - .5) / (s * .03); a = np.clip(x, 0, 1); a = np.minimum(a[:, None], a[None]); a = (a * a * (3 - 2 * a)).astype(np.float32)
    R = s / 2 / K.NEAR; x0 = int(s / 2 - R) - 2; m = s - 2 * x0; yy, xx = np.mgrid[:m, :m].astype(np.float32); h = np.hypot(xx - m / 2 + .5, yy - m / 2 + .5)
    return far, lin(n), a, x0, m, untone(lin(n[x0:x0 + m, x0:x0 + m])), np.clip(R * .997 - h + .5, 0, 1)[..., None], R


def near(src, k, t):
    """The watch k, near, with its dial at this moment, as light, with a soft edge (4 channels)."""
    far, n, a, x0, m, base, disc, R = plate(src, k % K.N); w = K.W[k % K.N]; u = t - arrive(k); s = int(os.environ.get('DIAL', 2 * round(R)))
    tilt = round(w['sway'] * math.sin(2 * math.pi * u / 4) * 2) / 2
    d = bare(w['face'], K.tm(w['sec'] + u), tilt, s, tuple(sorted(w['conf'].items())), '2026-06-17', False)[..., :3]; q = 2 * R / s; o = m / 2 - R
    d = cv2.warpAffine(d, np.float32([[q, 0, o + q / 2 - .5], [0, q, o + q / 2 - .5]]), (m, m), flags=cv2.INTER_LINEAR if q >= .7 else cv2.INTER_AREA)
    y = n.copy(); y[x0:x0 + m, x0:x0 + m] = np.clip(tone(base + GLASS * d * disc), 0, 1); return pyr(np.dstack([y * a[..., None], a]))


@lru_cache(12)
def text(k, form):
    """The words stand in the room, over the watch: they come nearer with it and fly past us. 4 channels, at 1.5 times the size of the film."""
    W, H, cx, cy, s0, x, y, z = FORM[form]; w = K.W[k % K.N]; q = 1.5; G = (int(W * q), int(H * q)); c = ink(w['room']); a = np.zeros((G[1], G[0], 3), np.float32); L = []
    if w['say'] is None:
        g = .80 if form == 'square' else 1; y0 = {'tall': 338, 'square': 112, 'wide': 470}[form]; b = {'tall': 128, 'square': 104, 'wide': 122}[form]
        L = [('DIALED', y0, b, 'mark', .20), ('Living watch faces', y0 + 76 * g, 42 * g, 'strong', 0), ('For watches with Wear OS 6 or later.', y0 + 142 * g, 31 * g, 'text', 0), ('Free to start, with in-app purchases.', y0 + 186 * g, 31 * g, 'text', 0)]
    elif w['say']:
        rows = w['say'] if form == 'wide' else (' '.join(w['say']),); y0 = y + (.36 * z if form == 'wide' and len(rows) == 1 else 0)
        L = [(s, y0 + i * z * 1.0, z, 'strong', -.022) for i, s in enumerate(rows)]
    if not L: return None
    for s, yy, z, f, tr in L: T.line(a, s, (x + (z * tr / 2 if tr > 0 else 0)) * q, yy * q, f, int(round(z * q)), tr, (1, 1, 1), 'c')
    m = a[..., 0]; r = np.where(m.max(1) > 0)[0]; y0, y1 = max(0, r[0] - 6), min(G[1], r[-1] + 7); m = m[y0:y1]
    return pyr(np.dstack([m[..., None] * lin(np.float32(c) / 255), m])), q, y0


def lay(o, L, A, B, o0, k, W, H, solid=False):
    """Puts the picture L (with its smaller copies) on o. One of its points is o0 + k * w in the room; the room stands at A, B."""
    z = abs(A) / k; i = 0
    while z < .72 and i < len(L) - 1: i += 1; z *= 2
    a = L[i]; f = L[0].shape[1] / a.shape[1]; g = A / k * f; h = A * (complex(.5 * f - .5, .5 * f - .5) - o0) / k + B - complex(0, 0)
    M = np.float32([[g.real, -g.imag, h.real], [g.imag, g.real, h.imag]])
    r = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if solid else cv2.BORDER_CONSTANT, borderValue=0)
    return r if solid else o * (1 - r[..., 3:]) + r[..., :3]


@lru_cache(3)
def grid(W, H): y, x = np.mgrid[:H, :W].astype(np.float32); return x, y


def room(src, k, nr, A, B, form):
    W, H, cx, cy, s0, *_ = FORM[form]; far = plate(src, k % K.N)[0]; s = far[0].shape[0]; o = lay(None, far, A, B, complex(s / 2 - .5, s / 2 - .5), s / 2 / K.HALF, W, H, True)
    s = nr[0].shape[0]; o = lay(o, nr, A, B, complex(s / 2 - .5, s / 2 - .5), s / 2 / K.NEAR, W, H); x = text(k % K.N, form)
    if x: q = x[1]; o = lay(o, x[0], A, B, complex(cx * q, cy * q - x[2]), s0 * q, W, H)
    return o


def draw(src, t, form, NR):
    W, H, *_ = FORM[form]; beat = lambda t: 1 + .011 * math.exp(-((t + 1e-6) % K.BEAT) * 9); C = complex(FORM[form][2], FORM[form][3])
    a, b = place(t, form), place(min(t + .6 / FPS, arrive(place(t, form)[0] + 1) - 1e-6), form); ext = abs(b[1][0] - a[1][0]) / abs(a[1][0]) * math.hypot(W, H) / 2 * .8; n = int(min(30, max(1, ext / 3.2))); acc = 0
    for j in range(n):
        g = min(t + .6 / FPS * (j / n), arrive(a[0] + 1) - 1e-6); k, (A, B), (A2, B2), o = place(g, form); z = beat(t); A, A2, B, B2 = A * z, A2 * z, C + (B - C) * z, C + (B2 - C) * z
        rad = abs(A) * hole(k)[1] * o; full = o >= 1 and rad > max(abs(complex(x, y) - B2) for x in (0, W) for y in (0, H)) + 2
        im = None if full else room(src, k, NR(k), A, B, form)
        if o > 0 and rad > .5:
            q = room(src, k + 1, NR(k + 1), A2, B2, form)
            if full: im = q
            else:
                x, y = grid(W, H); dx, dy = x - B2.real, y - B2.imag; h = np.hypot(dx, dy); side = (-dx * .6 - dy * .8) / (h + 1e-3)         # the light comes from the top left
                rim = max(1.2, .030 * rad); m = np.clip(rad - h + .5, 0, 1); mr = np.clip(rad + rim - h + .5, 0, 1); d = (rad - h) / rad
                sh = np.clip(1 - d / (.10 + .10 * np.clip(side, 0, 1)), 0, 1) ** 1.6 * (.42 + .30 * side); q = q * (1 - sh)[..., None]
                ring = (.50 - .34 * side + .30 * np.clip(-side, 0, 1) ** 3)[..., None] * np.float32((1., .93, .84))
                im = im * (1 - mr[..., None]) + (ring * (1 - m[..., None]) + q * m[..., None]) * mr[..., None]
        acc = acc + im
    return T.bloom(255 * srgb(np.clip(acc / n, 0, 1)), .05, W)


def one(a):
    f, src, forms = a; cv2.setNumThreads(1); t = f / FPS; memo = {}
    def NR(k):
        if k not in memo: memo[k] = near(src, k, t)
        return memo[k]
    return [np.clip(T.grain(draw(src, t, form, NR), f, .8) + .5, 0, 255).astype(np.uint8) for form in forms]


def film(src, mus, dst, only=None):
    n = int(os.environ.get('CORES') or os.cpu_count()); forms = os.environ.get('FORMS', 'tall,square,wide').split(','); small = lambda a, h: cv2.resize(a, (a.shape[1] * h // a.shape[0], h), interpolation=cv2.INTER_AREA)
    only = only or [int(x) for x in os.environ.get('LOOK', '').split(',') if x]; name = lambda k: 'dialed-closer.mp4' if k == 'tall' else f'closer-{k}.mp4'
    if only:
        S = {k: [] for k in forms}
        with ProcessPoolExecutor(n) as ex:
            for f, r in zip(only, ex.map(one, [(f, src, forms) for f in only])):
                for k, a in zip(forms, r): jpg(os.path.join(dst, f'closer-test-{f:04d}-{k}.jpg'), a); S[k].append(small(a, 480))
        for k, v in S.items(): v += [np.zeros_like(v[0])] * (-len(v) % 8); jpg(os.path.join(dst, f'closer-sheet-{k}.jpg'), np.vstack([np.hstack(v[i:i + 8]) for i in range(0, len(v), 8)]), 90)
        return
    part = os.environ.get('PART', '')
    if '/' in part:
        i, m = map(int, part.split('/')); R = range(N * i // m, N * (i + 1) // m)
        P = [subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FORM[k][0]}x{FORM[k][1]}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', os.path.join(dst, f'{k}-{i:02d}.mkv')], stdin=subprocess.PIPE) for k in forms]
        with ProcessPoolExecutor(n) as ex:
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
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', o, '-vf', 'fps=3,scale=-2:300,tile=12x4', '-frames:v', '1', os.path.join(dst, f'closer-sheet-{k}.jpg')], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.1', '-i', o, '-frames:v', '1', '-q:v', '1', os.path.join(dst, f'closer-cover-{k}.jpg')], check=True); print(k, c)


if __name__ == '__main__': film(*sys.argv[1:4])
