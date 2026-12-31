"""ads.ball: "One ball" (film 26). Six rooms lie next to each other. One ball jumps from watch to watch; in each of these faces the ball really counts the seconds. At the end we see all six: "It was the second hand."
Blender draws each watch only twice, as in closer.py: picture k = the watch in its whole room, 10 + k = the same watch near. cut_ball.py puts the living dials in and makes the way of the ball."""
import json, math, os
import shots
import closer as C
from pop import SILVER, WARM

NAME, FPS, BEAT, END = 'ball', 30, .5, 18.0
HALF, NEAR, PX, WIN = C.HALF, C.NEAR, C.PX, C.WIN
SEC0 = 48.                                             # the clock of all six at the start: 10:08:48. The new minute comes at 12.0
# face, room, strap, metal, the ball lands, the ball leaves, the parts of the face that are its ball, colour of the ball
W = [dict(face='Knot', room='#ffd23c', strap='#f6f1e8', case=WARM, land=.4, leave=2.0, parts=('low', 'high'), tone='red'),
     dict(face='DeepSix', room='#8fd6f8', strap='#f6f1e8', case=SILVER, land=2.5, leave=4.0, parts=('ball', 'ballShade'), tone='red'),
     dict(face='Railway', room='#ff9ec4', strap='#f4efe6', case=WARM, land=4.5, leave=6.0, parts=('roll', 'shadow'), tone='steel'),
     dict(face='Rope', room='#bfaeff', strap='#ffd057', case=SILVER, land=6.5, leave=7.5, parts=('roll',), tone='steel'),
     dict(face='WinterGarden', room='#86e3b8', strap='#f4efe6', case=WARM, land=8.0, leave=9.0, parts=('seconds',), tone='gold', pic=5),
     dict(face='EightStones', room='#ff8f70', strap='#f6f1e8', case=WARM, land=9.5, leave=12.5, parts=('seconds',), tone='gold', pic=4)]      # pic: the number of its Blender picture
for w in W: w.update(at=0, sec=SEC0, sway=0, conf={}, date='2026-06-17')
N = len(W)
WIDER, WIDE_END = 10.3, 11.4                           # the camera goes back between these moments
WIPE, BACK = 12.86, 13.3                               # the ball fills the picture; it lands in the first watch again
SAY = [(0., 1.45, ('Follow', 'the ball.')), (13.2, 14.95, ('It was the', 'second hand.')), (15., 18., None)]
UP = 17.6                                              # it jumps up, and falls down at the start of the film
tm = C.tm
RAIL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ball_rail.json')))


def way(k, t):
    """where the ball of face k is at the moment t, x and y down, the dial is 1. None: turn the measured place (its way is a circle)"""
    s = SEC0 + t; f = W[k]['face']
    if f == 'Knot':
        a = 6 * s; r = (166 + 45 * math.cos(math.radians(3.5 * a)) + 4 * math.cos(math.radians(7 * a))) / 240; return complex(r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)))
    if f == 'Railway':
        i, u = int(s // 1), s % 1; p = [complex(RAIL['bx'][j % 60], -RAIL['by'][j % 60]) / 240 for j in (i - 1, i, i + 1, i + 2)]
        return p[1] + .5 * u * (p[2] - p[0] + u * (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3] + u * (3 * (p[1] - p[2]) + p[3] - p[0])))
    return None


def state(n):
    import pop as P
    w = next(w for i, w in enumerate(W) if w.get('pic', i) == n % 10); half = NEAR if n >= 10 else HALF; d = 7.79
    st = P.scene([(0, w['face'], w['conf'], w['room'], w['strap'], w['case'])], 20, 600)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None; st['glow'] = 0.0; st['dial'].update(time='10:08:50', tilt=0)
    st['cam'] = {**st['cam'], 'el': 0, 'az': 0, 'dist': d, 'lens': 36 * .5 * d / half, 'at': (0, 0, 0), 'focus': (0, 0, 0), 'blur': .004, 'shift': (0, 0)}
    return st


REELS = {'ball': (state, 20)}
SIZE = {'ball': (PX, PX)}
