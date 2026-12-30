"""ads.wheel: "Pause anywhere. That is your day." (film 24, a game). One watch in a yellow room. Behind its glass the faces turn like a wheel, one each beat, and over it turns a small wish.
Who stops the film gets a watch and a wish. The last one is "Dance.": the room goes dark, and the mirror ball on the wrist throws its lights on the wall.
Blender draws the wall and the watch TWICE only, with a dark screen (`wheel` picture 0 = day, 1 = night; `wheelw` = the same, wide). cut_wheel.py turns the wheel; the music (scores/wheel.py) clicks at STEPS."""
import shots
import pop as P
from pop import SILVER
from shots import hexc

FPS, BEAT = 30, .5
W, H = 1152, 2048
CX, CY = 576, 1160
WW, HW, XW = 1800, 942, 1270                           # the wide picture, and where the watch stands in it
ROOM, STRAP, NIGHT = '#ffc93a', '#f2503b', '#7048e8'
CLOCK = 10 * 3600 + 8 * 60 + 29
# the wish, the face, its colour (over the first three stands the title)
WISH = [('', 'Aloft', 0), ('', 'Aperture', 0), ('', 'Facet', 0), ('Sleep early.', 'Insomnia', 0), ('Drink water.', 'Elixir', 0), ('Keep the secret.', 'Zip', 0), ('Get lost.', 'Sextant', 0), ('Eat first.', 'Fluff', 0),
        ('Keep it simple.', 'Sector', 0), ('Look up.', 'Horizon', 0), ('Be bold.', 'Bloc', 0), ('Make a scene.', 'Theatre', 0), ('Start again.', 'Kintsugi', 0), ('Take off.', 'Cockpit', 0), ('Take it slow.', 'Whale', 0), ('Make plans.', 'Weave', 0),
        ('Walk the dog.', 'Lantern', 0), ('Go outside.', 'Canyon', 3), ('Make your own way.', 'FirstSnow', 0), ('Think big.', 'Giant', 1), ('Catch the sun.', 'Soleil', 0), ('Stay curious.', 'Midnight', 0), ('Book the trip.', 'Harbor', 0), ('Dance.', 'Disco', 1)]
RUN, SLOW, DANCE = 3.0, 12.5, 15.0                     # from RUN one step each beat; it slows down; it stops
STEPS = [1.0, 2.0] + [RUN + BEAT * k for k in range(18)] + [SLOW, 13.5, DANCE]      # the moments when a new face clicks into its place
assert len(WISH) == len(STEPS) + 1 and len({f for _, f, _ in WISH}) == len(WISH)       # his order of 30 December: no face comes two times in one film
FIRST = 0
ASK, NAME, END = 17.0, 20.0, 25.0


def tm(s): return f'{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s % 60):02d}' + f'{s % 1:.3f}'[1:]


def state(n, wide=False):
    st = P.scene([(0, 'Fluff', {'look': 2}, NIGHT if n % 10 == 1 else ROOM, ROOM if n % 10 == 2 else STRAP, SILVER)], 20, 1500)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None; st['dial'].update(time='10:08:31', tilt=0); st['glow'] = 1.0 if n >= 100 else 0.0
    st['cam'] = {**st['cam'], 'el': 3, 'az': 0, 'dist': 13.2 if wide else 6.3, 'at': (0, 0, 0), 'focus': (0, 0, 0), 'blur': .012, 'shift': ((XW - WW / 2) / WW, 0) if wide else (0, -(CY - H / 2) / W)}
    if n % 10 == 1:                                     # night in a small club: pink from the left, blue from the right
        st.update(sun=.36, air=.12, room=.12, tint=hexc('#b7a4ff'), key=((-4.4, 2.0, 3.0), (0, 0, 0), (1.1, 8), hexc('#ff5ab4'), 6.0), rim=((4.4, .6, 2.2), (0, 0, 0), (1.0, 8), hexc('#4fc3ff'), 6.0),
                  top=((0, 5.4, 2.6), (0, .6, 0), (6, 1.3), hexc('#b9a2ff'), 3.0), low=((.4, -5.4, 2.4), (0, -.5, 0), (6, 1.2), hexc('#ff7ac0'), 1.4))
    return st


REELS = {'wheel': (state, 2), 'wheelw': (lambda n: state(n, True), 2)}
SIZE = {'wheel': (W * 3 // 2, H * 3 // 2), 'wheelw': (WW * 3 // 2, HW * 3 // 2)}
