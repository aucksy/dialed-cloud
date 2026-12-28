"""ads.dials: draws the dial of each frame. python ads/dials.py work.json out/   -> out/<n>.png and out/index.json"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [H, os.path.join(os.path.dirname(H), 'forge')]
import numpy as np
from PIL import Image
import shots


def state(kind, name, f):
    return shots.REELS[name][0](f) if kind == 'reel' else shots.STILLS[name][0]


def one(a):
    from look import look
    n, (d, size), out = a
    raw = lambda face, conf, dark=False: look('Lucent-' + face, time=d['time'], tilt=d['tilt'], size=size, conf={k: str(v) for k, v in conf.items()}, date=d.get('date', '2026-06-17'), ambient=dark or bool(d.get('ambient')))
    def draw(face, conf, dark=False):
        im = raw(face, conf, dark)
        if not dark: return im
        a = np.asarray(im.convert('RGB'), np.float32); y, x = np.mgrid[:size, :size]      # in the dark only the paint shines at the edge, not a bit of the metal ring
        edge = np.clip((np.hypot(x - size / 2, y - size / 2) / (size / 2) - .74) / .02, 0, 1); green = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) * 1.02 - 2) / 6, 0, 1)
        return Image.fromarray(np.uint8(a * (1 - edge * (1 - green))[..., None] + .5))
    k = d.get('night', 0)      # the light goes out: the always-on picture of the face comes through
    im = draw(d['face'], d['conf'], k >= 1)
    if 0 < k < 1:
        im = Image.fromarray(np.uint8(np.asarray(im.convert('RGB'), np.float32) * (1 - k) + np.asarray(draw(d['face'], d['conf'], True).convert('RGB'), np.float32) * k + .5))
    if d.get('from'):      # the new face opens from the middle, like an iris
        old, k = draw(d['from'][0], d['from'][1]), d['open']
        y, x = np.mgrid[:size, :size]
        r = np.hypot(x - size / 2, y - size / 2) / (size / 2)
        m = np.clip((k * 1.16 - r) / 0.16, 0, 1)[..., None]
        m = m * m * (3 - 2 * m)
        im = Image.fromarray(np.uint8(np.asarray(im.convert('RGB'), np.float32) * m + np.asarray(old.convert('RGB'), np.float32) * (1 - m) + .5))
    p = os.path.join(out, f'{n}.png')
    im.save(p, compress_level=1)
    v = np.asarray(im, np.float32)[: int(size * 0.55), int(size * .2): int(size * .8)] / 255   # the sky: the upper half
    return n, p, [float(c) for c in (v ** 2.2).mean((0, 1))]


if __name__ == '__main__':
    work, out = json.load(open(sys.argv[1])), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    seen, todo, idx = {}, [], {}
    for w in work:
        st = state(*w)
        key = json.dumps([st['dial'], st['size']], sort_keys=True)
        if key not in seen:
            seen[key] = len(todo)
            todo.append((len(todo), (st['dial'], st['size']), out))
        idx['/'.join(map(str, w))] = seen[key]
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        res = {n: (p, c) for n, p, c in ex.map(one, todo)}
    json.dump({k: res[n] for k, n in idx.items()}, open(os.path.join(out, 'index.json'), 'w'))
    print(len(work), 'frames,', len(todo), 'dials')
