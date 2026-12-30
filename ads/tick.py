"""ads.tick: "Sound on." Small machines on the wrist, very near, in soft bright rooms. The camera stands still: Blender draws each watch ONCE with a dark screen,
and ads/cut_tick.py puts the moving dial behind its glass. `tick` picture n: 0..7 near, 10..17 the same watch for the wall, 20 the quiet one, 100 + n = with the dial (only to compare)."""
import shots
import pop as P
from pop import SILVER, WARM, DARK

BEAT = .5
# from, to (seconds of the film), face, settings, the clock at `from` (seconds after 10:00:00), room, strap, metal, look at, distance, word, its moments in the film, how many turns
T0 = 30 * 60
SHOTS = [dict(a=0, b=3, face='Elixir', conf={}, clock=T0 + 31.0, room='#8fd3f7', strap='#4aa9e0', case=SILVER, at=(0, 0), dist=5.5, word='drip', hits=(1.0, 2.0)),
         dict(a=3, b=5, face='NightDrive', conf={'look': 1}, clock=T0 - 1.5, room='#a9e5c4', strap='#2f9463', case=WARM, at=(0, .18), dist=4.8, word='tick', hits=(3.5, 4.5)),
         dict(a=5, b=7, face='Tape', conf={}, clock=T0 + 44.35, room='#ffc58f', strap='#ef8a3c', case=DARK, at=(0, .18), dist=4.8, word='whirr', hits=(5.0, 5.75, 6.75)),
         dict(a=7, b=9, face='Mixer', conf={'look': 1}, clock=T0 + 20.0, room='#ffa9cb', strap='#ff5f9e', case=DARK, at=(0, .20), dist=4.7, word='boom', hits=(7.0, 8.0)),
         dict(a=9, b=11, face='Theatre', conf={}, clock=T0 - .9, room='#ff9c86', strap='#f0573d', case=SILVER, at=(0, 0), dist=5.5, word='swoosh', hits=(9.5,)),
         dict(a=11, b=13, face='Pendulums', conf={'look': 3}, clock=T0 + 20.0, room='#c9b6ff', strap='#8f70f0', case=SILVER, at=(0, .20), dist=4.7, word='tock', hits=(11.0, 11.5, 12.0, 12.5)),
         dict(a=13, b=14, face='Shutter', conf={'look': 3}, clock=T0 - .5, room='#cfe882', strap='#93bb2f', case=SILVER, at=(0, 0), dist=5.5, word='ka-chick', hits=(13.5,)),
         dict(a=14, b=15, face='Dominoes', conf={'look': 4}, clock=60 * 60 - .35, room='#ffe07a', strap='#f3b01f', case=WARM, at=(0, .10), dist=5.0, word='clack', hits=(14.5,))]
WALL, QUIET, END = 15, 19, 24
CREAM = '#fff0da'
# the wall: eight OTHER faces in the same rooms (his words, 30 Dec: no face comes back in a film). Two that change with the minute start one second before it.
WALLS = [dict(face='Swirl', conf={}, clock=T0 + 31.0), dict(face='Pace', conf={}, clock=T0 + 14.0), dict(face='City', conf={'look': 1}, clock=T0 + 24.0), dict(face='Disco', conf={}, clock=T0 + 20.0),
         dict(face='Paper', conf={'look': 1}, clock=T0 - .5), dict(face='Scales', conf={'look': 1}, clock=T0 + 20.0), dict(face='CableCar', conf={}, clock=T0 - .5), dict(face='Weave', conf={}, clock=T0 - .5)]
CALM = dict(face='Spiral', conf={}, clock=8 * 60 + 36.0, room=CREAM, strap='#f1dcbc', case=SILVER)


def tm(s): return f'{10 + int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s % 60):02d}' + (f'{s % 1:.3f}'[1:] if s % 1 else '')


def state(n):
    lit, n = n >= 100, n % 100
    s = CALM if n == 20 else SHOTS[n % 10]
    c = dict(at=(0, 0), dist=7.79, shift=(0, -.095)) if n == 20 else dict(at=(0, 0), dist=7.1, shift=(0, -.068)) if n >= 10 else dict(at=s['at'], dist=s['dist'], shift=(0, -.115))
    st = P.scene([(0, s['face'], s['conf'], s['room'], s['strap'], s['case'])], 20, 1500)
    st['watch'] = st['disc'] = dict(at=(0, 0, 0), yaw=0, pitch=0, about=(0, 0, -.2)); st['move'] = None
    st['dial'].update(time=tm(s['clock']), tilt=0); st['glow'] = 1.0 if lit else 0.0
    st['cam'] = {**st['cam'], 'el': 3, 'az': 0, 'dist': c['dist'], 'at': (*c['at'], 0), 'focus': (0, 0, 0), 'blur': .012, 'shift': c['shift']}
    return st


REELS = {'tick': (state, 120), 'tickw': (lambda n: state(n + 10), 120)}      # tickw: the pictures of the wall, 1080 x 960
SIZE = {'tickw': (1080, 960)}
