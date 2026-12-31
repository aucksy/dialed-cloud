"""ads.sets: twelve new faces in bright rooms, only for picture posts: Find the cat, Pick your cloth, Where are you today. Picture k = the watch in its room, 50 + k = the same watch near."""
import shots
import closer as C
from pop import SILVER, WARM

NAME, NEARNO = 'sets', 50
HALF, NEAR, PX, WIN = C.HALF, C.NEAR, C.PX, C.WIN
row = lambda face, room, strap, case: dict(face=face, room=room, strap=strap, case=case, conf={}, date='2026-06-17', at=0, sec=36., sway=0)
W = [row('Library', '#ffd23c', '#f6f1e8', WARM), row('MorningPaper', '#ff8f70', '#f6f1e8', SILVER),
     row('Silk', '#86e3b8', '#f4efe6', WARM), row('Linen', '#8fd6f8', '#f6f1e8', SILVER), row('Tartan', '#bfaeff', '#f4efe6', WARM), row('Camel', '#ffd23c', '#f6f1e8', WARM), row('Corduroy', '#ff9ec4', '#f4efe6', WARM),
     row('SeaWindow', '#ff9ec4', '#f4efe6', SILVER), row('Lido', '#ffd23c', '#f6f1e8', WARM), row('Observatory', '#8fd6f8', '#f6f1e8', WARM), row('StoneGarden', '#86e3b8', '#f4efe6', SILVER), row('Saturn', '#bfaeff', '#f4efe6', SILVER)]
N = len(W)
tm = C.tm


def state(n):
    import pop as P
    w = W[n % NEARNO]; half = NEAR if n >= NEARNO else HALF; d = 7.79
    st = P.scene([(0, w['face'], w['conf'], w['room'], w['strap'], w['case'])], 20, 600)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None; st['glow'] = 0.0; st['dial'].update(time='10:08:36', tilt=0)
    st['cam'] = {**st['cam'], 'el': 0, 'az': 0, 'dist': d, 'lens': 36 * .5 * d / half, 'at': (0, 0, 0), 'focus': (0, 0, 0), 'blur': .004, 'shift': (0, 0)}
    return st


REELS = {NAME: (state, 100)}
SIZE = {NAME: (PX, PX)}
