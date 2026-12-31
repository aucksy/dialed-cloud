"""ads.sono: the nine still watches of the new "Sound on", each with a dark screen, in its bright room. Square and wide, so that the cut can go near, and make a tile of it.
ads/cut_sono.py puts the moving dial behind the glass."""
import beat
import pop as P

ALL = beat.FACES + [beat.CALM]


def state(n):
    q = ALL[n]; st = P.scene([(0, 'Spiral', {}, q['room'], q['strap'], getattr(P, q['case']))], 20, 600)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None; st['dial'].update(time='10:08:36', tilt=0); st['glow'] = 0.0
    st['cam'] = {**st['cam'], 'el': 3, 'az': 0, 'dist': 9.0, 'at': (0, 0, 0), 'focus': (0, 0, 0), 'blur': .012, 'shift': (0, 0)}
    return st


REELS = {'sono': (state, 9), 'sonot': (state, 9)}                    # sonot = tall, for the two watches that fill the whole film (numbers 0 and 8)
SIZE = {'sono': (2160, 2160), 'sonot': (2160, 3040)}
