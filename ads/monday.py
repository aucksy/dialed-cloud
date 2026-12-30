"""ads.monday: "The duck does not care." (film 23, funny). One watch on a bright wall. Messages fall on it, more and more. The duck swims. It winks, and all of them fly away.
Blender draws the wall and the watch ONCE, with a dark screen (`monday` picture 0; 100 = with the dial, to compare). `python ads/monday.py sim` lets the messages fall (pymunk) and writes ads/monday.json:
where each message is in each picture, and the moments when they land. cut_monday.py draws them; the music (scores/monday.py) reads the same moments."""
import json, math, os, random
import shots
import pop as P
from pop import SILVER

FPS, BEAT = 30, .6
W, H = 1152, 2048                              # the scene; the film (1080 x 1920) looks at its middle
CX, CY, R = 576, 1170, 330                     # the watch in the scene
FACE, CONF, ROOM, STRAP = 'Duck', {}, '#7fd3c8', '#ffc21f'
WINK, SAY1, SAY2, NAME, END = 10.8, 12.0, 14.7, 17.7, 22.2
CLOCK = 9 * 3600 + 14 * 60 + 44.75 + .05 - WINK          # the watch says 9:14; the duck closes its eye exactly at WINK
HGT, SIZE_T = 98, 41                           # one message: how high, how large its letters
RED, BLUE, VIO, GRN, ORA, INK, PNK = '#f2503b', '#2f6bff', '#7b4dff', '#1f9d61', '#ff8a1f', '#1d1b18', '#ff5fa2'
# moment it lands, the words, its colour, its sign, where it falls (0..1)
M = [(1.8, '47 new emails', RED, '@', .47), (3.0, 'Can we talk?', VIO, '?', .535), (4.2, 'Meeting at 7 AM', BLUE, 'M', .44), (4.8, 'Rent is due', GRN, 'R', .58), (5.4, 'Battery 3%', RED, '!', .16), (6.0, 'Quick question', ORA, '?', .55),
     (6.3, 'Reply all', BLUE, '@', .84), (6.6, 'Storage full', INK, '!', .22), (6.9, 'Are you awake?', PNK, 'J', .62), (7.2, 'Update now', GRN, 'U', .36), (7.35, 'Urgent', RED, '!', .90), (7.5, '3 missed calls', VIO, '3', .50), (7.65, 'Password expired', INK, 'P', .24),
     (7.8, 'Where are you?', PNK, 'J', .72), (7.95, 'final_final_v7', BLUE, 'F', .40), (8.1, 'Low on milk', ORA, 'M', .12), (8.25, 'Urgent!!', RED, '!', .60), (8.4, 'Per my last email', VIO, '@', .33), (8.55, 'Did you see this?', GRN, '?', .74), (8.7, 'Meeting moved', BLUE, 'M', .48),
     (8.85, 'Reply all', ORA, '@', .20), (9.0, 'Are you there?', PNK, 'J', .64), (9.15, 'Call me', RED, 'C', .86), (9.6, 'Your boss is typing', INK, 'B', .47)]


def tm(s): return f'{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s % 60):02d}' + f'{s % 1:.3f}'[1:]


def width(s):
    import words as T
    return T.width(s, 'strong', SIZE_T, -.012) + HGT * 1.42 + (46 if 'typing' in s else 0)


def state(n):
    st = P.scene([(0, FACE, CONF, ROOM, STRAP, SILVER)], 20, 1500)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None; st['dial'].update(time=tm(CLOCK), tilt=0); st['glow'] = 1.0 if n >= 100 else 0.0
    st['cam'] = {**st['cam'], 'el': 3, 'az': 0, 'dist': 9.6, 'at': (0, 0, 0), 'focus': (0, 0, 0), 'blur': .012, 'shift': (0, -(CY - H / 2) / W)}
    return st


REELS = {'monday': (state, 1)}
SIZE = {'monday': (W * 3 // 2, H * 3 // 2)}


def sim():
    import pymunk
    from pymunk import Vec2d
    random.seed(5); SUB = 20; dt = 1 / FPS / SUB
    sp = pymunk.Space(); sp.gravity = (0, 3300); sp.iterations = 60; sp.collision_slop = .05; sp.collision_bias = .0001; sp.damping = .93
    x0, x1 = (W - 1080) / 2 - 6, (W + 1080) / 2 + 6; B = sp.static_body
    for s in (pymunk.Circle(B, R, (CX, CY)), pymunk.Segment(B, (x0 - 60, -4000), (x0 - 60, H + 400), 60), pymunk.Segment(B, (x1 + 60, -4000), (x1 + 60, H + 400), 60), pymunk.Segment(B, (-200, H + 20), (W + 200, H + 20), 60)): s.friction, s.elasticity = .55, .30; sp.add(s)
    def add(space, k):
        _, txt, _, _, u = M[k]; w = width(txt); l = w / 2 - HGT / 2; m = 3 + w / 400; b = pymunk.Body(m, pymunk.moment_for_segment(m, (-l, 0), (l, 0), HGT / 2)); s = pymunk.Segment(b, (-l, 0), (l, 0), HGT / 2); s.friction, s.elasticity = .5, .34
        rr = random.Random(k * 7 + 3); b.position = (min(max(x0 + u * (x1 - x0), x0 + w / 2 * .8), x1 - w / 2 * .8), -260); f = .12 if k < 5 else 1; b.angle = f * rr.uniform(-.38, .38); b.angular_velocity = f * rr.uniform(-1.6, 1.6); b.velocity = (0, 650); b.k = k; space.add(b, s); return b
    def touch(space, k):
        hit = []
        for b in space.bodies:
            if getattr(b, 'k', None) == k: b.each_arbiter(lambda a: hit.append(abs(a.total_impulse.length)) if a.contact_point_set.points else None)
        return max(hit or [0])
    # every message starts at the moment that makes it land on its beat
    N = int(WINK * FPS * SUB) + 1; start = {}; bodies = {}; land = {}; log = []
    order = sorted(range(len(M)), key=lambda k: M[k][0]); step = 0; nxt = 0
    guess = {k: int((M[k][0] - .60) / dt) for k in order}
    def run(st):                               # the whole fall with these starts -> first touch of each, places
        space = sp.copy(); alive = {}; first = {}; rows = []
        for i in range(N):
            for k in order:
                if st[k] == i: alive[k] = add(space, k)
            space.step(dt)
            for k in alive:
                if k not in first and touch(space, k) > 0: first[k] = i
            if i % SUB == 0: rows.append({k: (b.position.x, b.position.y, b.angle, b.velocity.length) for k, b in alive.items()})
        return first, rows, alive, space
    for a in range(len(order)):                # one after the other: what lies there already is right before the next one is set
        if a % 6 == 0: print('message', a, flush=True)
        for _ in range(3):
            NN = N; N = min(NN, int((M[order[a]][0] + .5) / dt)); f, _, _, _ = run({k: (guess[k] if order.index(k) <= a else 10 ** 9) for k in order}); N = NN; k = order[a]; e = f.get(k, guess[k] + int(.5 / dt)) - int(M[k][0] / dt)
            if abs(e) <= 2: break
            guess[k] -= e
    f, rows, alive, space = run(guess)
    # the wink: they fly away from the duck
    rr = random.Random(2); space.gravity = (0, 1500)
    for s in list(space.shapes): s.filter = pymunk.ShapeFilter(categories=1, mask=0)
    for k, b in alive.items():
        d = Vec2d(b.position.x - CX, b.position.y - CY - 90); q = d.length or 1; v = 1250 + rr.uniform(-150, 350) + max(0, 700 - q) * .8; d = d / q; b.velocity = (d.x * v + rr.uniform(-250, 250), d.y * v - 420); b.angular_velocity = rr.uniform(-6, 6)
    for i in range(int(2.0 * FPS)):
        for _ in range(SUB): space.step(dt)
        rows.append({k: (b.position.x, b.position.y, b.angle, b.velocity.length) for k, b in alive.items() if -900 < b.position.y < H + 900 and -900 < b.position.x < W + 900})
    out = dict(land={M[k][1] + f'#{k}': round(f[k] * dt, 3) for k in f}, rows=[{k: [round(v, 3) for v in q] for k, q in r.items()} for r in rows])
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'monday.json'), 'w')); print(len(rows), 'pictures;', {k: (v, M[int(k.split('#')[1])][0]) for k, v in out['land'].items()})


if __name__ == '__main__': sim()
