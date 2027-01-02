"""BADGES: olive canvas with sewn badges. The shape of each badge says what it is: a sun, a heart, a letter, a drop, a battery. The time is sewn in thick white thread. A needle sews one stitch each second round the edge; a new minute takes the old figure out and sews the new one."""
PARTS = 'APART' in globals()                                                          # taken apart for the watch (info_parts.py)
LEAN, SWING, GLOW, EXP = 7., 52., .0, .45
THREAD = ['#f2843c', '#f2b134', '#c93a32', '#d8b25a'][look]


def cloth(n, x0=-240, x1=240, y0=-240, y1=240):
    """one layer from the prep script: a true relief with its threads"""
    z = np.load(os.path.join(prep, n + '_z.npy')); k = len(z); a, b, c, d = [int(q) for q in ((240 - y1) * k / 480, (240 - y0) * k / 480, (x0 + 240) * k / 480, (x1 + 240) * k / 480)]; v = (np.arange(k) + .5) * 480 / k - 240; X, Y = np.meshgrid(v[c:d], -v[a:b]); z = z[a:b, c:d]; h, w = z.shape; i, j = np.meshgrid(np.arange(h - 1), np.arange(w - 1), indexing='ij'); F = np.stack([i * w + j, (i + 1) * w + j, (i + 1) * w + j + 1, i * w + j + 1], -1).reshape(-1, 4); V = np.stack([X, Y, z], -1).reshape(-1, 3); ok = (np.hypot(V[F, 0], V[F, 1]) < 236).all(1); use = np.zeros(len(V), bool); use[F[ok].ravel()] = True; new = np.cumsum(use) - 1
    m = mat(n, '#ffffff', .5, 0., Sheen_Weight=.03); i = picture(m, n + '.png'); vec = i.inputs[0].links[0].from_socket
    def tex(f, how='Linear'): t = node(m, 'TexImage', extension='EXTEND', interpolation=how); t.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f)), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; link(m, vec, t.inputs[0]); return t.outputs[0]
    r = node(m, 'MapRange'); r.inputs[3].default_value, r.inputs[4].default_value = .85, .25; k_ = node(m, 'MapRange'); k_.inputs[3].default_value, k_.inputs[4].default_value = .04, .95; o_ = tex(n + '_r.png'); link(m, o_, r.inputs[0]); link(m, o_, k_.inputs[0]); link(m, k_.outputs[0], psh(m).inputs['Specular IOR Level']); link(m, r.outputs[0], psh(m).inputs['Roughness']); bump(m, tex(n + '_h.png'), .042, 1.)
    if PARTS and n != 'bare/basep': a = node(m, 'Math', operation='GREATER_THAN'); a.inputs[1].default_value = .002; link(m, tex(n + '_o.png', 'Closest'), a.inputs[0]); link(m, a.outputs[0], psh(m).inputs['Alpha'])
    elif n not in ('bare/basep', 'base'):
        o = tex(n + '_o.png', 'Closest'); p, a, b, c = node(m, 'Value'), node(m, 'Math', operation='GREATER_THAN'), node(m, 'Math', operation='LESS_THAN' if n == 'new' else 'GREATER_THAN'), node(m, 'Math', operation='MULTIPLY'); a.inputs[1].default_value = .002; link(m, o, a.inputs[0]); link(m, o, b.inputs[0]); link(m, p.outputs[0], b.inputs[1]); link(m, a.outputs[0], c.inputs[0]); link(m, b.outputs[0], c.inputs[1]); link(m, c.outputs[0], psh(m).inputs['Alpha']); mesh(n, V[use], new[F[ok]], m, 0); return p
    mesh(n, V[use], new[F[ok]], m, 0)


APART = dict(base=dict(w=(0, -1, 1), lean=False), figures=dict(make=lambda d, x, y: cloth(f'bare/dig{d}', 80, 178, -60, 76), at=[(128, 8)]), turn=dict(needle=8), layers=dict(dots=dict(parts=('dots',), shade=True), ring=dict(parts=('st[0-9]*',), shade=True)))


def build():
    if PARTS: part(''); cloth('bare/basep'); part('dots'); cloth('bare/dots', -14, 14, -30, 46); part('')
    else: sewn()
    rest()


def sewn():
    global OLD, NEW; part(''); cloth('base'); part('old'); OLD = cloth('old', 80, 178, -60, 76); part('new'); NEW = cloth('new', 80, 178, -60, 76); part('')


def rest():
    lathe('ring', [(234, -6), (234, 5), (235.5, 7.5), (238.5, 7.5), (240.5, 5), (241, -6)], brushed('ring', BRASS, .3, True), 360)
    th = mat('thread', THREAD, .4, 0., Sheen_Weight=.3); c, t = node(th, 'TexCoord'), node(th, 'TexWave'); steel = metal('steel', (.88, .89, .92), .12)
    for i in range(60):
        part(f'st{i}'); a = np.linspace(i * 6 + .7, i * 6 + 5.3, 9); q = np.linspace(-1, 1, 9); tube('stitch', [at(b, 222, 1. + 1.9 * math.sqrt(max(0, 1 - u * u * .98))) for b, u in zip(a, q)], 1.75 * np.sqrt(np.clip(1.02 - q ** 6, .05, 1)), th, 10)
    part('needle'); q = np.linspace(0, 1, 30); tube('needle', [at(4 + 15.5 * u, 222 + 7 * u * (1 - u), 5.5 + 4.5 * math.sin(u * math.pi * .9)) for u in q], 1.65 * np.clip(np.minimum((1 - q) * 9, 1), .06, 1), steel, 14); lathe('eye', [(0, .2), (1.6, .1), (2.3, -.8)], steel, 20, 40, at(4.4, 222.2)[:2])
    q = np.linspace(0, 1, 26); part('needle' if PARTS else 'tail'); tube('tail', [at(.2 + 4.4 * u, 222 - 5 * math.sin(u * math.pi), 2 + 5. * u) for u in q], .85, th, 8); studio(.85, 15, (1, .955, .9), 36)
    # a long window: when the wrist turns its light runs over the shining threads
    part('sweep'); o = plate('sweep', [shift(rr(84, 1100, 8), 0, 0, 24)], 430, 2, light('sweep', (1., .94, .84), 11.), .5, 0); o.visible_camera = o.visible_diffuse = o.visible_shadow = False; part('')


def pose(n):
    if PARTS: return move('sweep', x=160. * n.w if n.w else -640.), move('needle')
    move('sweep', x=mix(-560, 560, wristway(n.i)) if n.i is not None else -640 if not n.w else 160 * n.w)
    for i in range(60): move(f'st{i}', show=i < n.tick or (n.tick == 0 and n.new < 1 and n.i is not None and i >= int((n.new + .0) * 60)) or (n.i is None and i < n.tick))
    q = ease(n.f / .45); a = (n.tick - 1 + q) * 6; dip = math.sin(math.pi * min(1, n.f / .45)); move('needle', a=a, tip=-7 * dip, toward=(a + 100) % 360, about=(0, 0)); move('tail', a=a)
    OLD.outputs[0].default_value = 0. if n.i is None else 1.01 * min(1., max(0., (n.new + .62) / .55)); NEW.outputs[0].default_value = 0. if n.i is None else 1.01 * min(1., max(0., (n.new + .05) / .85))
