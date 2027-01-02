"""ads.catdials: the dials of every picture, drawn from the real files of the faces at the real second.   python ads/catdials.py <out> <percent> [part/parts] [LOOK=seconds]"""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, os.path.join(R, 'forge')]
import cat as A


def jobs(t, pct):
    n = A.scene(t); pose = (1.1, 6.5, 8.3, 11.8, 17.)[n]; e = lambda w, s: (lambda c: c[2] / float((w.frame(s)[0] - c[0]) @ A.unit(c[1] - c[0])))(A.camera(s))
    for k, w in enumerate(A.cast(t)):
        px = max(e(w, pose), e(w, 21.5) if n == 4 and not k else 0) * pct / 100; size = next((q for q in (360, 480, 640, 800, 960, 1200) if q > 2 * px * 1.9), 1440); yield t, w.look(t), round(w.tilt(t), 2), size


def one(a):
    from look import look
    (t, f, tilt, size), out = a; p = os.path.join(out, f'{round(t * 1000):06d}-{f}.png')
    if not os.path.exists(p): look(os.path.join(R, 'Lucent-' + f), size=size, time=A.clock(t), date='2026-06-17', tilt=tilt).convert('RGB').save(p, compress_level=1)


if __name__ == '__main__':
    out, pct = os.path.abspath(sys.argv[1]), int(sys.argv[2]); i, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); os.makedirs(out, exist_ok=True); t = time.time()
    T = [float(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else [f / A.FPS for f in range(A.N)]; J = [(j, out) for k, s in enumerate(T) if k % n == i for j in jobs(s, pct)]
    with ProcessPoolExecutor(os.cpu_count()) as ex: list(ex.map(one, J, chunksize=2))
    print(len(J), 'dials', round(time.time() - t), 's')
