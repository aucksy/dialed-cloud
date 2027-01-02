"""SEA WINDOW, taken apart for the watch: info_shutter.py as it is. The far view comes from the prep file; the time, the date and the tiles are written by the watch. g0..g9 = the curtain from rest to the full gust."""
_s = open(os.path.join(HERE, 'info_shutter.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("part(''); l3 = _box", "part('time'); l3 = _box")
_r("part(''); o = plate('date'", "part('time'); o = plate('date'")
_r("    CUR['o'] = mesh('linen'", "    part('linen'); CUR['o'] = mesh('linen'")
_r("m, 0); tube('rod'", "m, 0); part(''); tube('rod'")
_r("('#cfd3d2', '#f6f9fc', (.92, .95, 1.)", "('#e3e2dc', '#f8fafc', (1, .97, .92)")
exec(compile(_s, 'info_shutter.py', 'exec'), globals())


def pose(n):
    sc.cycles.transparent_max_bounces = 20; PIC['node'].image = bpy.data.images.load(os.path.abspath(os.path.join(prep, 'view00.png')), check_existing=True)
    k = int(n.t) - 100 if n.t >= 99 else 0; gust = k / 9.; O = CUR['o']; CUR['clear'].default_value = .50 - .42 * gust; P = curtain(0., 1.4 + 36 * 1.1 - .12 * k, gust); O.data.vertices.foreach_set('co', (P * U).astype(np.float32).ravel()); O.data.update()
    move('sail', x=0, y=1.2, z=-324, k=1.06)
    for p, sd in (('leafl', -1), ('leafr', 1)):
        M = Matrix.Translation((sd * (X + 2) * U, 0, 5 * U)) @ Matrix.Rotation(math.radians(-sd * (33 + sd * 9 * n.w)), 4, 'Y')
        for o in of(p): o.matrix_world = M @ _first.setdefault(o.name, o.matrix_world.copy())
    for p in ('flow0', 'flow1', 'flow2', 'shade'): move(p)


FL = ('flow0', 'flow1', 'flow2')
APART = dict(live=('time', 'old', 'new'), base=dict(clear=True, w=(0, -1, 1), behind=('view',)),
             layers=dict(view=dict(parts=('view',)), sail=dict(parts=('sail',)), leafl=dict(parts=('leafl',), w=(0, -1, 1), shade=True), leafr=dict(parts=('leafr',), w=(0, -1, 1), shade=True), **{f: dict(parts=(f,), shade=True) for f in FL}, shade=dict(parts=('shade',), shade=True),
                         leaflon=dict(parts=('leafl',), cast=FL + ('shade',), also=True),
                         **{f'g{k}': dict(parts=('linen',), t=100. + k) for k in range(10)}))
