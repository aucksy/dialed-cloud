"""LIDO, taken apart for the watch: info_lido.py as it is. The watch writes the figures and the facts, moves the nets of light, the steam, the water and the flower, and lights the lamps.
pool = the floor under the water, a little larger than the opening | base = the stone rim | off, on = the whole bath with all lamps low, and with the lamp at 12 bright: the difference is the light of one lamp"""
_s = open(os.path.join(HERE, 'info_lido.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("dict(ink='#231218', lamp='#ffc890', core='#fff0e0', dusk=(.85, .70, 1.))", "dict(ink='#231218', lamp='#ffc890', core='#fff0e0', dusk=(1., .87, .88))")
_r("dict(ink='#10161e', lamp='#ffe2b4', core='#fff8ea', dusk=(.7, .82, 1.))", "dict(ink='#10161e', lamp='#ffe2b4', core='#fff8ea', dusk=(.92, .96, 1.))")
_r("lamp='#ffd98a', core='#fff3d0', dusk=(.7, .9, .95)", "lamp='#ffd08a', core='#fff0d0', dusk=(1., .95, .88)")
_r("calc(m, 'MULTIPLY', q, 3.4)", "calc(m, 'MULTIPLY', q, 0.)")
exec(compile(_s, 'info_lido.py', 'exec'), globals())
_around = around


def around(*a, **k): part('word'); r = _around(*a, **k); part(''); return r
def pose(n):
    W['new'].default_value = 0.; W['time'].default_value = 36 * .42; W['skin'].default_value = 36 * .5
    for i, (m, L) in enumerate(LAMP):
        v = 1.37 if n.t == 77. and i == 0 else .62; shine(m, 1.75 * v); [setattr(q, 'energy', e * v * 1.25) for q, e in L]
    move('flower', 0., x=76, y=-112, z=SEA)


APART = dict(live=('word', 's?'), base=dict(clear=True, w=(0, -1, 1), lean=False),
             layers=dict(pool=dict(parts=('water',), cast=('',), w=(0, -1, 1), lean=False), off=dict(parts=('', 'water'), also=True, clear=False, t=76.), on=dict(parts=('', 'water'), also=True, clear=False, t=77.)),
             turn=dict(flower=4))
