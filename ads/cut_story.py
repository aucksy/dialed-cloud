"""ads.cut_story: the pictures of a story + its words + the last card + its sound = the films. Called by cut.py.
Out: dialed-<name>.mp4, <name>-square.mp4, <name>-sheet.jpg, <name>-cover.jpg. If only some pictures are there (a test): <name>-test-<frame>.jpg and the sheet of them."""
import math, os, subprocess
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
import cards, shots, story, words as T
from cut import end, middle, say
from shots import FPS, ease

SQ = 1080


def lin(a): return (a / 255) ** 2.2


def picture(name, f, src):
    """The picture of Blender; in a dissolve two of them, mixed as light."""
    S = story.load(name.removesuffix('.wide'))
    f = min(f, S['still'] - 1)
    w, h = shots.SIZE.get(name, (1080, 1920))
    def read(n):
        im = cv2.cvtColor(cv2.imread(os.path.join(src, f'{n}-{f:04d}.png')), cv2.COLOR_BGR2RGB)
        return (cv2.resize(im, (w, h), interpolation=cv2.INTER_CUBIC) if im.shape[1] != w else im).astype(np.float32)
    im = read(name)
    if story.melting(name.removesuffix('.wide'), f):
        k = story.melt(name.removesuffix('.wide'), f)
        im = 255 * mix(lin(read(name + '.b')), lin(im), k, story.how(name.removesuffix('.wide'), f)) ** (1 / 2.2)
    return im


def mix(a, b, k, how):
    """a goes, b comes (light, 0 to 1). 'melt': both at the same time. 'dip': a goes dark, then b comes. 'words': the same view with other
    words and numbers on the dial: what is broad (the light of the moon) melts, what is thin (letters) goes first and comes after, never both."""
    out, first, last = a * (1 - k) + b * k, max(0, 1 - 2 * k), max(0, 2 * k - 1)
    if how == 'dip': return a * first + b * last
    if how != 'words': return out
    A, B = a ** .4545, b ** .4545
    z = 2 * round(a.shape[0] / 128) + 1
    ring = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
    bare = lambda im: cv2.morphologyEx(im, cv2.MORPH_OPEN, ring(z))      # the dial without its thin letters
    w = np.clip(cv2.GaussianBlur(cv2.dilate(np.maximum(A.max(2) - bare(A.max(2)), B.max(2) - bare(B.max(2))), ring(9)), (0, 0), 3) / .05 - .4, 0, 1)
    same = cv2.dilate(np.abs(A - B).max(2), ring(2 * z + 1)) < .06      # nothing changes near here
    lit = cv2.dilate((np.maximum(bare(A.min(2)), bare(B.min(2))) > .13).astype(np.float32), ring(4 * z + 1))      # the moon (grey) and the ring beside it
    w = (w * (1 - cv2.GaussianBlur(np.maximum(lit, same.astype(np.float32)), (0, 0), 5)))[..., None]
    low = cv2.GaussianBlur(bare(np.minimum(A, B)), (0, 0), 4) ** 2.2
    return out * (1 - w) + (low + (a - low) * first + (b - low) * last) * w


def lens(im, dark):
    """What shines glows into the lens. In the dark also the paint does it, softly and wide, in its own colour."""
    if dark < 1: im = T.bloom(im, .16 * (1 - .5 * dark), max(im.shape[:2]) * 1080 / 1920)
    if dark > 0:
        s = np.clip(cv2.resize(im, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA) - 46, 0, None)
        g = sum(cv2.GaussianBlur(s, (0, 0), r) * k for r, k in ((3, .40), (10, .32), (34, .42)))
        im = 255 - (255 - np.clip(im, 0, 255)) * (1 - np.clip(cv2.resize(g, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR) * .40 * dark / 255, 0, 1))
    return im


def fit(text, size, wide):
    w = T.width(text, 'head', size, .012)
    return size * min(1, wide / w)


def write(img, S, t, form, top=0):
    """The words. Tall: from 14% to 65% of the height. Square: near the top. Wide: at the left."""
    for w in S.get('words', []):
        a, b = w['from'], w['to']
        if not a - .5 <= t <= b + .1: continue
        n, slow = len(w['lines']), w.get('slow', .05)
        size = w.get('size', 96 if n > 1 else 104)
        if form == 'wide':
            size = min(fit(s, w.get('wide_size', 118), 830) for _, s in w['lines'])
            y0, x, al = 578 - (n - 1) * size * .56, 132, 'l'
        else:
            size = min(fit(s, size, 900) for _, s in w['lines'])
            if form == 'square': size *= .74      # small and high: two lines end above the dial, or on its metal ring
            y0, x, al = (w.get('y', 372 - (n - 1) * 26) if form == 'tall' else 65 + size * .34), 540, 'c'
        k = ease(0, 1, (t - a + .45) / .8) * (1 - ease(0, 1, (t - b + .4) / .5)) * w.get('veil', .90)      # the picture gives the words a dark place, slowly
        if form == 'wide':
            v = np.clip((1080 - np.arange(img.shape[1], dtype=np.float32)) / 660, 0, 1); img *= (1 - k * v * v * (3 - 2 * v))[None, :, None]
        elif form == 'square': T.shade(img, y0 + (n - 1) * size * 1.17 - 20, y0 + (n - 1) * size * 1.17 + 55, k)      # short: no mark of the dial goes dark
        else: T.shade(img, y0 + (n - 1) * 112 + 40, y0 + (n - 1) * 112 + 330, k)
        for i, (at, s) in enumerate(w['lines']): say(img, t, a + at, b, s, y0 + i * size * 1.17, size, slow=slow, x=x, align=al)


def finish(img, S, t, f):
    img = T.grain(img, f, 1.7)
    L = S['length']
    k = (min(1, (f + 1) / S.get('open', 6))) * (1 - ease(0, 1, (t - L + 1.0) / .95))      # from black, to black
    return np.clip(img * k + .5, 0, 255).astype(np.uint8)


def both(a):
    """One moment, tall and square (or wide)."""
    name, f, src = a
    n = name.removesuffix('.wide')
    S, t = story.load(n), f / FPS
    st = story.scene(n, f, wide=name != n)
    im = lens(picture(name, f, src), st['dark'])
    if name != n:
        write(im, S, t, 'wide')
        if S.get('end'): end(im, t, S['end']['at'], st, free=S['end'].get('free', True), size=(1920, 1080))
        return finish(im, S, t, f), None
    q = st['cam']['shift'][1]
    y0 = int(round(960 - q * 1080 - 540 - 90 * min(1, max(0, (.06 - q) / .19)))) + S.get('square_y', 0)
    y0 = min(840, max(0, y0))
    sq = im[y0:y0 + SQ].copy()
    write(im, S, t, 'tall'); write(sq, S, t, 'square')
    if S.get('end'):
        end(im, t, S['end']['at'], st, free=S['end'].get('free', True))
        end(sq, t, S['end']['at'], st, free=S['end'].get('free', True), move=(0, -y0))
    return finish(im, S, t, f), finish(sq, S, t, f)


def pipe(path, w, h, sound, seconds):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-']
        + (['-i', sound] if os.path.exists(sound) else ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo'])
        + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-x264-params', 'aq-mode=3:aq-strength=1.0:deblock=-1,-1', '-profile:v', 'high',
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-t', str(seconds), '-movflags', '+faststart', path], stdin=subprocess.PIPE)


def jpg(path, im, q=95): cv2.imwrite(path, cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])


def cover(S, name, src, out):
    c = S.get('cover')
    f = round(c['at'] * FPS) if c else -1
    if c and os.path.exists(os.path.join(src, f'{name}-{f:04d}.png')):
        im = lens(picture(name, f, src), story.scene(name, f)['dark'])
        lines = c.get('lines') or [c['line']]
        cards.film(im, lines) if max(T.width(s, 'head', 98, 0) for s in lines) < 940 else small(im, lines)
        jpg(os.path.join(out, f'{name}-cover.jpg'), np.clip(T.grain(im, 3, 1.4) + .5, 0, 255).astype(np.uint8), 96)


def small(im, lines):
    """The same cover for a long line: smaller letters."""
    T.shade(im, 240, 760, .93); T.shade(im, 1680, 1490, .82); im[:240] *= .07; im[1680:] *= .18
    z = min(fit(s, 98, 900) for s in lines)
    for i, s in enumerate(lines): T.line(im, s, 540, 410 + i * z * 1.2, 'head', z, .0, T.IVORY)
    cards.foot(im, 1624)


def film(name, src, mus, out):
    n = name.removesuffix('.wide')
    S = story.load(n)
    have = [f for f in range(S['still']) if os.path.exists(os.path.join(src, f'{name}-{f:04d}.png'))]
    w, h = shots.SIZE.get(name, (1080, 1920))
    if name == n: cover(S, n, src, out)
    if len(have) < S['still']:                 # a test: only look
        tiles = []
        with ProcessPoolExecutor(int(os.environ.get('CORES') or os.cpu_count())) as ex:
            for f, (a, b) in zip(have, ex.map(both, [(name, f, src) for f in have])):
                jpg(os.path.join(out, f'{name}-test-{f:04d}.jpg'), a)
                if b is not None and len(tiles) % 4 == 1: jpg(os.path.join(out, f'{name}-test-{f:04d}-square.jpg'), b)
                a = cv2.resize(a, (w // 4, h // 4), interpolation=cv2.INTER_AREA); cv2.putText(a, f'{f / FPS:.2f}', (6, 16), 0, .45, (150, 150, 150), 1, cv2.LINE_AA); tiles.append(a)
        row = 8 if name == n else 4
        tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % row)
        jpg(os.path.join(out, f'{name}-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + row]) for k in range(0, len(tiles), row)]), 90)
        return print(name, 'test,', len(have), 'pictures')
    sound = os.path.join(mus, n + '.wav')
    A = pipe(os.path.join(out, f'dialed-{name}.mp4'), w, h, sound, S['length'])
    B = pipe(os.path.join(out, f'{name}-square.mp4'), SQ, SQ, sound, S['length']) if name == n else None
    tiles, N = [], S['frames']
    with ProcessPoolExecutor(int(os.environ.get('CORES') or os.cpu_count())) as ex:
        for f, (a, b) in enumerate(ex.map(both, [(name, f, src) for f in range(N)], chunksize=4)):
            A.stdin.write(a.tobytes())
            if B: B.stdin.write(b.tobytes())
            if len(tiles) < 30 and f == round((len(tiles) + .5) * N / 30): tiles.append(cv2.resize(a, (w // 6, h // 6), interpolation=cv2.INTER_AREA))
    for p in (A, B):
        if p: p.stdin.close(); assert p.wait() == 0
    jpg(os.path.join(out, f'{name}-sheet.jpg'), np.vstack([np.hstack(tiles[k:k + 10]) for k in range(0, 30, 10)]), 92)
    print(name, N, 'frames, sound:', os.path.exists(sound))
