"""PADDOCK, taken apart for the watch: info_paddock2.py as it is. The words are never drawn (the watch writes them), all marks of the scales are black (the watch lays the red ones over them), other colours for the looks 1 to 3.
base = the whole wheel and hub, lamps dark | lit = the same, all lamps on | wheel is cut out of base (paddock_take.py), so all shadows are true | the knobs once more alone, so that they can turn | figures."""
_s = open(os.path.join(HERE, 'info_paddock2.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("((.70, .69, .67), '#7a4526', '#f3ead6', '#17110c', '#ffb45e')", "((.80, .80, .81), '#e4570f', '#f7f5ee', '#0b0f18', '#ff6a08')")            # navy, orange
_r("((.12, .122, .13), '#ffc21a', '#ffc21a', '#101114', '#ffd23e')", "((.12, .122, .13), '#d3200c', '#ffc21a', '#101114', '#ff1a02')")        # black, yellow, red
_r("((.80, .68, .48), '#1f4a38', '#f1ead9', '#0f1c16', '#ffcf6a')", "((.80, .68, .48), '#12613f', '#f4eddc', '#0f1c16', '#ff9a14')")          # green, champagne
_r("'#f3ead8' if look == 0 else ACC", "('#f3ead8', '#f3ead8', '#ffc21a', '#f3ead8')[look]")
_r("'#4a0d06' if look == 0 else '#efe9dc'", "('#4a0d06', '#421a06', '#4a0d06', '#3c2205')[look]")
exec(compile(_s, 'info_paddock2.py', 'exec'), globals())
_build, _plate, _pose = build, plate, pose


def plate(n, outlines, *a, **k): return _plate(n, outlines[:2] if n == 'hub' else outlines, *a, **k)            # no words cut into the hub


def build():
    _build(); ink = bpy.data.materials['ink']
    for o in list(col.objects):
        p, bar, q = o.name.partition('|'); n = (q or p).split('.')[0]
        if n == 't' and not bar: o.data.materials[0] = ink
        elif n == 'point': o.name = f'pt{p}|point'
        elif not bar and n in ('6432', '68', '78%', 'steps', 'heart', 'battery'): o.name = f'word|{n}'


def pose(n): _pose(n); [move(k, a=0) for k in ('steps', 'heart', 'batt')]


def figure(d, x, y): plate('d', word(str(d), x, y, 95, 'saira'), -4, 9, bpy.data.materials['lacquer'], 1.2, 4)


ALL = ('', 'wheel', 'steps', 'heart', 'batt', 'glint*')
APART = dict(glow=GLOW, live=('dig', 'd8', 'd9', 'word'), base=dict(w=(0, -1, 1, -.5, .5), t=.9, lean=False),
             layers=dict(lit=dict(parts=ALL, t=59.9, clear=False, also=True, box=(-150, 100, 150, 200)), colon=dict(parts=('colon',), shade=True), pt=dict(parts=('ptheart',)), ptoff=dict(parts=('ptsteps', 'ptbatt')),
                         knobl=dict(parts=('steps',), also=True), knobm=dict(parts=('heart',), also=True), knobr=dict(parts=('batt',), also=True)), figures=dict(make=figure, at=[(-70, 40)]))
