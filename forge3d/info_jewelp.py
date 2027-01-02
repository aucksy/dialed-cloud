"""JEWEL BOX, taken apart for the watch: info_jewel2.py as it is, but words, star flashes and light are parts of their own (info_parts.py).
base = the plate at rest, the green stone empty | full = the green stone full of light | lit-0.8 lit-0.1 lit0.7 = all stones with one of their three groups of facets in full light, at the turn of the wrist where it happens"""
_s = open(os.path.join(HERE, 'info_jewel2.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("'#15161c'][look]; SPARKS", "'#14120f'][look]; SPARKS")
_r("def words(t, x, y, size, z=0.): return text(", "def words(t, x, y, size, z=0.):\n    global TAG; old = TAG; TAG = 'facts'; o = text(")
_r("INK, 'jost_600', .5, .35, .1, 5)", "INK, 'jost_600', .5, .35, .1, 5); TAG = old; return o")
_r("plate('sign', [shift", "part('facts'); plate('sign', [shift")
_r("AH = metal('goldhand', tuple(np.array(GOLDC) * (.86, .70, .52)), .20)", "AH = metal('goldhand', tuple(np.array(GOLDC) * ((.86, .70, .52), (.66, .67, .70), (.84, .72, .66), (.86, .70, .52))[look]), .20)")
_r("if look != 3 else mat('flat', '#dfe1e8', .3, 0., Coat_Weight=1.)", "if look in (0, 2) else mat('flat', ('', '#eef3fa', '', '#23292c')[look], .3, 0., Coat_Weight=1., Coat_Roughness=.03)")
_r('* .16 + .004)', '* .36 + .006)')                                             # the empty part of the green stone still shows its facets
exec(compile(_s, 'info_jewel2.py', 'exec'), globals()); _pose = pose
APART = dict(live=('facts', 's?'), base=dict(w=(0, -1, 1), lean=False), turn=dict(hour=8, min=8, run=8),
             layers=dict(hub=dict(parts=('hub',), shade=True, lean=False), full=dict(parts=('gems',), also=True, lean=False, t=100., box=(104, -112, 192, -10)), lit=dict(parts=('gems',), also=True, lean=False, t=100., w=(-.8, -.1, .7), box=(-196, -192, 196, 236))))


def pose(n):
    move('hour', n.hour); move('min', n.minute); move('run', n.second); g_ = {-.8: 0, -.1: 1, .7: 2}.get(n.w) if n.t == 100. else None
    for m in TOPS: setv(m, 'top', (-63 + (50 if n.t == 100. else -50)) * U)
    for m, g, i in FIRE: s = .5 + .5 * math.sin(36. * (1.1 + .23 * g) + g * 2.1 + i * 1.3); setv(m, 'fire', .10 * s + (.56 if g == g_ else 0.))
