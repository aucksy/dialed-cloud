"""ads.wheredials: the dials of every picture, drawn from the real files of the faces at the real second.   python ads/wheredials.py <out> <percent> [part/parts] [LOOK=seconds]"""
import os, sys, time
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, os.path.join(R, 'forge')]
import where as A


def jobs(t, pct):
    for k in A.seen(t):
        if A.iris(k, t) > .995: continue
        e, _, f = A.eye(k, t); px = 2 * f / sum(x * x for x in e) ** .5 * pct / 100
        yield t, k, next((q for q in (360, 480, 640, 800, 960, 1200) if q > 1.15 * px), 1440)


def one(a):
    from look import look
    (t, k, size), out = a; p = os.path.join(out, f'{round(t * 1000):06d}-{k}.png')
    if not os.path.exists(p): look(os.path.join(R, 'Lucent-' + A.FACES[k]), size=size, time=A.clock(t), date='2026-06-17', tilt=round(A.tilt(t), 2)).convert('RGB').save(p, compress_level=1)


def times(part, parts): T = [float(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else [f / A.FPS for f in range(A.N)]; return [t for i, t in enumerate(T) if i % parts == part]


if __name__ == '__main__':
    out, pct = os.path.abspath(sys.argv[1]), int(sys.argv[2]); i, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); os.makedirs(out, exist_ok=True); b = time.time(); J = [(j, out) for t in times(i, n) for j in jobs(t, pct)]
    with ProcessPoolExecutor(int(os.environ.get('CPUS', os.cpu_count()))) as ex: list(ex.map(one, J, chunksize=2))
    print(len(J), 'dials', round(time.time() - b), 's')
