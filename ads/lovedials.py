"""ads.lovedials: the dial of every picture, from the real file of the face, with the warm light on one fact. python ads/lovedials.py <out> <size> [part/parts] [LOOK=pictures]"""
import os, re, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); FACES = os.environ.get('FACES', R); sys.path[:0] = [H, os.path.join(FACES, 'forge')]
import love as V
FIRST = {'NEXT_EVENT': dict(TEXT='19:30', TITLE='Dinner', MONOCHROMATIC_IMAGE='CALENDAR')}


def comps(face):
    x = open(os.path.join(FACES, f'Lucent-{face}/app/src/main/res/raw/watchface.xml'), encoding='utf-8').read()
    return {s: FIRST[p] for s, p in re.findall(r'<ComplicationSlot slotId="(\d+)".*?defaultSystemProvider="(\w+)"', x, re.S) if p in FIRST}


def one(a):
    from look import look
    f, out, size = a; p = os.path.join(out, f'{f:04d}.png')
    if os.path.exists(p): return
    s = V.shot(f); t, d = V.clock(f)
    im = look(os.path.join(FACES, 'Lucent-' + s['face']), size=size, time=t, date=d, tilt=V.turn(f)[0], conf={'look': str(s['look'])}, comps=comps(s['face']), **{'STEP_COUNT': V.steps(f), 'HEART_RATE': V.heart(f), 'BATTERY_PERCENT': s['batt'], 'WEATHER.CHANCE_OF_PRECIPITATION': s['rain'], 'WEATHER.TEMPERATURE': s['temp'], 'UNREAD_NOTIFICATION_COUNT': 2, 'IS_24_HOUR_MODE': True})
    im = np.asarray(im.convert('RGB'), np.float32) / 255; lin = im ** 2.2; y, x = np.mgrid[1:-1:size * 1j, -1:1:size * 1j]; rest, L = V.lights(f); m = np.full((size, size), 0., np.float32)
    for lx, ly, w, g in L: m = np.maximum(m, g * np.exp(-(((x - lx) ** 2 + (y - ly) ** 2) / w ** 2) ** 1.6))
    k = rest ** 2.2 + (1.06 - rest ** 2.2) * m; cold = np.float32([.90, .97, 1.08]) if s['room'] != 'morning' else np.float32([1, 1, 1]); warm = np.float32([1.05, 1., .93]) if s['room'] != 'morning' else np.float32([1, 1, 1]); tint = cold + (warm - cold) * np.clip(m + max(0, rest - .5) * 2, 0, 1)[..., None]
    Image.fromarray((255 * np.clip(lin * k[..., None] * tint, 0, 1) ** (1 / 2.2) + .5).astype(np.uint8)).save(p, compress_level=1)


if __name__ == '__main__':
    out, size = os.path.abspath(sys.argv[1]), int(sys.argv[2]); i, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); os.makedirs(out, exist_ok=True)
    F = [int(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else [f for f in range(V.N) if f * n // V.N == i]; t = time.time()
    with ProcessPoolExecutor(int(os.environ.get('CORES', os.cpu_count()))) as ex: list(ex.map(one, [(f, out, size) for f in F]))
    print(len(F), 'dials', round(time.time() - t), 's')
