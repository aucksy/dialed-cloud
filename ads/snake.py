"""ads.snake: the snake of the face Serpent for a film in which the time runs fast. On the watch she is two pictures (the front turns with the minute, the back
waits at the hour): nobody sees that at the speed of a day, but 60 times faster the front slides over the back. Here she is one long skin (snake/skin.png, unrolled,
from the nose to the tip) that lies along the same spiral: her nose at the minute, her tip at the hour, and each scale between them moves along."""
import math, os
from functools import lru_cache
import cv2
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
E, RAIL, PITCH = 1.25, 199, 47      # the skin picture is 1.25 bodies wide; the spiral: 199 out at the nose, 47 nearer each round
PARTS = ('snake', 'tail', 'tongue', 'glint')


@lru_cache(None)
def art(name):
    a = cv2.cvtColor(cv2.imread(os.path.join(H, 'snake', name + '.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    if name == 'skin': a[..., :3] *= a[..., 3:]
    return a


def width(a, end, soft):
    return 19.5 * np.minimum(1, .60 + .40 * np.clip((a - 16) / 60, 0, 1)) * np.minimum(1, np.clip((end - a) / soft, 0, None) ** .72) + .7


def over(img, a): return img * (1 - a[..., 3:]) + a[..., :3]


def snake(sec, t, size):
    """sec: the time of the watch in seconds; t: the time of the film (tongue, lights). Back: the picture on black, 0 to 1."""
    m, h = sec / 10 % 360, sec / 120 % 360                                  # degrees
    gap = (m - h + 300) % 360 + 60
    end, soft = 360 + gap, min(240, gap)
    N = max(size, int(os.environ.get('SNAKE', 2000)))
    k = N / 480
    y, x = np.mgrid[:N, :N].astype(np.float32)
    x, y = (x + .5) / k - 240, (y + .5) / k - 240
    r, back = np.hypot(x, y), (m - np.degrees(np.arctan2(x, -y))) % 360      # how far behind the nose
    img, skin = np.zeros((N, N, 3), np.float32), art('skin')
    hh, ww = skin.shape[:2]
    for turn in (2, 1, 0):                                                  # the inner rounds first
        a = back + 360 * turn
        w = width(a, end, soft)
        v = (r - RAIL + PITCH * a / 360) / w
        on = (np.abs(v) < E) & (a > 10) & (a < end)
        if not on.any(): continue
        q = cv2.remap(skin, np.where(on, a / end * ww - .5, -9).astype(np.float32), np.where(on, (.5 - v / E / 2) * hh - .5, -9).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        img = over(img, q)
    c, s = math.cos(math.radians(m)), math.sin(math.radians(m))
    def lay(a, scale, x0, y0, sx=1):                                        # a picture that turns with her nose
        """The point (u, v) of the picture is at (x0 + u / scale, y0 + v / scale - 199) when she looks to the right at twelve."""
        A = np.array([[sx / scale, 0, x0 * sx], [0, 1 / scale, y0 - RAIL], [0, 0, 1]])
        B = np.array([[c, -s, 240], [s, c, 240], [0, 0, 1]])
        return cv2.warpAffine(a, (np.diag([k, k, 1]) @ B @ A)[:2], (N, N), flags=cv2.INTER_AREA)
    u = (t + 2.2) % 4                                                       # her tongue: out for a moment, each four seconds
    out = min(1, max(0, u / .22)) * min(1, max(0, (1.0 - u) / .22))
    if out > .02:
        g = np.zeros((160, 300, 4), np.float32)
        for p, z in (((10, 80), (170, 80)), ((170, 80), (250, 30)), ((170, 80), (250, 130))): cv2.line(g, p, z, (1, .353, .416, 1), 19, cv2.LINE_AA)
        img = over(img, lay(g, 10, 0, -8, out * out * (3 - 2 * out)))
    img = over(img, lay(art('head'), 10, -64, -28))
    for i in (0, 1):                                                        # two soft lights wander over her
        b = math.radians(i * 180 - (t + 1) * 6)
        g = np.clip(1 - np.hypot(x - 182 * math.sin(b), y - 182 * math.cos(b)) / 50, 0, 1)
        g = (g * g * (3 - 2 * g) * .8)[..., None]
        img = img + g * (np.minimum(1, 2 * img) - img)
    return np.clip(cv2.resize(img, (size, size), interpolation=cv2.INTER_AREA) if N != size else img, 0, 1)


def dial(sec, t, size, draw):
    """The whole face: draw() gives everything but the snake, on black."""
    import look as L
    old = L.Look.bitmap
    L.Look.bitmap = lambda self, name: np.zeros((8, 8, 4), np.float32) if name.split('/')[-1].startswith(PARTS) else old(self, name)
    try: rest = draw()
    finally: L.Look.bitmap = old
    return np.maximum(rest, snake(sec, t, size))
