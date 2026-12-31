"""ads.closer: "Look closer." (film H). The camera dives into the small dial of a watch. There is a bright room with another watch in it. Again and again, with the beat. The last picture is the first one again.
Blender draws each watch only twice, straight from the front, with a dark screen: `closer` picture k = the watch in its whole room, 10 + k = the same watch near. cut_closer.py puts the living dials in and makes the dive."""
import shots
import pop as P
from pop import SILVER, WARM, DARK
from shots import hexc

FPS, BEAT, WIN = 30, .5, 3.42                          # WIN: so many dial radii of the next room fill the whole picture
# arrives at, face, settings, room, strap, metal, the small round thing (x, y up, radius; the dial is 1), turn of the next room, the clock when it arrives, words, how much the wrist moves
W = [dict(at=0, face='Regatta', conf={}, room='#ff9d2e', strap='#f6f1e8', case=SILVER, hole=(0, -.357, .300), roll=24, sec=38, say=('Look', 'closer.'), sway=0),
     dict(at=2, face='Peacock', conf={}, room='#ff9ec4', strap='#ff6fa6', case=WARM, hole=(-.382, -.258, .172), roll=-28, sec=42, say=('Closer.',), sway=16),
     dict(at=4, face='Ramen', conf={}, room='#ffd23c', strap='#f2503b', case=WARM, hole=(.236, .556, .100), roll=30, sec=20, say=('Closer.',), sway=0),
     dict(at=6, face='Pleat', conf={}, room='#8fd6f8', strap='#f3ebe2', case=WARM, hole=(0, -.394, .200), roll=-24, sec=38, say=('Keep', 'going.'), sway=16),
     dict(at=7.5, face='Poise', conf={}, room='#ff6f61', strap='#f4efe6', case=SILVER, hole=(-.385, .264, .154), roll=26, sec=12, say=(), sway=0),
     dict(at=9, face='Cockpit', conf={}, room='#86e3b8', strap='#26282b', case=DARK, hole=(0, -.425, .322), roll=-22, sec=36, say=(), sway=0),
     dict(at=10, face='Tweed', conf={}, room='#bfaeff', strap='#5b3413', case=WARM, hole=(-.820, .002, .088), roll=26, sec=36, say=(), sway=0),
     dict(at=11, face='Eclipse', conf={}, room='#ffb3a0', strap='#23262d', case=DARK, hole=(0, 0, .435), roll=-30, sec=30, say=(), sway=0),
     dict(at=12, face='Aperture', conf={}, room='#6fd0ea', strap='#37a9cc', case=DARK, hole=(0, 0, .385), roll=24, sec=20, say=None, sway=16)]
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
