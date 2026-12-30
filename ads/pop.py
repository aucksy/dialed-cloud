"""ads.pop: "How do you feel today?" Bright one-colour rooms, hard sun, and a watch that turns like a card on the beat.
120 beats a minute, 30 pictures a second: 15 pictures a beat. `pop` = the full picture, `popt` = one tile of the wall (picture f, place p: number f * 10 + p)."""
import math
import shots
from shots import base, clock, ease, lerp, mix, hexc, GRAPHITE, STEEL, GOLD

SILVER = dict(color=(.80, .80, .81), rough=.07, side=.20)
WARM = dict(color=(.92, .66, .36), rough=.08, side=.20)
DARK = dict(color=(.10, .10, .105), rough=.10, side=.24)
RED, GREEN, PINK, SKY, ORANGE, VIOLET, YELLOW, COBALT = '#e3242b', '#0b7a55', '#ff6fb1', '#5fbdf6', '#ff8a14', '#6d35f5', '#ffcf1a', '#1f3be0'

# from this picture on: face, settings, room, strap, metal
MAIN = [(60, 'NightDrive', {'look': 1}, RED, '#a80f18', DARK), (90, 'Groove', {'look': 1}, GREEN, '#05432e', WARM), (120, 'Fluff', {}, PINK, '#e8459a', SILVER),
        (150, 'Aloft', {}, SKY, '#f4efe6', SILVER), (180, 'Midnight', {}, ORANGE, '#e06a00', DARK), (210, 'Disco', {}, VIOLET, '#3c10b4', DARK), (240, 'Duck', {}, YELLOW, '#1ba7dd', SILVER)]
# near pictures of the first two seconds: from, face, settings, room, strap, metal, look at, az, el, roll, distance
NEAR = [(0, 'Fluff', {}, PINK, '#e8459a', SILVER, (-.02, .38), -20, 12, -4, 3.05), (15, 'Marble', {}, SKY, '#3f9fe0', SILVER, (.05, .10), 20, 14, 5, 2.9),
        (30, 'Disco', {}, VIOLET, '#3c10b4', DARK, (.05, .42), -18, 16, -5, 2.8), (45, 'Holo', {}, YELLOW, '#ffb300', SILVER, (.0, .12), 18, 14, 4, 3.0)]
W1, W2, LAND = 300, 420, 420          # the camera goes back at 10.0 s; at 14.0 s one tile fills the picture
MOOD, UP = 450, 480
CORAL, MINT, TEAL, LILAC, PEACH, CRIMSON, INDIGO = '#ff5a4e', '#25c79c', '#14a3b6', '#b397f3', '#ff9b76', '#c0142f', '#3a2bd0'
WALL = {0: [(0, 'Weave', {}, CORAL, '#d23a30', SILVER), (315, 'Marble', {}, '#1d63c4', '#0d3f8a', SILVER), (360, 'Kintsugi', {}, '#f0562f', '#b83a1b', WARM)],
        1: [(0, 'Dome', {'look': 4}, COBALT, '#142aa6', SILVER), (330, 'Theatre', {}, CRIMSON, '#860a1d', WARM), (375, 'Paper', {}, MINT, '#118a69', SILVER)],
        2: [(0, 'Elixir', {}, MINT, '#118a69', SILVER), (315, 'Holo', {}, LILAC, '#7f5fd6', SILVER), (366, 'Summit', {}, '#f7b500', '#1b1a18', DARK)],
        3: [(0, 'Facet', {}, VIOLET, '#4516c8', SILVER), (330, 'Beach', {}, TEAL, '#0b7482', SILVER), (381, 'Plasma', {}, '#4a16d6', '#2b0a92', DARK)],
        4: [(0, 'Duck', {}, YELLOW, '#1ba7dd', SILVER), (345, 'Fluff', {'look': 1}, SKY, '#1d7fc0', SILVER), (390, 'Bloc', {}, RED, '#15140f', DARK)],
        5: [(0, 'Swirl', {}, PINK, '#e0468f', SILVER), (330, 'Sequin', {}, INDIGO, '#2417a0', DARK), (378, 'Harbor', {}, '#ffae17', '#0f6db8', SILVER)],
        6: [(0, 'Horizon', {}, SKY, '#2b8fd0', SILVER), (315, 'Columns', {}, PEACH, '#e56a40', SILVER), (366, 'FirstSnow', {}, '#3e7bfa', '#1c50c4', SILVER)],
        7: [(0, 'Overprint', {}, ORANGE, '#d9660a', SILVER), (330, 'City', {}, '#ffc23d', '#17263f', DARK), (384, 'CableCar', {}, '#12a07a', '#0a6b51', SILVER)],
        8: [(0, 'Midnight', {'look': 1}, GREEN, '#05432e', DARK), (315, 'Sector', {}, RED, '#a80f18', SILVER), (372, 'Pulse', {}, '#c01fd2', '#7f0f8d', DARK)]}
PICK = 5                               # the tile that is touched
END = (MOOD, 'Dome', {'look': 3}, COBALT, '#0f2196', SILVER)


def turn(x, x1):
    """The angle of the watch x pictures after it came, x1 pictures before it goes. In: from the edge, past the middle and back, like a card. Out: slowly, then fast."""
    a = -90 * math.exp(-.42 * x) * math.cos(.476 * x) if x < 26 else 0.0
    if x1 < 5: a += 90 * ((5 - max(0., x1)) / 5) ** 2.3
    return a


def watch(rows, f, whole=False, rest=9., first=None):
    """One watch of the rows at picture f (also between two pictures)."""
    i = max(k for k, r in enumerate(rows) if r[0] <= math.floor(f + 1e-6))
    r, n = rows[i], rows[i + 1][0] if i + 1 < len(rows) else 1e9
    def pose(g):
        g = min(max(g, r[0]), n - .02); x = g - r[0]; x = 99. if r[0] == 0 else x
        side = 1 if i % 2 else -1; t = g / 30
        yaw = turn(x, n - g) + side * rest * min(1., x / 9) * max(0., 1 - max(0., 5 - (n - g)) / 5) + 3.2 * math.sin(t * 2.1 + i)
        beat = (g % 15) / 15; z = .10 * math.exp(-beat * 5.5)                       # a small nod on each beat
        return dict(at=(0, 0, z), yaw=yaw, pitch=1.6 * math.sin(t * 1.7 + 1 + i), about=(0, 0, -.2))
    x = f - r[0]
    wall = [r[3], r[3], 9.]
    if i and x < 9: wall = [rows[i - 1][3], r[3], 6.2 * (1 - (1 - min(1, (x + 1.5) / 9)) ** 2.4)]          # the new colour grows behind the watch
    return r, pose, wall


def scene(rows, f, size, dist=7.79, shift=(0, -.095), calm=1., **kw):
    r, pose, wall = watch(rows, f, rest=9. * calm)
    p = pose(f); col = hexc(r[3])
    st = base(dial=dict(face=r[1], conf=r[2], time=clock(10, 8, 30 + math.floor(f / 2) / 15), tilt=round(max(-45, min(45, -p['yaw'] * 1.5)) * 2) / 2, date='2026-06-17'), size=size, case=r[5], strap=hexc(r[4]), set=r[3],
              watch=p, disc=p, move=(pose(f - .25), pose(f + .25)), pop=dict(a=hexc(wall[0]), b=hexc(wall[1]), r=wall[2]), air=.56, sun=1.95, room=.42, slope=.8, tint=mix((1, 1, 1), col, .45),
              cam=dict(az=0, el=4, dist=dist, lens=85, at=(0, 0, 0), focus=(0, 0, 0), blur=.012, shift=shift),
              key=((-4.4, 2.0, 3.0), (0, 0, 0), (1.1, 8), (1, 1, 1), 5.0), rim=((4.4, .6, 2.2), (0, 0, 0), (1.0, 8), (1, 1, 1), 5.0),
              top=((0, 5.4, 2.6), (0, .6, 0), (6, 1.3), (1, 1, 1), 4.0), low=((.4, -5.4, 2.4), (0, -.5, 0), (6, 1.2), (1, 1, 1), 2.6))
    st.update(kw)
    return st


def near(f):
    i = max(k for k, r in enumerate(NEAR) if r[0] <= f)
    s, face, conf, room, strap, metal, look, az, el, roll, dist = NEAR[i]
    u = (f - s) / 15; hit = math.exp(-(f - s) / 3.2)
    g = dist * (1 - .07 * u) * (1 + .10 * hit)
    st = scene([(0, face, conf, room, strap, metal)], f, 2048)
    yaw = -az * .5 * (u - .5) * 1.3
    st.update(watch=dict(yaw=yaw), disc=dict(yaw=yaw), move=None)
    st['dial']['tilt'] = round((-az * 1.2 - yaw * 2) * 2) / 2
    st['cam'] = {**st['cam'], 'az': az * (1 - .35 * u), 'el': el, 'roll': roll * (1 - .6 * u), 'dist': g, 'lens': 90, 'at': (*look, 0), 'focus': (*look, 0), 'blur': .035, 'shift': (0, -.205)}      # the words stand above the watch
    return st


def pop(f):
    if f < 60: return near(f)
    if f < 330:                       # until the wall is there, the duck
        rows = [(0, *NEAR[-1][1:6])] + MAIN
        if f < 240: return scene(rows, f, 1080)
        st = scene(rows, f, 1080, calm=.4); t = (f - 250) / 30
        if f > 250:                   # the hand rocks a little: the duck floats
            y = 11 * math.sin(t * 2.6) * min(1, t / .5); st['watch'] = st['disc'] = {**st['watch'], 'yaw': st['watch']['yaw'] + y}; st['move'] = None; st['dial']['tilt'] = round(-(st['watch']['yaw']) * 2.6 * 2) / 2
        return st
    rows = WALL[PICK] + [END]
    up = ease(0, 1, (f - UP) / 26)
    return scene(rows, f, 1080, dist=lerp(7.79, 11.0, up), shift=(0, lerp(-.095, .285, up)), calm=1 + .5 * up)


def tile(g):
    f, p = divmod(g, 10)
    return scene(WALL[p], f, 560)


REELS = {'pop': (pop, 540), 'popt': (tile, 4300)}
SIZE = {'popt': (432, 768)}
FULL = [f for f in range(0, 312)] + [f for f in range(404, 540)]
TILES = [f * 10 + p for f in range(W1, W2) for p in range(9) if p != 4 or f < 346]      # from 346 on the middle tile is paper with words (ads/cut_pop.py)
