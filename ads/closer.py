"""ads.closer: "Look closer." (film H). The camera dives into the small dial of a watch. There is a bright room with another watch in it. Again and again, with the beat. The last picture is the first one again.
Blender draws each watch only twice, straight from the front, with a dark screen: `closer` picture k = the watch in its whole room, 10 + k = the same watch near. cut_closer.py puts the living dials in and makes the dive."""
import shots
import pop as P
from pop import SILVER, WARM, DARK
from shots import hexc

FPS, BEAT, WIN = 30, .5, 3.42                          # WIN: so many dial radii of the next room fill the whole picture
# arrives at, face, settings, room, strap, metal, the small round thing (x, y up, radius; the dial is 1), turn of the next room, the clock when it arrives, words, how much the wrist moves
W = [dict(at=0, face='DeepSix', conf={}, room='#ff9d2e', strap='#f6f1e8', case=SILVER, hole=(.309, -.530, .190), roll=24, sec=36, say=('Look', 'closer.'), sway=0),
     dict(at=2, face='Barograph', conf={}, room='#ff9ec4', strap='#c98a5a', case=WARM, hole=(-.487, -.474, .210), roll=-28, sec=42, say=('Your', 'heart.'), sway=0),
     dict(at=4, face='NightSky', conf={}, room='#ffd23c', strap='#27356b', case=SILVER, hole=(.004, -.430, .200), roll=30, sec=59, say=('The', 'moon.'), sway=16, date='2026-06-29'),
     dict(at=6, face='FrontDesk', conf={}, room='#8fd6f8', strap='#2f5a45', case=WARM, hole=(-.004, -.410, .150), roll=-24, sec=38, say=('Your', 'steps.'), sway=0),
     dict(at=7.5, face='Railway', conf={}, room='#86e3b8', strap='#f4efe6', case=WARM, hole=(.491, .491, .148), roll=26, sec=12, say=('The', 'weather.'), sway=0),
     dict(at=9, face='WindRose', conf={}, room='#ff6f61', strap='#2b3a66', case=WARM, hole=(0, 0, .505), roll=-22, sec=36, say=(), sway=0),
     dict(at=10, face='Lighthouse', conf={}, room='#bfaeff', strap='#e0483a', case=SILVER, hole=(0, 0, .240), roll=26, sec=36, say=(), sway=0),
     dict(at=11, face='WorldTime', conf={}, room='#ffb3a0', strap='#8a5a34', case=WARM, hole=(0, 0, .485), roll=-30, sec=30, say=(), sway=16),
     dict(at=12, face='Cupola', conf={}, room='#6fd0ea', strap='#e9ecef', case=SILVER, hole=(0, 0, .575), roll=24, sec=20, say=None, sway=16)]
END = 16.0
DIVE = [1.05, 1.05, 1.10, .95, .85, .72, .74, .72, .85]       # how long each dive takes, in seconds
assert len({w['face'] for w in W}) == len(W)            # no face two times in one film
N = len(W)
HALF, NEAR = 3.5, 1.55                                 # half the width of the two pictures, in dial radii
PX = 2400


def tm(s): s = 36480 + s; return f'{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s % 60):02d}' + f'{s % 1:.3f}'[1:]


def state(n):
    w = W[n % 10]; half = NEAR if n >= 10 else HALF; d = 7.79
    st = P.scene([(0, w['face'], w['conf'], w['room'], w['strap'], w['case'])], 20, 600)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None; st['glow'] = 0.0; st['dial'].update(time='10:08:30', tilt=0)
    st['cam'] = {**st['cam'], 'el': 0, 'az': 0, 'dist': d, 'lens': 36 * .5 * d / half, 'at': (0, 0, 0), 'focus': (0, 0, 0), 'blur': .004, 'shift': (0, 0)}
    return st


REELS = {'closer': (state, 20)}
SIZE = {'closer': (PX, PX)}
