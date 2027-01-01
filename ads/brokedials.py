"""ads.brokedials: the facts alone (facts.png, for the plate) and the dial of each picture, all from the real file of the face.   python ads/brokedials.py <out> <size> [part/parts] [LOOK=pictures]"""
import os, sys, time, datetime
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); sys.path[:0] = [H, os.path.join(R, 'forge')]
import broke as A
import look as K
FACE = os.path.join(R, 'Lucent-GoldenSeam'); ENV = {'STEP_COUNT': 6432, 'WEATHER.CHANCE_OF_PRECIPITATION': 10, 'WEATHER.TEMPERATURE': 21, 'BATTERY_PERCENT': 78, 'HEART_RATE': 68, 'UNREAD_NOTIFICATION_COUNT': 2, 'IS_24_HOUR_MODE': True}
SKIP = set(); group, slot = K.Look.do_Group, K.Look.do_ComplicationSlot
K.Look.do_Group = lambda s, n, m, d: None if n.get('name') in SKIP else group(s, n, m, d)
K.Look.do_ComplicationSlot = lambda s, n, m, d: None if 'slots' in SKIP else slot(s, n, m, d)


def draw(size, t, *skip):
    SKIP.clear(); SKIP.update(skip); return np.asarray(K.look(FACE, size=size, time=t, date='2026-06-17', conf={'look': '0'}, comps={'5': dict(TEXT='12:30', TITLE='Lunch', MONOCHROMATIC_IMAGE='CALENDAR')}, **ENV).convert('RGB'), np.float32)


def one(a):
    f, out, size = a; p = os.path.join(out, f'{f:04d}.png')
    if os.path.exists(p): return
    h, s, l = A.parts(f); t = A.clock(f); i = draw(size, t, 'hands', 'seconds', 'light', 'handsNight')
    if l: i = i + (draw(size, t, 'hands', 'seconds', 'handsNight') - i) * l
    if h:
        lit = ('light',) if not l else (); full = draw(size, t, 'seconds', 'handsNight', *lit); bare = draw(size, t, 'hands', 'seconds', 'handsNight', *lit); i = i + (full - bare) * h if h < 1 else full
        if s: i = i + (draw(size, t, 'handsNight') - full) * s
    Image.fromarray(i.clip(0, 255).astype(np.uint8)).save(p, compress_level=1)


if __name__ == '__main__':
    out, size = os.path.abspath(sys.argv[1]), int(sys.argv[2]); i, n = map(int, (sys.argv[3] if len(sys.argv) > 3 else '0/1').split('/')); os.makedirs(out, exist_ok=True); t = time.time(); off = ('hands', 'seconds', 'light', 'handsNight')
    a = draw(1440, '10:08:00', *off); b = draw(1440, '10:08:00', *off, 'slots', *[f'own{k}' for k in range(1, 9)]); ink = np.float32((0x19, 0x39, 0x78)); d = b - ink; al = ((b - a) * d).sum(-1) / (d * d).sum(-1); Image.fromarray((255 * al.clip(0, 1)).astype(np.uint8)).save(os.path.join(out, 'facts.png'))
    F = [int(x) for x in os.environ['LOOK'].split(',')] if os.environ.get('LOOK') else list(range(A.N)); F = [f for j, f in enumerate(F) if j * n // len(F) == i and f / A.FPS >= A.T['lift'] - .05]
    with ProcessPoolExecutor(os.cpu_count()) as ex: list(ex.map(one, [(f, out, size) for f in F]))
    print(len(F), 'dials', round(time.time() - t), 's')
