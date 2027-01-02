"""OBSERVATORY, taken apart for the watch: info_observatory2.py as it is, but the slabs are plain (the watch writes the facts), the sky in the water is one flat picture, and people, boat, doves, hands and needle are parts.
The sun stands still: shadows fall to 216 degrees, as in the loved still. az0..az7 = the court with the sun at 216 + k * 45: observatory_art.py finds the court without any shadow in them, and the shadow of the roof alone."""
_s = open(os.path.join(HERE, 'info_observatory2.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("slab(a, G, pk, gp, bz); slab(a + 30", "slab(a, [], pk, gp, bz); slab(a + 30")
_r("lathe('water', [(139., -4.6), (116.4, -4.6)], wt, 300, 0)", "part('water'); mesh('water', [(-235, -205, -4.6), (235, -205, -4.6), (235, 205, -4.6), (-235, 205, -4.6)], [(0, 1, 2, 3)], wt, 0); part('court')")
_r("    # few people, true size\n", "    part('people')\n")
_r("part('needle'); lathe('hub'", "part('hub'); lathe('hub'")
_r("    lathe('needle', [(3.7, 23)", "    part('needle'); lathe('needle', [(3.7, 23)")
_r("('#0f1a2c', '#c9d3dc', (.88, .94, 1.), '#e0662c')", "('#0f1a2c', '#3f78c0', (1, .95, .88), '#e0562c')"); _r("('#1c1430', '#c7b0a0', (1, .85, .80), '#d8506a')", "('#241430', '#d98458', (1, .87, .78), '#d83f5a')")
_r("'#7f98bd', '#7f98bd', '#9a93a0', '#8a7fae'", "'#7f98bd', '#7f98bd', '#9a93a0', '#8f86ae'")
exec(compile(_s, 'info_observatory2.py', 'exec'), globals())


def pose(n):
    k = int(n.t) - 100 if n.t >= 99 else 0; walk(216 + 45 * (k % 8))
    for o in col.objects:
        if o.type == 'LIGHT': o.hide_render = k == 8
    for p in ('hour', 'min'): move(p, 0.)
    move('boat', 90., 0., RW, 0., tip=3., k=1.25); MIR['map'].inputs['Location'].default_value = (.5, .5, 0)
    for q in range(2):
        for w in 'blr':
            for o in of(f'b{q}{w}'): o.matrix_world = Matrix.Translation((0, 0, 60 * U)) @ _first.setdefault(o.name, o.matrix_world.copy()); o.hide_render = q == 1


APART = dict(base=dict(clear=True, behind=('water',)),
             layers=dict(water=dict(parts=('water',), clear=False, box=(-180, -150, 180, 150)), people=dict(parts=('people',), shade=True), hub=dict(parts=('hub',)), needle=dict(parts=('needle',), behind=('hub',)), needlel=dict(parts=('needle',), behind=('hub',), w=(-1, 1)),
                         birdb=dict(parts=('b0b',)), birdl=dict(parts=('b0l',)), birdr=dict(parts=('b0r',)),
                         **{f'az{k}': dict(parts=('court',), also=True, t=100. + k, behind=('water',)) for k in range(1, 9)}),
             turn=dict(hour=8, min=8, boat=8))
