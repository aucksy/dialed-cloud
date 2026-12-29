"""ads.story: a film from one JSON file, ads/stories/<name>.json. All keys: ads/stories/HOW.md. scene(name, f) gives what stands where, like shots.py."""
import glob, json, math, os
from functools import lru_cache

H = os.path.dirname(os.path.abspath(__file__))
FPS = 30


# ---------- values: a number, [from, to] over the shot, or [[second, value], ...] in seconds of the film ----------
def keyed(t, pts):
    """Smooth through all points, it rests at the first and the last one and never swings over."""
    X, Y = zip(*pts)
    if t <= X[0]: return Y[0]
    if t >= X[-1]: return Y[-1]
    d = [(b - a) / (q - p) for p, q, a, b in zip(X, X[1:], Y, Y[1:])]
    m = [0.0] + [2 * a * b / (a + b) if a * b > 0 else 0.0 for a, b in zip(d, d[1:])] + [0.0]
    i = max(k for k in range(len(X) - 1) if X[k] <= t)
    h, u = X[i + 1] - X[i], (t - X[i]) / (X[i + 1] - X[i])
    return (1 + 2 * u) * (1 - u) ** 2 * Y[i] + u * (1 - u) ** 2 * h * m[i] + u * u * (3 - 2 * u) * Y[i + 1] + u * u * (u - 1) * h * m[i + 1]


EASE = {'line': lambda u: u, 'soft': lambda u: u * u * (3 - 2 * u), 'settle': lambda u: 1 - (1 - u) ** 2.2, 'gather': lambda u: u ** 1.8}


def val(v, t, a, b, ease='line'):
    if isinstance(v, (int, float)): return v
    if isinstance(v[0], (list, tuple)): return keyed(t, v)
    return v[0] + (v[1] - v[0]) * EASE[ease](min(1, max(0, (t - a) / (b - a))))


# ---------- what the names mean ----------
PAINT = {'NightWatch': '#7dffa0', 'GT': '#7dffa0', 'Abyss': '#59d3ff', 'Openwork': '#74cfff'}      # the colour of the paint that glows; the other faces: all that shines is paint
AURA = {**PAINT, 'NightWatch': '#5cf08a', 'GT': '#5cf08a', 'Filament': '#ff7a2c', 'Eclipse': '#ffb04a'}      # the colour of the thin light on the metal

# Lamps. Each box: place (right, up, to the camera; the watch is in the middle), size, colour, strength. They stand still to the camera, so each camera sees good metal.
LAMPS = {
    'lamp': dict(tint=(1.0, .93, .82), wall=('#8a4c1a', .80), room=.03,      # one warm lamp at the bed, high at the left
                 key=((-3.5, 2.5, 3.3), (1.9, 4.8), (1.0, .74, .46), 7.4), top=((1.2, 5.0, 2.4), (4.2, 1.2), (1.0, .76, .50), 3.2),
                 rim=((4.5, -.8, 1.9), (.9, 5.6), (1.0, .60, .32), 3.6), low=((.4, -5.0, 2.0), (4.4, .8), (1.0, .66, .38), 1.1)),
    'studio': dict(tint=(1, 1, 1), wall=(None, .9), room=.075,               # the light of the other films
                   key=((-4.5, 2.2, 3.4), (2.0, 7.0), (1.0, .95, .88), 4.6), rim=((4.6, .6, 1.9), (1.6, 6.0), (.86, .93, 1.0), 4.6),
                   top=((0, 5.2, 2.6), (6.0, 1.6), (1, 1, 1), 3.6), low=((.6, -5.0, 2.5), (6.5, 1.8), (1.0, .96, .92), 2.2)),
    'candle': dict(tint=(1.0, .86, .68), wall=('#7a3208', .45), room=.03, flicker=.10,      # a small flame, low at the right
                   key=((3.2, -2.2, 2.6), (.8, 1.5), (1.0, .52, .20), 13.0), rim=((-4.4, .8, .5), (.5, 4.0), (1.0, .50, .22), 2.0), top=((-.6, 5.0, .9), (3.4, .6), (1.0, .55, .28), 1.4)),
    'moon': dict(tint=(.86, .93, 1.0), wall=('#16264c', .5), room=.04,       # cold light through a window
                 key=((-3.4, 3.6, 2.2), (1.2, 4.6), (.62, .78, 1.0), 6.0), rim=((4.4, .2, .4), (.5, 5.0), (.60, .76, 1.0), 2.4), top=((.8, 5.2, 1.2), (4.0, .7), (.7, .84, 1.0), 1.6)),
}
OFF = ((0, 0, 60), (0, 0, 0), (1, 1), (1, 1, 1), 0.0)
CAM = dict(az=0, el=9, dist=6.6, lens=88, x=0, y=0, sx=0, sy=-.13, roll=0, blur=.05)


GIVEN = {}      # stories that are no file (ads/kits.py: one still picture is a story of one moment)


@lru_cache(None)
def load(name):
    """The story with all its defaults filled in. A shot that says "go on" keeps the camera and the light of the one before."""
    S = json.loads(json.dumps(GIVEN[name])) if name in GIVEN else json.load(open(os.path.join(H, 'stories', name + '.json'), encoding='utf-8'))
    S['frames'] = round(S['length'] * FPS)
    S['still'] = min(S['frames'], round(S.get('still', S['length']) * FPS))      # from here on the picture stands: the last drawn one is used again
    old = {}
    for i, s in enumerate(S['shots']):
        go = s.get('cam') == 'go on'
        keep = {k: v for k, v in old.items() if k not in ('from', 'to', 'in', 'in_time', 'face', 'conf', 'paint', 'aura', 'clock', 'dial', 'halo', 'pool', 'mix') and (go or k in ('case', 'strap', 'date'))}
        for k, v in keep.items(): s.setdefault(k, v)
        if go: s['cam'] = old['cam']
        s.setdefault('to', S['shots'][i + 1]['from'] if i + 1 < len(S['shots']) else S['length'])
        s.setdefault('path', [s['from'], s['to']])
        s['path'][1] = s['to']          # shots that go on share one path
        old = s
    return S


def names(): return [os.path.basename(p)[:-5] for p in sorted(glob.glob(os.path.join(H, 'stories', '*.json')))]


def shot(S, t, before=False):
    i = max([k for k, s in enumerate(S['shots']) if s['from'] <= t + 1e-6] or [0])
    return max(0, i - 1) if before else i


def melting(name, f):
    """Is this picture made of two (slow dissolve)?"""
    S = load(name)
    s = S['shots'][shot(S, f / FPS)]
    return s.get('in') == 'dissolve' and f / FPS < s['from'] + s.get('in_time', .7) - 1e-6 and s is not S['shots'][0]


def melt(name, f):
    """How much of the new picture is there, 0 to 1."""
    S = load(name)
    s = S['shots'][shot(S, f / FPS)]
    return EASE['soft'](min(1, (f / FPS - s['from'] + .5 / FPS) / s.get('in_time', .7)))


@lru_cache(None)
def biggest(name, i):
    """The dial is drawn as large as the nearest moment of its shot needs it."""
    S = load(name)
    s = S['shots'][i]
    c = {**CAM, **s.get('cam', {})}
    k = max(val(c['lens'], t, *s['path']) / val(c['dist'], t, *s['path']) for t in (s['from'] + (s['to'] - s['from']) * j / 8 for j in range(9)))
    return int(min(2560, max(1200, 2 * k / 36 * 1080 * 1.08)) // 80 * 80)


def how(name, f):
    """How a dissolve is mixed (cut_story.mix): 'melt', 'dip', or 'words' (the same view, other words on the dial)."""
    S = load(name)
    s = S['shots'][shot(S, f / FPS)]
    return s.get('mix', 'melt')



def scene(name, f, before=False, wide=False):
    """before: the picture that goes away in a dissolve."""
    import shots
    hexc, mix = shots.hexc, shots.mix
    S = load(name)
    f = min(f, S['still'] - 1)
    t = f / FPS
    i = shot(S, t, before)
    s = S['shots'][i]
    a, b = s['path']
    way = s.get('ease', 'line')
    v = lambda k, d: val(s.get(k, d), t, a, b, way)
    c = {**CAM, **s.get('cam', {})}
    q = {k: val(c[k], t, a, b, way) for k in CAM}
    fx, fy = (val(c.get(k, c[n]), t, a, b, way) for k, n in (('fx', 'x'), ('fy', 'y')))

    # how it comes in and goes: out of the dark, into the dark
    k = 1.0
    if s.get('in') == 'dark' and not before: k *= EASE['soft'](min(1, max(0, (t - s['from'] + .5 / FPS) / s.get('in_time', .45))))
    if s.get('out') == 'dark': k *= EASE['soft'](min(1, max(0, (s['to'] - t - .5 / FPS) / s.get('out_time', .2))))

    # the light
    L = LAMPS[s.get('light', 'lamp')]
    lamp = v('lamp', 0 if s.get('night') else 1) * k
    if L.get('flicker'): lamp *= 1 + L['flicker'] * (math.sin(t * 7.1) * .5 + math.sin(t * 11.7 + 1) * .3 + math.sin(t * 3.1 + 2) * .4)
    edge = v('edge', .9 if s.get('night') else 0) * k
    ember = (1.0, .30, .07)       # a lamp that dies becomes red
    warm = min(1, max(0, lamp)) ** .5
    az, el = math.radians(q['az']), math.radians(q['el'])
    D = (math.sin(az) * math.cos(el), -math.sin(el), math.cos(az) * math.cos(el))
    X = (math.cos(az), 0, -math.sin(az))
    Y = (D[1] * X[2] - D[2] * X[1], D[2] * X[0] - D[0] * X[2], D[0] * X[1] - D[1] * X[0])
    put = lambda p: tuple(p[0] * X[n] + p[1] * Y[n] + p[2] * D[n] for n in range(3))
    boxes = {}
    aura = hexc(s.get('aura') or AURA.get(s['face'], '#cfd8ff'))
    pale = lambda k_: tuple(k_ + (1 - k_) * x / max(aura) for x in aura)
    g = v('edge_at', 0)           # the thin light walks round the metal: about -1 to 1
    pose = {n: val(s.get('wrist', {}).get(n, 0), t, a, b, way) for n in ('yaw', 'pitch', 'roll')}
    yw, pt, rl = (math.radians(pose[n]) for n in ('yaw', 'pitch', 'roll'))
    def turned(x, y, z):          # from the watch to the room, as pose() in watch.py turns it
        x, y = x * math.cos(rl) - y * math.sin(rl), x * math.sin(rl) + y * math.cos(rl)
        y, z = y * math.cos(pt) - z * math.sin(pt), y * math.sin(pt) + z * math.cos(pt)
        return (x * math.cos(yw) + z * math.sin(yw), y, -x * math.sin(yw) + z * math.cos(yw))
    dot = lambda p, r: sum(m * n for m, n in zip(p, r))
    new = S.get('style', 2) > 1
    gl = turned(0, 0, 1)
    mirror = tuple(2 * dot(gl, D) * gl[m] - D[m] for m in range(3))      # there the camera sees itself in the glass
    side = -1 if new and val(c['az'], (a + b) / 2, a, b, way) > 0 else 1      # the lamp stands on the side from where the glass does not send it to the camera
    for n in ('key', 'rim', 'top', 'low'):
        if n in L and lamp > .002:
            p, size, col, power = {**L, **s.get('boxes', {})}[n]
            at = put((p[0] * side, *p[1:]))
            if new:               # what still would lie on the glass as a stain steps back
                far = math.degrees(math.acos(max(-1, min(1, dot(at, mirror) / math.dist(at, (0, 0, 0))))))
                power *= EASE['soft'](min(1, max(0, (far - 26) / 22)))
            boxes[n] = (at, (0, 0, -.05), size, mix(ember, col, warm) if L is LAMPS['lamp'] or L is LAMPS['candle'] else col, power * lamp)
    if edge > .002:               # thin light: each box stands where the round corner of the ring, at this angle, sends it to the camera. The glass and the flat metal stay black
        for n, (at, size, white, power) in enumerate(((28, (1.5, 5.4), .12, 3.4), (207, (1.1, 4.2), .30, 1.9), (112, (.9, 3.6), .55, 1.3)), 1):
            ph = math.radians(at + 40 * g)
            for lean in (44, 34, 27):
                N = turned(math.sin(math.radians(lean)) * math.cos(ph), math.sin(math.radians(lean)) * math.sin(ph), math.cos(math.radians(lean)))
                if dot(N, D) > .30: break
            else: continue
            boxes[f'edge{n}'] = (tuple(4.6 * (2 * dot(N, D) * N[m] - D[m]) for m in range(3)), (0, 0, 0), size, pale(white), power * edge, turned(-math.sin(ph), math.cos(ph), 0))
    run = s.get('run')            # a soft box runs once over the glass: [from second, to second], or {from, to, power, color}
    if run:
        run = run if isinstance(run, dict) else dict(zip(('from', 'to'), run))
        u = (t - run['from']) / (run['to'] - run['from'])
        if 0 < u < 1:
            n = turned(0, 0, 1)      # where the glass looks
            dn = dot(n, D)
            r = tuple(2 * dn * p - w for p, w in zip(n, D))      # there the camera sees itself in the glass
            w = -3.1 + 6.2 * u
            boxes['run'] = (tuple(r[m] * 4.2 + X[m] * w + Y[m] * w * .32 for m in range(3)), (0, 0, 0), run.get('size', (1.1, 7.5)), tuple(run.get('color', (1.0, .96, .90))), run.get('power', 2.0) * math.sin(math.pi * u) ** .5 * (k if s.get('night') else lamp), tuple(X[m] * -.42 + Y[m] for m in range(3)))

    # the dial
    day, lume = v('day', None) if 'day' in s else min(1, lamp), v('lume', 1 if s.get('night') else 0) * k
    H0, M0, S0 = map(float, (s.get('clock') or S.get('clock', '10:08:36')).split(':'))
    sec = H0 * 3600 + M0 * 60 + S0 + (0 if s.get('clock') else s['from'])
    moves = s.get('seconds', not s.get('night'))      # in the dark the picture of a real watch rests
    if moves: sec += math.floor((t - s['from']) * 30) / 30 * s.get('speed', 1)      # speed 60: one minute of the watch in one second of the film
    dial = dict(face=s['face'], conf=s.get('conf', {}), time=shots.clock(0, 0, sec), date=s.get('date', S.get('date', '2026-06-17')), tilt=round(v('tilt', 0 if s.get('night') else [-q['az'] * 1.2] * 2), 1),
                day=round(day, 3), lume=round(lume, 3), rest=round(v('rest', .30), 3), near=v('near', .5), halo=v('haze', 1.0), tint=L['tint'], paint=s.get('paint') or PAINT.get(s['face']), spread=s.get('spread', .55))
    if s.get('pool'):             # one low lamp whose light lies and grazes on the dial
        w = {'x': 0, 'y': 0, 'size': .9, 'dark': .16, 'graze': 1.0, 'from': 150, 'threads': 0, 'round': 0, **s['pool']}
        dial['pool'] = {n: round(val(x, t, a, b, way), 3) for n, x in w.items()}
    if s.get('in') == 'iris' and i and not before:
        n, o = round((t - s['from']) * FPS), S['shots'][i - 1]
        if n < 6: dial['from'], dial['open'] = dict(face=o['face'], conf=o.get('conf', {}), paint=o.get('paint') or PAINT.get(o['face'])), (n + 1) / 7
    wall = s.get('halo') or L['wall'][0] or s.get('aura') or AURA.get(s['face'], '#3a4660')
    hk = v('halo_k', L['wall'][1]) * lamp + v('night_halo', .07) * lume * max(0, 1 - lamp)
    col = mix(hexc(AURA.get(s['face'], '#cfd8ff')), hexc(wall), min(1, lamp / (lamp + .15 * lume + 1e-4)))
    st = shots.base(dial=dial, size=biggest(name, i), case=getattr(shots, s.get('case', 'graphite').upper()), strap=getattr(shots, s.get('strap', 'night').upper()), glow=v('glow', 1.0) * (1 + .30 * max(0, 1 - min(1, lamp)) * (lume > 0)),
                    halo=(col, hk), cam=dict(az=q['az'], el=q['el'], dist=q['dist'], lens=q['lens'], at=(q['x'], q['y'], 0), focus=(fx, fy, 0), blur=q['blur'], shift=(q['sx'], q['sy']), roll=q['roll']))
    st.update({n: boxes.get(n, OFF) for n in ('key', 'rim', 'top', 'low', 'edge1', 'edge2', 'edge3', 'run')})
    st['wall'] = (5.001, v('wall', .45))      # how wide the light on the wall is
    st['room'] = s.get('room', L['room']) * min(1, lamp) + .0035 * k
    st['slope'] = 1 if new else 0
    st['dark'] = 1 - min(1, max(0, lamp))       # for the glow in the lens (cut_story.py)
    if any(pose.values()): st['watch'] = st['disc'] = pose
    if wide:                      # 1920 x 1080: the words stand left, the watch right
        w = {'sx': .19, 'sy': .004, 'zoom': .86, **S.get('wide', {}), **s.get('wide', {})}
        m = min(1, max(0, (q['sy'] + .13) / .19)) if S.get('end') and t > S['end']['at'] - 2 else 0      # the last card stands in the middle
        st['cam'].update(lens=q['lens'] * 1080 / 1920 * w['zoom'], shift=(q['sx'] * .56 + w['sx'] * (1 - m), w['sy']))
    return st


def reels():
    """For shots.REELS: the film, its second layer (only the pictures of a dissolve) and the wide film."""
    out = {}
    for n in names():
        k = load(n)['still']
        out[n] = (lambda f, n=n: scene(n, f), k)
        out[n + '.b'] = (lambda f, n=n: scene(n, f, before=True), k)
        out[n + '.wide'] = (lambda f, n=n: scene(n, f, wide=True), k)
        out[n + '.wide.b'] = (lambda f, n=n: scene(n, f, before=True, wide=True), k)
    return out


def work(j):
    """The pictures of one line of job.json "stories": {"name", "step", "frames", "from", "to", "wide"}."""
    S = load(j['name'])
    fr = j.get('frames') or list(range(j.get('from', 0), min(S['still'], j.get('to', S['still'])), j.get('step', 1)))
    n = j['name'] + ('.wide' if j.get('wide') else '')
    return [w for f in fr for w in [['reel', n, f]] + ([['reel', n + '.b', f]] if melting(j['name'], f) else [])]
