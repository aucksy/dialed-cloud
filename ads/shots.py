"""ads.shots: what stands where, frame by frame. Read by dials.py (draws the dials) and by watch.py (Blender).
Units: the dial has radius 1. The camera looks down -Z, 12 o'clock is +Y."""
import math

FPS = 30


def ease(a, b, k):
    k = min(1, max(0, k))
    k = k * k * k * (k * (6 * k - 15) + 10)
    return a + (b - a) * k


def lerp(a, b, k):
    k = min(1, max(0, k))
    return a + (b - a) * k


def mix(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


def hexc(h):  # sRGB hex to linear
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v)


GRAPHITE = dict(color=(0.36, 0.35, 0.335), rough=0.10, side=0.24)
STEEL = dict(color=(0.62, 0.605, 0.59), rough=0.07, side=0.22)
GOLD = dict(color=(0.86, 0.62, 0.40), rough=0.08, side=0.22)
NIGHT, TAN, CREAM, NAVY = (0.030, 0.028, 0.027), (0.23, 0.092, 0.038), (0.55, 0.48, 0.40), (0.016, 0.026, 0.055)


def clock(h, m, s):
    s = max(0.0, s)
    t = (h * 3600 + m * 60 + s) % 86400
    return '%02d:%02d:%07.4f' % (t // 3600, t % 3600 // 60, min(t % 60, 59.9999))


def base(**kw):
    st = dict(dial=dict(face='Soleil', time='10:08:30', tilt=0, conf={}), size=1080,
              cam=dict(az=0, el=6, dist=8.0, lens=85, at=(0, 0, -0.05), focus=(0, 0, 0), blur=0.05, shift=(0, 0), roll=0),
              case=STEEL, strap=NIGHT, set='dark', halo=(hexc('#1c2a44'), 1.0), glow=1.0,
              # soft boxes: place, turned to, size, colour, strength
              key=((-4.5, 2.2, 3.4), (0, 0, 0), (2.0, 7.0), (1.0, 0.95, 0.88), 4.6),
              rim=((4.6, 0.6, 1.9), (0, 0, -0.1), (1.6, 6.0), (0.86, 0.93, 1.0), 4.6),
              top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), 3.6),
              low=((0.6, -5.0, 2.5), (0, -0.5, -0.1), (6.5, 1.8), (1.0, 0.96, 0.92), 2.2))
    for k, v in kw.items():
        st[k] = {**st[k], **v} if isinstance(v, dict) and isinstance(st.get(k), dict) else v
    return st


def low(end):
    return ((0.6, -5.0, 2.5), (0, -0.5, -0.1), (6.5, 1.8), (1.0, 0.96, 0.92), lerp(2.2, 0.3, end))


# ---------- A: one watch, sixty-four faces. The face changes on the beat (120 a minute). ----------
A = [(0.0, 'Soleil', {}, '#1d3f78'), (1.0, 'Swirl', {}, '#5a3350'), (2.0, 'Tourbillon', {}, '#27356e'), (3.0, 'Serpent', {}, '#0f5a48'),
     (4.0, 'Kintsugi', {}, '#5d7468'), (5.0, 'Zip', {}, '#6b1a4e'), (6.0, 'Abyss', {}, '#0f5560'), (6.5, 'Weave', {}, '#5a3a5c'),
     (7.0, 'Ribbon', {}, '#5c4326'), (7.5, 'Loop', {}, '#2a3a78'), (8.0, 'Raven', {}, '#2a2468'), (8.5, 'Garden', {}, '#2c4a1e'), (9.0, 'Selene', {}, '#1b2c66')]


def atelier(f):
    t = f / FPS
    i = max(k for k, a in enumerate(A) if a[0] <= t + 1e-6)
    at, face, conf, col = A[i]
    col = hexc(col)
    iris = {}
    if i:
        col = mix(hexc(A[i - 1][3]), col, (t - at) / 0.35)
        n = round((t - at) * FPS)
        if n < 6:
            iris = {'from': [A[i - 1][1], A[i - 1][2]], 'open': (n + 1) / 7}
    az = lerp(-30, 26, t / 11.6) if t < 11.6 else 26 - 0.0
    az = ease(-30, 22, (t + 1.6) / 14.5)
    end = ease(0, 1, (t - 10.6) / 1.4)
    sweep = lerp(-1, 1, t / 11)
    return base(dial=dict(face=face, conf=conf, time=clock(10, 8, 24 + math.floor(t * 15) / 15), tilt=-az * 1.2, ambient=False, **iris),
                cam=dict(az=az, el=ease(13, 5, t / 11), dist=ease(7.9, 7.0, t / 11), shift=(0, 0.06), blur=0.05),
                case=GRAPHITE, halo=(col, lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + sweep * 1.6, 2.4 - sweep, 3.6), (0, 0, 0), (1.9, 7.0), (1.0, 0.95, 0.88), lerp(4.8, 1.6, end)),
                rim=((4.5, 0.8 + sweep * 1.4, 1.8), (0, 0, -0.1), (1.5, 6.0), (0.86, 0.93, 1.0), lerp(4.8, 4.0, end)),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.5, 0.6, end)), low=low(end))


def curve(t, pts):
    """A smooth line through points that never goes back."""
    X, Y = zip(*pts)
    if t <= X[0]:
        return Y[0]
    if t >= X[-1]:
        return Y[-1]
    d = [(b - a) / (q - p) for p, q, a, b in zip(X, X[1:], Y, Y[1:])]
    m = [d[0] * 0.5] + [2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1] * 0.4]
    i = max(k for k in range(len(X) - 1) if X[k] <= t)
    h, u = X[i + 1] - X[i], (t - X[i]) / (X[i + 1] - X[i])
    return ((1 + 2 * u) * (1 - u) ** 2 * Y[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * Y[i + 1] + u * u * (u - 1) * h * m[i + 1])


DAY = [(0, 4.9), (2.4, 6.6), (4.2, 9.5), (5.6, 14.5), (6.8, 17.6), (9.0, 20.2), (11.4, 23.2)]


# ---------- B: Horizon. A whole day in eleven seconds. ----------
def day(f):
    t = f / FPS
    h = curve(t, DAY)
    end = ease(0, 1, (t - 11.0) / 1.4)
    az = ease(16, -14, (t + 1) / 15)
    return base(dial=dict(face='Horizon', conf={}, time=clock(0, 0, h * 3600), tilt=az * 1.4),
                cam=dict(az=az, el=ease(3, 9, t / 14), dist=ease(7.8, 7.0, t / 13), shift=(0, 0.06), blur=0.05), case=STEEL,
                halo=('sky', lerp(1.1, 0.3, end)), glow=lerp(1.0, 0.0, end),
                key=((lerp(4.8, -4.8, t / 11.5), 2.0 + 2.6 * math.sin(math.pi * min(1, t / 11.5)), 3.4), (0, 0, 0), (1.9, 7.0), (1.0, 0.93, 0.84), lerp(4.4, 1.4, end)),
                rim=((-4.5, 0.6, 1.8), (0, 0, -0.1), (1.4, 6.0), (0.86, 0.93, 1.0), 3.4),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.0, 0.6, end)), low=low(end))


# ---------- C: close-ups. A cut every 2.4 seconds, then the whole watch. ----------
def close(f):
    t = f / FPS
    cut = 2.4
    n = min(4, int(t / cut + 1e-6))
    u = (t - n * cut) / cut
    sec = math.floor(t * 15) / 15
    k = lambda a, b: lerp(a, b, u)
    if n == 0:   # the wheel of the tourbillon, from low, sliding
        return base(dial=dict(face='Tourbillon', conf={}, time=clock(10, 9, 20 + sec), tilt=k(-20, 10)), size=1440, case=GOLD,
                    cam=dict(az=k(-24, -8), el=k(26, 20), dist=k(3.5, 3.1), lens=90, at=(0.0, -0.30, 0), focus=(0, -0.44, 0), blur=0.05, shift=(0, k(-0.10, -0.19))),
                    halo=(hexc('#2a3a7a'), 0.8), key=((-3.6 + u * 2.2, 2.6, 3.0), (0, 0, 0), (0.8, 5), (1, 0.92, 0.82), 7))
    if n == 1:   # the lamps of Filament
        return base(dial=dict(face='Filament', conf={}, time=clock(10, 8, 40 + sec), tilt=k(12, -12)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(30, 18), el=k(14, 10), dist=k(3.6, 3.3), lens=90, at=(0.12, 0.05, 0), focus=(0.1, 0.05, 0), blur=0.06, shift=(0, -0.13)),
                    halo=(hexc('#7a3a14'), 0.8), glow=1.15, key=((3.8, 2.4, 2.4), (0, 0, 0), (0.7, 5), (1, 0.82, 0.62), 4),
                    rim=((-4.2, 0.4, 1.0), (0, 0, 0), (0.6, 4), (0.9, 0.95, 1), 4))
    if n == 2:   # light on the metal of Soleil
        return base(dial=dict(face='Soleil', conf={}, time=clock(10, 8, 52 + sec), tilt=k(-42, 42)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(-22, 6), el=k(28, 22), dist=k(3.3, 3.6), lens=90, at=(0.18, 0.28, 0), focus=(0.15, 0.25, 0), blur=0.055, shift=(0, -0.10)),
                    halo=(hexc('#1d3f78'), 0.8), key=((-4.2 + 4 * u, 2.8, 3.2), (0, 0, 0), (0.8, 5), (1, 0.96, 0.9), 6))
    if n == 3:   # the water and the ring of Abyss
        return base(dial=dict(face='Abyss', conf={}, time=clock(10, 9, 5 + sec), tilt=k(20, -20)), size=1440, case=STEEL,
                    cam=dict(az=k(36, 24), el=k(18, 24), dist=k(3.7, 3.4), lens=90, at=(0.46, 0.30, 0), focus=(0.5, 0.3, 0), blur=0.06, shift=(0, -0.10)),
                    halo=(hexc('#0f5560'), 0.9), key=((4.0, 2.0 + u * 1.5, 2.6), (0, 0, 0), (0.7, 5), (0.9, 0.97, 1), 6))
    t2 = t - 4 * cut
    end = ease(0, 1, (t2 - 1.7) / 1.4)
    az = ease(-24, 4, (t2 + 1.2) / 5.4)
    return base(dial=dict(face='Tourbillon', conf={}, time=clock(10, 9, 29 + sec), tilt=-az), size=1080, case=GOLD,
                cam=dict(az=az, el=ease(12, 5, t2 / 5), dist=ease(7.8, 7.1, t2 / 5), shift=(0, 0.06), blur=0.05),
                halo=(hexc('#2a3a7a'), lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + t2 * 0.5, 2.4, 3.6), (0, 0, 0), (1.9, 7), (1, 0.94, 0.86), lerp(4.8, 1.6, end)),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.5, 0.6, end)), low=low(end))



# ---------- 28 December 2026: the two new films. No number of faces in them: the line grows every month. ----------
FOREST, WINE = (0.010, 0.030, 0.020), (0.075, 0.014, 0.020)
SIDES = [(0.0, 'Filament', {}, '#7a3a14'), (1.0, 'Birdseye', {}, '#1d3a8a'), (2.0, 'Kaleido', {}, '#7a1c4a'), (3.0, 'Tweed', {}, '#6a4418'), (4.0, 'GT', {}, '#4c5260'),      # the owner chose these; GT is also on the phone of the store film
         (5.0, 'Serpent', {}, '#0f5a48'), (6.0, 'Necklace', {}, '#6a3a34'), (6.5, 'Flurry', {}, '#2a3a9a'), (7.0, 'Record', {}, '#7a1c18'), (7.5, 'Poise', {}, '#6a6660'),
         (8.0, 'Map', {}, '#4c4a1e'), (8.5, 'Pebbles', {}, '#3a3a5a'), (9.0, 'Tourbillon', {}, '#27356e')]


def sides(f):
    """D: one watch, every side of you. The camera and the light of A, with new faces."""
    global A
    old, A = A, SIDES
    try: return atelier(f)
    finally: A = old


def near(f):
    """E: close to the new faces. A cut every 2.4 seconds, then the whole watch."""
    t = f / FPS
    cut = 2.4
    n = min(4, int(t / cut + 1e-6))
    u = (t - n * cut) / cut
    sec = math.floor(t * 15) / 15
    k = lambda a, b: lerp(a, b, u)
    if n == 0:   # the swinging wheel and the small wheels of Openwork
        return base(dial=dict(face='Openwork', conf={}, time=clock(10, 9, 20 + sec), tilt=k(-18, 12)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(-26, -8), el=k(24, 17), dist=k(3.5, 3.05), lens=90, at=(0.0, 0.36, 0), focus=(0, 0.46, 0), blur=0.05, shift=(0, k(-0.10, -0.12))),
                    halo=(hexc('#3c4a6a'), 0.8), key=((-3.6 + u * 2.2, 2.6, 3.0), (0, 0, 0), (0.8, 5), (1, 0.94, 0.86), 6.5))
    if n == 1:   # the light goes out, and the paint on the hands and marks of Night Watch glows
        a = ease(0, 1, (u - 0.16) / 0.34)
        return base(dial=dict(face='NightWatch', conf={}, time=clock(10, 8, 40 + sec), tilt=k(-14, 10), night=round(a, 3)), size=1440, case=GRAPHITE,
                    cam=dict(az=k(24, 8), el=k(17, 12), dist=k(4.0, 3.55), lens=90, at=(0.06, 0.08, 0), focus=(0.05, 0.1, 0), blur=0.05, shift=(0, -0.13)),
                    halo=(mix(hexc('#3c4a5a'), hexc('#1c4a34'), a), lerp(0.8, 0.45, a)), glow=lerp(1.0, 1.35, a), key=((3.8, 2.4, 2.4), (0, 0, 0), (0.7, 5), (1, 0.95, 0.88), lerp(5.0, 0.25, a)),
                    rim=((-4.2, 0.4, 1.0), (0, 0, 0), (0.6, 4), (0.86, 0.95, 1), lerp(4.0, 1.3, a)), top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.6, 0.35, a)),
                    low=((0.6, -5.0, 2.5), (0, -0.5, -0.1), (6.5, 1.8), (1.0, 0.96, 0.92), lerp(2.2, 0.25, a)))
    if n == 2:   # heart, steps and battery on the small dials of Sunray
        return base(dial=dict(face='Sunray', conf={}, time=clock(10, 8, 52 + sec), tilt=k(-40, 40)), size=1440, case=GOLD, strap=FOREST,
                    cam=dict(az=k(-24, 4), el=k(27, 21), dist=k(3.3, 3.15), lens=90, at=(k(-0.20, 0.10), -0.08, 0), focus=(k(-0.25, 0.15), -0.1, 0), blur=0.052, shift=(0, -0.10)),
                    halo=(hexc('#0f5a3c'), 0.8), key=((-4.2 + 4 * u, 2.8, 3.2), (0, 0, 0), (0.8, 5), (1, 0.96, 0.9), 5.5))
    if n == 3:   # the hand turns, and the gold light of Soleil runs round the dial
        a = ease(0, 1, (u - 0.04) / 0.92)
        return base(dial=dict(face='Soleil', conf={}, time=clock(10, 9, 5 + sec), tilt=lerp(-40, 40, a)), size=1440, case=GOLD,
                    cam=dict(az=lerp(22, -20, a), el=k(17, 12), dist=k(4.45, 4.1), lens=90, at=(0, 0.02, 0), focus=(0, 0, 0), blur=0.05, shift=(0, -0.13)),
                    halo=(hexc('#1d3f78'), 0.9), key=((4.0 - 5 * u, 2.4, 2.8), (0, 0, 0), (0.7, 5), (1, 0.95, 0.88), 5))
    t2 = t - 4 * cut
    end = ease(0, 1, (t2 - 1.7) / 1.4)
    az = ease(-24, 4, (t2 + 1.2) / 5.4)
    return base(dial=dict(face='Openwork', conf={}, time=clock(10, 9, 29 + sec), tilt=-az), size=1080, case=STEEL,
                cam=dict(az=az, el=ease(12, 5, t2 / 5), dist=ease(7.8, 7.1, t2 / 5), shift=(0, 0.06), blur=0.05),
                halo=(hexc('#3c4a6a'), lerp(1.0, 0.25, end)), glow=lerp(1.0, 0.0, end),
                key=((-4.4 + t2 * 0.5, 2.4, 3.6), (0, 0, 0), (1.9, 7), (1, 0.94, 0.86), lerp(4.8, 1.6, end)),
                top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.5, 0.6, end)), low=low(end))


# ---------- 28 December 2026, evening: one touch. The dials, the app on a phone, and the dial that leaves the glass and becomes the watch. 75 beats a minute ----------
BEAT, SEND, LAND = 0.8, 14.4, 17.6
APP = 403                     # the picture of the app on which the finger lies on "Put it on my watch" (takes/path.json, mark "send"); two pictures of the app for one of the film
LAGOON = {'look': 1}          # the colour that is chosen in the app
WRIST = [(0, 'Kaleido', LAGOON, '#1c4f7e'), (2, 'Serpent', {}, '#0f5a48'), (3, 'Necklace', {}, '#6a3a34'), (4, 'Birdseye', {}, '#1d3a8a'), (5, 'GT', {}, '#4c5260'), (6, 'Flurry', {}, '#2a3a9a'),
         (20 / 3, 'Map', {}, '#4c4a1e'), (22 / 3, 'Record', {}, '#7a1c18'), (8, 'Poise', {}, '#6a6660'), (26 / 3, 'Pebbles', {}, '#3a3a5a'), (28 / 3, 'Tweed', {}, '#6a4418'), (10, 'Filament', {}, '#7a3a14')]     # never more than two changes in a second


def touch(f):
    t = f / FPS
    k = lambda a, b, t0, d: ease(a, b, (t - t0) / d)
    if t < 3.2 - 1e-6:         # the lamps of Filament, near and slow
        u = t / 3.2
        return base(dial=dict(face='Filament', conf={}, time=clock(10, 8, 41 + t), tilt=lerp(14, -12, u)), size=1440, case=GRAPHITE,
                    cam=dict(az=lerp(31, 17, u), el=lerp(15, 10, u), dist=lerp(3.75, 3.3, u), lens=90, at=(0.10, 0.05, 0), focus=(0.1, 0.05, 0), blur=0.06, shift=(0, -0.13)),
                    halo=(hexc('#7a3a14'), 0.8), glow=1.15, key=((3.8, 2.4, 2.4), (0, 0, 0), (0.7, 5), (1, 0.82, 0.62), 4), rim=((-4.2, 0.4, 1.0), (0, 0, 0), (0.6, 4), (0.9, 0.95, 1), 4))
    if t < 4.8 - 1e-6:         # the cloth of Tweed
        u = (t - 3.2) / 1.6
        return base(dial=dict(face='Tweed', conf={}, time=clock(10, 8, 36 + t), tilt=lerp(-34, 26, u)), size=1440, case=GOLD, strap=TAN,
                    cam=dict(az=lerp(-27, -13, u), el=lerp(27, 21, u), dist=lerp(3.45, 3.2, u), lens=90, at=(-0.10, 0.14, 0), focus=(-0.05, 0.1, 0), blur=0.055, shift=(0, -0.12)),
                    halo=(hexc('#6a4418'), 0.8), key=((-4.2 + 4 * u, 2.8, 3.2), (0, 0, 0), (0.8, 5), (1, 0.94, 0.86), 6))
    if t < 8.0 - 1e-6:         # the app, near: the page glides under the thumb
        u = (t - 4.8) / 3.2
        return base(dial=None, watch=False, phone=dict(take='home', n=9 + (f - 144), glow=1.0), wall=(5.001, 1.1),
                    cam=dict(az=lerp(-31, -21, u), el=lerp(41, 34, u), dist=lerp(5.5, 5.9, u), lens=85, at=(0.10, lerp(-1.15, -0.75, u), 0), focus=(0, lerp(-1.5, -1.1, u), 0), blur=0.075, shift=(0, -0.12), roll=lerp(7, 4, u)),
                    halo=(hexc('#5a4424'), 0.7), key=((-4.4, 2.0, 1.6), (0, -1, 0), (0.7, 6), (1, 0.93, 0.84), 4.0), rim=((4.4, 0.0, 1.0), (0, -1, 0), (0.7, 7), (0.9, 0.95, 1), 4.0),
                    top=((0.0, 5.2, 1.4), (0, 0.6, 0), (5.0, 0.8), (1, 1, 1), 2.4), low=((0.6, -7.0, 1.4), (0, -2, -0.1), (5, .8), (1.0, 0.96, 0.92), 1.6))
    # from here on one long move, without a cut: the phone, the tap, the dial that rises, the watch that comes round it, all the faces
    app = APP + 2 * round((t - SEND) * FPS)
    i = max(n for n, a in enumerate(WRIST) if LAND + a[0] * BEAT <= max(t, LAND) + 1e-6)
    beat, face, conf, col = WRIST[i]
    col, iris = hexc(col), {}
    if t < LAND:               # the light behind the phone goes with the face on it
        rooms = [(0, '#5a4a34'), (9.1, '#0f4a3c'), (10.3, '#6a3a34'), (11.6, '#0f5a48'), (12.5, '#7a1c4a'), (13.4, '#1c4f7e')]
        col = hexc(rooms[0][1])
        for at, h in rooms[1:]: col = mix(col, hexc(h), (t - at) / 0.7)
    elif i:
        at = LAND + beat * BEAT
        col = mix(hexc(WRIST[i - 1][3]), col, (t - at) / 0.3)
        n = round((t - at) * FPS)
        if n < 6: iris = {'from': [WRIST[i - 1][1], WRIST[i - 1][2]], 'open': (n + 1) / 7}
    end = k(0, 1, 26.5, 1.3)
    dist = 11.9 + k(0, -0.9, 8.0, 4.0) + k(0, -0.7, 12.1, 1.5) + k(0, 1.9, 14.44, 1.0) + k(0, -4.5, 15.95, 1.9) + k(0, -0.65, 17.6, 10.2)
    aty = -1.25 + k(0, -1.35, 12.1, 1.5) + k(0, 2.60, 14.44, 1.0)
    az = -26 + k(0, 19, 7.2, 5.6) + k(0, 13, 12.4, 3.6) + k(0, -20, 15.8, 2.6) + k(0, 31, 17.4, 10.5)
    el = 15 + k(0, -8, 7.2, 5.6) + k(0, 5, 15.8, 2.2) + k(0, -7, 18.0, 9.8)
    far = 5.001 + k(0, 9, 14.6, 1.6)
    puls = math.exp(-(t - LAND) / 0.32) if t >= LAND else 0.0
    dark = k(0, 1, 15.95, 0.5)                              # the room goes dark, only the dial shines; then the metal takes light, then the room
    metal = 1 - 0.93 * dark + k(0, 0.75, 16.75, 0.85) + k(0, 0.18, 17.5, 0.3)
    room = 1 - 0.97 * dark + k(0, 0.97, 17.45, 0.35)
    soft = k(0.30, 1, 16.6, 0.9)                            # the light from below lies on the glass of the phone like fog: little of it there
    st = base(dial=dict(face=face, conf=conf, time=clock(10, 8, 30 + (APP + (t - SEND) * 60) * 0.016), tilt=round(-az * 1.2, 2), **iris),
              cam=dict(az=az, el=el, dist=dist, at=(0, aty, -0.05 * k(0, 1, 16, 1)), shift=(0, 0.06 * k(0, 1, 15.95, 1.9)), blur=0.05, focus=(0, aty if t < 16 else 0, 0)), wall=(far, (dist + far) / (dist + 5)),
              case=GRAPHITE, halo=(col, lerp(1.0, 0.25, end) * room * (1 + 0.9 * puls)), glow=lerp(1.0, 0.0, end) * (1 + 0.35 * puls),
              key=((-4.6 + k(0, 2.4, 17.6, 8), 2.4, 3.6), (0, 0, 0), (1.9, 7.0), (1.0, 0.95, 0.88), lerp(4.4, 1.6, end) * metal * (1 + 0.5 * puls)),
              rim=((4.5, 0.2 + k(0, 1.6, 17.6, 8), 1.8), (0, 0, -0.1), (1.5, 6.0), (0.86, 0.93, 1.0), lerp(4.6, 4.0, end) * metal * k(1.6, 1, 16.6, 0.9)),
              top=((0.0, 5.2, 2.6), (0, 0.6, 0), (6.0, 1.6), (1, 1, 1), lerp(3.4, 0.6, end) * metal), low=(*low(end)[:4], low(end)[4] * metal * soft))
    lift = 16.05
    if t < 17.35:              # the phone, until it has fallen out of the picture
        q = min(1, max(0, (t - lift - 0.12) / 1.0)) ** 2.3
        st['phone'] = dict(take='path', n=app, gone=round(min(1, max(0, (t - lift + 0.034) * 10)), 2), glow=1 - 0.55 * dark - 0.4 * q, at=(0, -8.6 * q, 1.3 * q), pitch=12 * q, roll=4 * q, about=(0, -1.43, 0))
    if t < lift - 1e-6:
        st['dial'], st['watch'] = None, False
    elif t < LAND - 1e-6:
        up, down = k(0, 1, lift, 0.75), k(0, 1, 16.75, 0.85)
        b = up - down
        st['disc'], st['coin'] = dict(at=(0, 0.05 * b, 0.016 + 1.05 * b - 0.016 * down), yaw=-15 * b, pitch=11 * b), True
        c = (1 - min(1, max(0, (t - 16.4) / 1.2))) ** 2.4
        st['watch'] = dict(at=(0, 0, -2.3 * c), yaw=18 * c, pitch=-10 * c) if t > 16.4 else False
    return st


def grand(f):
    """One touch, wide (1920 x 1080), for the page in the store. The same moves and the same size; the words stand left, the watch and the phone right."""
    t, st = f / FPS, touch(f)
    k = lambda a, b, t0, d: ease(a, b, (t - t0) / d)
    q = {**st['cam']}
    at, s = list(q['at']), 1.0
    if t < 4.8 - 1e-6: x = .185
    elif t < 8.0 - 1e-6: x, s = .20, .80
    else:
        x, s = .19 - k(0, .19, 25.9, 1.7), .90 - k(0, .04, 12.1, 1.5) + k(0, .14, 15.95, 1.9)
        at[1] += .40 - k(0, .33, 12.1, 1.5) - k(0, .07, 14.44, 1.0)
    st['cam'] = {**q, 'at': tuple(at), 'lens': q['lens'] * 1080 / 1920 * s, 'shift': (x, .004)}
    return st


REELS = {'grand': (grand, 840), 'sides': (sides, 450), 'near': (near, 450), 'store': (sides, 750), 'wide': (sides, 750), 'touch': (touch, 840)}      # store and wide: the pictures of sides, with the phone app in the middle (ads/cut.py)


def hero(face, halo, at='10:08:36', az=-16, el=9, dist=8.0, shift=(0, 0), tilt=20, **kw):
    return base(dial=dict(face=face, conf=kw.pop('conf', {}), time=at, tilt=tilt, date=kw.pop('date', '2026-06-17')), size=1440, halo=(hexc(halo), kw.pop('halo_k', .85)),
                cam=dict(az=az, el=el, dist=dist, shift=shift, blur=0.05, **kw.pop('cam', {})), **kw)


# ---------- the posts of the Instagram page: 1080 x 1440. First the cover of a set, then its faces ----------
STILLS = {}
POST = dict(dist=6.55, shift=(0, -0.105))
for n, face, halo, kw in (
        ('chrono-1', 'Sunray', '#0f5a3c', dict(at='10:08:52', az=-20, el=10, case=GOLD, strap=FOREST)),
        ('chrono-2', 'Regatta', '#12408a', dict(at='10:08:36', az=17, el=9, case=STEEL, strap=NAVY)),
        ('chrono-3', 'Openwork', '#4c5260', dict(at='10:09:22', az=-17, el=10, case=GRAPHITE)),
        ('chrono-4', 'Spiral', '#5a5244', dict(at='10:08:36', az=16, el=9, case=STEEL, strap=TAN)),
        ('chrono-5', 'Rally', '#6a3a1c', dict(at='10:08:36', az=-16, el=9, case=STEEL)),
        ('tailor-1', 'BlackTie', '#2c3a5e', dict(at='10:08:52', az=-18, el=9, case=GOLD)),
        ('tailor-2', 'Houndstooth', '#5c4a2a', dict(az=17, el=9, case=GOLD)),
        ('tailor-3', 'Tweed', '#6a4418', dict(at='10:08:36', az=-17, el=10, case=GOLD, strap=TAN)),
        ('tailor-4', 'GlenCheck', '#3a4660', dict(at='10:08:36', az=16, el=9, case=STEEL, strap=NAVY)),
        ('tailor-5', 'ChalkStripe', '#1d2f6a', dict(az=-16, el=9, case=GOLD, strap=NAVY)),
        ('orb-1', 'Eclipse', '#7a4a1c', dict(az=-18, el=9, tilt=2, case=GRAPHITE)),
        ('orb-2', 'Iris', '#0f5a48', dict(az=17, el=9, case=GRAPHITE, strap=FOREST)),
        ('orb-3', 'Bubble', '#5a3a86', dict(az=-16, el=9, case=STEEL)),
        ('orb-4', 'Giant', '#6a3f22', dict(az=16, el=9, case=GRAPHITE, strap=TAN)),
        ('orb-5', 'Plasma', '#3a2a86', dict(az=-16, el=9, case=GRAPHITE)),
        ('wrist-1', 'Kaleido', '#7a1c4a', dict(az=-18, el=10, case=GOLD, strap=WINE)),
        ('wrist-2', 'Canyon', '#8a3a5c', dict(az=17, el=9, case=GRAPHITE, strap=WINE)),
        ('wrist-3', 'Whale', '#2a6a86', dict(az=-16, el=9, case=STEEL, strap=NAVY)),
        ('wrist-4', 'Harbor', '#2a4a8a', dict(az=16, el=9, tilt=20, case=STEEL, strap=NAVY)),
        ('wrist-5', 'Fluff', '#4c2a8e', dict(az=-16, el=9, case=GRAPHITE)),
        ('classic-1', 'Tourbillon', '#27356e', dict(at='10:09:22', az=-20, el=10, case=GOLD, strap=NAVY)),
        ('classic-2', 'Soleil', '#1d3f78', dict(at='10:08:52', az=16, el=10, case=STEEL)),
        ('classic-3', 'Abyss', '#0f5560', dict(at='10:08:36', az=-16, el=9, case=STEEL)),
        ('classic-4', 'Selene', '#1b2c66', dict(at='10:08:36', date='2026-12-24', az=16, el=9, case=STEEL, strap=NAVY)),
        ('classic-5', 'Sextant', '#6a5426', dict(at='10:08:36', az=-16, el=9, case=GOLD, strap=TAN))):
    right = kw.get('az', -16) > 0            # turned to the right, the crown comes to the edge: a little to the left and farther away
    STILLS[n] = (hero(face, halo, **{**POST, **(dict(dist=6.75, shift=(-0.034, -0.105)) if right else {})}, **kw), 1080, 1440)


# ---------- one watch face each day (Instagram, from 29 December 2026). Three pictures: a = the watch with its name, b = very near, c = in the dark ----------
def nearer(face, halo, at, look, az=-24, el=24, dist=3.35, tilt=16, case=STEEL, strap=NIGHT, key=None, date='2026-06-17', conf={}, blur=.05, shift=(0, -.02)):
    s = -1 if az < 0 else 1
    return base(dial=dict(face=face, conf=conf, time=at, tilt=tilt, date=date), size=2048, case=case, strap=strap, halo=(hexc(halo), .8),
                cam=dict(az=az, el=el, dist=dist, lens=90, at=(look[0], look[1], 0), focus=(look[0], look[1], 0), blur=blur, shift=shift),
                key=((s * 3.4, 2.6, 3.0), (0, 0, 0), (0.8, 5), (1, .94, .86), key or 5.5))


def after(face, halo, at, look=(0, 0), az=18, el=11, dist=5.6, tilt=0, case=GRAPHITE, strap=NIGHT, date='2026-06-17', conf={}, shift=(0, -.05), night=1, glow=1.35):
    s = -1 if az < 0 else 1
    return base(dial=dict(face=face, conf=conf, time=at, tilt=tilt, date=date, night=night), size=1440, case=case, strap=strap, halo=(hexc(halo), .34), glow=glow,
                cam=dict(az=az, el=el, dist=dist, lens=88, at=(look[0], look[1], 0), focus=(look[0], look[1], 0), blur=.05, shift=shift),
                key=((-s * 3.8, 2.4, 2.4), (0, 0, 0), (.7, 5), (1, .95, .88), .5), rim=((s * 4.2, .4, 1.0), (0, 0, 0), (.6, 4), (.86, .95, 1), 1.9),
                top=((0.0, 5.2, 2.6), (0, .6, 0), (6.0, 1.6), (1, 1, 1), .5), low=((.6, -5.0, 2.5), (0, -.5, -.1), (6.5, 1.8), (1, .96, .92), .25))


# face: (name, line under it, light behind, time, metal, strap, side, b, c)
DAILY = {
    'Tourbillon': ('Tourbillon', 'The turning cage counts the seconds.', '#27356e', '10:09:22', GOLD, NAVY, -1, dict(look=(0, -.38)), {}),
    'Serpent': ('Serpent', 'The head is the minute. The tail is the hour.', '#0f5a48', '10:08:36', GOLD, FOREST, 1, dict(look=(.1, .2)), {}),
    'BlackTie': ('Black Tie', 'Always dressed for the evening.', '#2c3a5e', '10:08:52', GOLD, NIGHT, -1, dict(look=(0, .40)), {}),
    'Filament': ('Filament', 'The time burns in thin wire.', '#7a3a14', '10:08:41', GRAPHITE, NIGHT, 1, dict(look=(.1, .05)), {}),
    'Selene': ('Selene', 'Tonight\u2019s real moon.', '#1b2c66', '10:08:36', STEEL, NAVY, -1, dict(look=(.05, .1), date='2026-12-24'), dict(date='2026-12-24')),
    'Necklace': ('Necklace', 'The large drop shows the hour.', '#6a3a34', '10:08:36', GOLD, WINE, 1, dict(look=(.2, .42)), {}),
    'GT': ('GT', 'Small dials that know your day.', '#4c5260', '10:08:36', STEEL, NIGHT, -1, dict(look=(-.15, -.15)), {}),
    'Kaleido': ('Kaleido', 'Move your hand, and the jewels flash.', '#7a1c4a', '10:08:36', GOLD, WINE, 1, dict(look=(-.35, .38)), {}),
    'Openwork': ('Openwork', 'There is no dial, only the machine.', '#4c5260', '10:09:22', GRAPHITE, NIGHT, -1, dict(look=(0, .42)), {}),
    'Tweed': ('Tweed', 'Four leather buttons hold the day.', '#6a4418', '10:08:36', GOLD, TAN, 1, dict(look=(-.05, .42)), {}),
    'NightWatch': ('Night Watch', 'Let your hand rest, and the paint glows.', '#3c4a5a', '10:08:40', GRAPHITE, NIGHT, -1, dict(look=(.0, .1)), dict(halo='#1c4a34')),
    'Flurry': ('Flurry', 'It always snows here.', '#2a3a9a', '10:08:36', STEEL, NAVY, 1, dict(look=(.0, -.2)), {}),
    'Sunray': ('Sunray', 'Tip your wrist, and the rays run round.', '#0f5a3c', '10:08:52', GOLD, FOREST, -1, dict(look=(.2, -.1)), {}),
    'Record': ('Record', 'Each hour is one side of the record.', '#7a1c18', '10:08:36', GRAPHITE, WINE, 1, dict(look=(.35, .25)), {}),
    'Abyss': ('Abyss', 'In the evening, the hands begin to glow.', '#0f5560', '10:08:36', STEEL, NIGHT, -1, dict(look=(.4, .3)), {}),
    'Houndstooth': ('Houndstooth', 'One small stone never rests.', '#5c4a2a', '10:08:36', GOLD, NIGHT, 1, dict(look=(.45, .45)), {}),
    'Birdseye': ('Birdseye', 'A cloth full of tiny eyes.', '#1d3a8a', '10:08:36', STEEL, NAVY, -1, dict(look=(-.15, .3)), {}),
    'Eclipse': ('Eclipse', 'Your wrist rolls the light round the sun.', '#7a4a1c', '10:08:36', GRAPHITE, NIGHT, 1, dict(look=(.35, .38), tilt=2), {}),
    'Poise': ('Poise', 'The time hangs in the air.', '#6a6660', '10:08:36', STEEL, NIGHT, -1, dict(look=(.0, .05)), {}),
    'Pebbles': ('Pebbles', 'Water rises in the stones.', '#3a3a5a', '10:08:36', STEEL, NIGHT, 1, dict(look=(.0, .1)), {}),
    'Map': ('Map', 'Walk, and the small light climbs.', '#4c4a1e', '10:08:36', GOLD, FOREST, -1, dict(look=(.1, .0)), {}),
}
for _f, (_n, _l, _h, _t, _c, _s, _d, _b, _k) in DAILY.items():
    _dt = _b.get('date', '2026-06-17')
    STILLS[_f + '-a'] = (hero(_f, _h, **{**POST, **(dict(dist=6.75, shift=(-0.034, -0.105)) if _d > 0 else {})}, at=_t, az=17 * _d, el=9.5, case=_c, strap=_s, tilt=_b.get('tilt', 20), date=_dt), 1080, 1440)
    STILLS[_f + '-b'] = (nearer(_f, _h, _t, **{**dict(az=-24 * _d, case=_c, strap=_s), **_b}), 1080, 1440)
    STILLS[_f + '-c'] = (after(_f, _k.get('halo', _h), _t, **{**dict(az=-17 * _d, case=_c, strap=_s), **{a: b for a, b in _k.items() if a != 'halo'}}), 1080, 1440)


# ---------- films from a JSON file: ads/story.py, ads/stories/*.json ----------
import story
STORIES = story.names()
REELS.update(story.reels())


# ---------- the bright film: ads/pop.py ----------
import pop, tick, monday, wheel, closer, ball, sets
REELS.update(pop.REELS); REELS.update(tick.REELS); REELS.update(monday.REELS); REELS.update(wheel.REELS); REELS.update(closer.REELS); REELS.update(ball.REELS); REELS.update(sets.REELS)


# ---------- the still pictures of each day: ads/kits.py, ads/kits/*.json ----------
import kits
STILLS.update(kits.stills())
import popkit
STILLS.update(popkit.stills())
SIZE = {'grand': (1920, 1080), **{n + e: (1920, 1080) for n in STORIES for e in ('.wide', '.wide.b')}}
SIZE.update(pop.SIZE); SIZE.update(tick.SIZE); SIZE.update(monday.SIZE); SIZE.update(wheel.SIZE); SIZE.update(closer.SIZE); SIZE.update(ball.SIZE); SIZE.update(sets.SIZE)
