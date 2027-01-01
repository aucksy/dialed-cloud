"""ads.askdials: the dial of every picture, drawn from the real file of the face. python ads/askdials.py <out> <size> [part/parts] [LOOK=frames]"""
import os, re, sys, time
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, os.path.join(R, 'forge')]
import ask as A
FIRST = {'NEXT_EVENT': dict(TEXT='12:30', TITLE='Lunch', MONOCHROMATIC_IMAGE='CALENDAR'), 'SUNRISE_SUNSET': dict(TEXT='5:24', TITLE='', MONOCHROMATIC_IMAGE='SUN'), 'WORLD_CLOCK': dict(TEXT='00:38', TITLE='NYC', MONOCHROMATIC_IMAGE='CLOCK')}


def comps(face):
    x = open(os.path.join(R, f'Lucent-{face}/app/src/main/res/raw/watchface.xml'), encoding='utf-8').read()
    return {s: FIRST[p] for s, p in re.findall(r'<ComplicationSlot slotId="(\d+)".*?defaultSystemProvider="(\w+)"', x, re.S) if p in FIRST}


def one(a):
    from look import look
    f, out, size = a; name, t = A.clock(f); p = os.path.join(out, name + '.png')
    if not os.path.exists(p): s = A.shot(f) or A.S[-1]; size = size if s['near'] and f < A.END else min(size, 1080); look(os.path.join(R, 'Lucent-' + s['face']), size=size, time=t, comps=comps(s['face']), **s['env']).convert('RGB').save(p, compress_level=1)
    return name


if __name__ == '__main__':
    out, size = os.path.abspath(sys.argv[1]), int(sys.argv[2]); i, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); os.makedirs(out, exist_ok=True)
    F = [int(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else list(A.frames())[i::n]; t = time.time()
    with ProcessPoolExecutor(os.cpu_count()) as ex: print(len(list(ex.map(one, [(f, out, size) for f in F]))), 'dials', round(time.time() - t), 's')
