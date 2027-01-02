"""METRO, taken apart for the watch: info_metro.py as it is, each thing in its own part. The words and the signs on the tiles are never taken from here: the watch writes them."""
exec(compile(open(os.path.join(HERE, 'info_metro.py'), encoding='utf8').read(), 'info_metro.py', 'exec'), globals())
_build = build
if look == 1: C['plate'] = '#12306e'      # a clear deep blue, not almost black as look 3
WORDS = {t for _, _, t, _, _ in STOPS} | {s for s, *_ in STOPS} | {'WED 17', '1', '0', '8', '9'}


def build():
    _build(); shine(LAMPS, 1.3); bpy.context.view_layer.update()
    for o in list(col.objects):
        if o.type in ('LIGHT', 'CAMERA'): continue
        p, bar, n = o.name.rpartition('|'); n = re.sub(r'\.\d{3}$', '', n)
        if not bar: o.name = f'words|{n}' if n in WORDS and o.name != 'sun' else 'colon|c' if n == ':' else o.name
        elif p[:3] == 'car': o.matrix_world = Matrix.Rotation(math.radians(8.7 * int(p[3])), 4, 'Z') @ o.matrix_world; o.name = f'train|{n}'


def pose(n): pass
def digit(d, x, y): put(str(d), x, y, 97, -.5, 9., INK, 'archivo_700', bevel=2.2)


import re
APART = dict(live=('words', 'figold', 'fignew', 'halt[1-9]*'), base=dict(w=(0, -1, 1), lean=False), turn=dict(train=8), figures=dict(make=digit, at=[(129, 0)]),
             layers=dict(colon=dict(parts=('colon',), shade=True), halt=dict(parts=('halt0',)), **{f't_{n}': dict(parts=(f't_{n}',)) for n, *_ in LINES}))
