"""wow_logo3.py: eight signs for Dialed that say "watch", in metal, lacquer, enamel and cloth.   blender -b -P wow_logo3.py -- <scene> <look> <any folder> out.png pixels samples
The shapes come from marks3.json (marks3.py). The tools are the first part of wow_logo.py."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); W3 = open(os.path.join(D, 'wow_logo.py'), encoding='utf8').read(); G = globals(); __file__ = os.path.join(D, 'wow_logo.py'); exec(compile(W3[:W3.index('def moon():')], 'wow_logo.py', 'exec'), G)
S = json.load(open(os.path.join(D, 'marks3.json')))[name]; HR, MN = 304., 48.
DX = dict(case=-8, new=-8, cut=-8, strap=-6, chrono=-10, bezel=-8).get(name, 0)
FINE = (1., .715, .375)
P = lambda k: [r for p in S[k] for r in p]
rad = math.radians


TOP = []; DARK = ('ground', 'deep', 'onyx', 'front', 'night', 'dial', 'ink')


def table(k=1., top=1.):
    """the light of night(), and more of the room: the dark half of a cut hand stays warm gold and never goes black"""
    night(k); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .75; lamp(140, 50, (8, 6), 1.05 * k, (1, .90, .76), see='shine'); TOP.append(lamp(318, 80, (8, 8), 1.05 * k * top, (1, .95, .87), dist=13, see='shine')); lamp(225, 45, (5, 5), .6 * k, (1, .92, .82), see='shine')


def brushed(n, c=FINE, rough=.28, x=0., y=0., aniso=.88, coat=.35):
    """metal brushed in rays out of one point: a fan of light turns round it"""
    m = mat(n, c, rough, 1., Coat_Weight=coat, Coat_Roughness=.05); rays(m, x + DX, y, aniso); return m


def grained(n, c=FINE, rough=.24, ax=0, k=.0016):
    """metal with fine straight lines"""
    m = mat(n, c, rough, 1., Coat_Weight=.3, Coat_Roughness=.06); noise(m, 3., 6, (1, 60, 1) if ax == 0 else (60, 1, 1), k, .5); return m


def dial(n, r, z, m, x=0., y=0.): return lathe(n, [(1e-3, z), (r, z)], m, 720, 30, (x, y))


def rim(n, r0, r1, z0, z1, m, e=3., x=0., y=0., dome=0.):
    """a ring with round edges; dome lifts the middle of its top"""
    q = np.linspace(0, math.pi / 2, 9); w = (r1 - r0) / 2; A = [(r0, z0)] + [(r0 + e - e * math.cos(t), z1 - e + e * math.sin(t)) for t in q]; t = np.linspace(0, 1, 24)[1:-1]; A += [(r0 + e + (2 * w - 2 * e) * s, z1 + dome * math.sin(math.pi * s)) for s in t]; A += [(r1 - e + e * math.sin(s), z1 - e + e * math.cos(s)) for s in q] + [(r1, z0)]; return lathe(n, A, m, 900, 34, (x, y))


def facet(n, a, prof, z, h, m, x=0., y=0., side=2.4):
    """a cut hand: prof = (place along the hand, width) from the tail to the point; a ridge runs in the middle, so one half shines and the other is dark"""
    Q = np.array(prof, float); k = len(Q); L, w = Q[:, 0], Q[:, 1] / 2; hh = h * np.minimum(1, w / max(w.max() * .45, .1)); hh[0] = 0. if w[0] < 1 else hh[0]; s = np.linspace
    V = np.concatenate([np.column_stack([q * w, L, np.full(k, 0.) + zz]) for q, zz in ((-1, 0.), (-1, side), (0, side + hh), (1, side), (1, 0.), (0, 0.))]); F = [[c * k + i, c * k + i + 1, (c + 1) * k + i + 1, (c + 1) * k + i] for c in range(4) for i in range(k - 1)]; F += [q for e in (0, k - 1) for q in ([e, k + e, 2 * k + e, 5 * k + e], [5 * k + e, 2 * k + e, 3 * k + e, 4 * k + e])]
    V = np.column_stack([V[:, 0] * math.cos(rad(a)) + V[:, 1] * math.sin(rad(a)) + x, -V[:, 0] * math.sin(rad(a)) + V[:, 1] * math.cos(rad(a)) + y, V[:, 2] + z]); o = mesh(n, V, F, m, 12); b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method, b.angle_limit = .5 * U, 3, 'ANGLE', rad(14); return o


def block(n, x0, y0, x1, y1, z, h, m, c=4.5):
    """an hour mark cut like a gold bar: a flat top and four sloped sides"""
    B = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; T = [(x0 + c, y0 + c), (x1 - c, y0 + c), (x1 - c, y1 - c), (x0 + c, y1 - c)]; V = [(*p, z) for p in B] + [(*p, z + h * .45) for p in B] + [(*p, z + h) for p in T]; F = [[i + k, (i + 1) % 4 + k, (i + 1) % 4 + k + 4, i + k + 4] for k in (0, 4) for i in range(4)] + [[8, 9, 10, 11]]; o = mesh(n, V, F, m, 12); b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = .7 * U, 3; return o


def knob(n, x, w, r, m, z=6., teeth=30, stem=8., rs=11., a=90., dep=1.7):
    """a crown seen from the side: a wheel with fine grooves and soft edges, on its stem. x = where it starts, a = the direction"""
    t = np.linspace(0, 2 * math.pi, teeth * 14, endpoint=False); g = dep * (.5 - .5 * np.tanh(2.6 * np.cos(t * teeth)) / math.tanh(2.6)); e = min(4., w * .22); q = np.linspace(0, math.pi / 2, 7); R = [(x, 1e-3, 0)] + [(x + e - e * math.cos(s), r - e + e * math.sin(s), 1) for s in q] + [(x + w - e + e * math.sin(s), r - e + e * math.cos(s), 1) for s in q] + [(x + w, 1e-3, 0)]
    V = np.concatenate([np.column_stack([np.full(len(t), X), (rr - g * o) * np.sin(t), (rr - g * o) * np.cos(t)]) for X, rr, o in R]); k, s = len(R), len(t); i, j = np.meshgrid(np.arange(k - 1), np.arange(s), indexing='ij'); j2 = (j + 1) % s; F = np.stack([i * s + j, (i + 1) * s + j, (i + 1) * s + j2, i * s + j2], -1).reshape(-1, 4)
    B = np.array([[x - stem, rs], [x + 2, rs]]); q = np.linspace(0, 2 * math.pi, 96, endpoint=False); V2 = np.concatenate([np.column_stack([np.full(96, X), rr * np.sin(q), rr * np.cos(q)]) for X, rr in B]); j = np.arange(96); F2 = np.column_stack([j, j + 96, (j + 1) % 96 + 96, (j + 1) % 96])
    c, d = math.cos(rad(90 - a)), math.sin(rad(90 - a)); T = lambda A: np.column_stack([A[:, 0] * c - A[:, 1] * d, A[:, 0] * d + A[:, 1] * c, A[:, 2] + z]); mesh(n, T(V), F, m, 40); mesh(n + ' stem', T(V2), F2, m, 40)


def hub(z, r, m, hole=0., dark=None, x=0., y=0., h=5., low=3.):
    q = np.linspace(0, math.pi / 2, 9); lathe('hub', ([(1e-3, z + h)] if not hole else [(hole, z + h - 3.5), (hole + 1.2, z + h - .3), (hole + 2, z + h)]) + [(r - 2.5 + 2.5 * math.sin(s), z + h - 2.5 + 2.5 * math.cos(s)) for s in q] + [(r, z - low)], m, 256, 34, (x, y)); hole and dark and dial('pin', hole + .5, z + h - 3, dark, x, y)


def piano(c='#060607', rough=.32): return ground(c, rough, 1., .045)
def ivory(n='ivory', c='#fbf3e3'): return mat(n, c, .3, 0., Coat_Weight=.7, Coat_Roughness=.04, Subsurface_Weight=.08, Subsurface_Scale=.04)
def onyx(n='onyx', c='#050507'): return mat(n, c, .3, 0., Specular_IOR_Level=.25, Coat_Weight=.6, Coat_Roughness=.03)


STL = (.86, .87, .88)
pen = lambda L, w0, w1, y0=0.: [(y0, w0), (L - w1 * .62, w1), (L, .3)]
bat = lambda L, w0, w1, y0=0.: [(y0, w0), (L, w1)]


def ten():
    """only what a watch needs: two strong hands, three marks, and the crown where three o'clock is"""
    g = gold(rough=.13); t = 158.; k = gold('mark', .15)
    for x0, y0, x1, y1 in ((-29, t - 42, -5, t), (5, t - 42, 29, t), (-13, -t, 13, -t + 60), (-t, -13, -t + 42, 13)): block('mark', x0, y0, x1, y1, 0, 12, k, 5.)
    facet('hour', HR, pen(106, 26, 40, 12), 7, 7, g); facet('minute', MN, pen(154, 22, 34, 12), 13, 7, g); hub(19, 27, gold('hub', .14), 9.5, onyx(), low=19.); knob('crown', t - 30, 30, 36, g, 2, 34, 14, 15); floor(piano()); table(1.2)


def case():
    """a gold watch case; the two hands open the night like a door and the day comes in"""
    g = satin('case', FINE, 620., (DX, 0)); plate('case', P('case'), 0, 9, 2.6, g, 6); e = gold('edge', .10); rim('bezel', 107, 121, 8, 30, e, 5, dome=2.); knob('crown', 131, 20, 23, e, 12, 28)
    n = brushed('night', (.006, .014, .05), .30, coat=1.); dial('night', 108.4, 9, n); d = mat('day', '#ffe9c0', .35, 0., Coat_Weight=.8, Coat_Roughness=.05, Emission_Color='#ffd58c', Emission_Strength=.30); plate('day', P('day'), 9, .8, .35, d, 3)
    facet('hour', HR, bat(76, 8, 11, -1), 13, 3, e); facet('minute', MN, bat(105, 7, 10, -1), 16, 3, e); hub(19, 10.5, e); floor(ground('#0a1838', .36, .8, .08)); table(1.2)


def new():
    """one watch, two faces: every sign on the dark side has its answer on the light side"""
    g = gold(rough=.13); e = gold('edge', .10); rim('case', 130, 146, 0, 26, e, 5.5, dome=2.5); knob('crown', 150, 20, 26, e, 9, 30); half = lambda s: [[(0, -130.5)] + [marks.at(a * s, 130.5) for a in np.linspace(180, 0, 400)] + [(0, 130.5)]]
    plate('left', half(-1), 2, 3, .5, onyx(), 3); plate('right', half(1), 2, 3, .5, ivory(), 3); tube('seam', [(0, -130, 9.2), (0, 130, 9.2)], 1.5, e, 20)
    for k in (7, 8, 9, 10, 11): facet('bar', k * 30, [(90, 14), (119, 14)], 9, 2.6, g)
    for k in (1, 2, 3, 4, 5): x, y = marks.at(k * 30, 108); lathe('dot', [(1e-3, 12.6)] + [(8.6 * q, 9 + 3.6 * math.sqrt(1 - q ** 2.4)) for q in np.linspace(.05, 1, 24)] + [(8.6, 8)], onyx('bead'), 96, 40, (x, y))
    facet('hour', HR, bat(68, 13, 24, 1), 13, 4, g); facet('minute', MN, bat(97, 11, 21, 1), 13, 4, mat('ink', '#0b0b0d', .22, .3, Coat_Weight=1., Coat_Roughness=.04)); hub(18, 11, e); floor(ground('#e9dfcc', .5, .3, .15, .002, 50)); day(1.12, 11.5, 36, fill=.8)


def cut():
    """one disc of gold; the time is cut out of it"""
    g = brushed('disc', rough=.30, aniso=.9, coat=.25); plate('disc', P('disc'), 0, 8, 1.8, g, 6); knob('crown', 152, 17, 24, gold('k', .13), 8, 28); floor(mat('deep', '#040405', .5, 0., Coat_Weight=.6, Coat_Roughness=.12)); table(1.25, .42)


def cloth(n, polys, z, c0, c1):
    """cloth in broad stripes: every thread is drawn, over two and under two"""
    N = 3072; k = N / 480; y, x = np.meshgrid((np.arange(N) + .5) / k - 240, (np.arange(N) + .5) / k - 240, indexing='ij'); p = 2.4; u, v = x / p, y / p; iu, iv = np.floor(u), np.floor(v); over = (iu - iv) % 4 < 2; fu, fv = u - iu - .5, v - iv - .5; rng = np.random.default_rng(3); a, b = (iu - iv) % 4, (iv - iu) % 4
    pos = np.where(over, (iv - iu + fv + .5) % 4, (iu - iv + fu + .5) % 4); arch = np.clip(np.sin(np.pi * np.clip(np.where(over, ((v - iu) % 4) - 2 + 0, ((u - iv) % 4)), 0, 2) / 2), 0, 1); rd = np.sqrt(np.clip(1 - (2 * np.where(over, fu, fv)) ** 2 * .92, 0, 1)); ht = rd * (.62 + .38 * arch)
    tw = np.sin(2 * np.pi * (np.where(over, v * 1.7 + fu * 1.3, u * 1.7 + fv * 1.3))); tone = rng.normal(0, 1, (600, 600)); t1 = tone[iu.astype(int) % 600, 1], tone[2, iv.astype(int) % 600]; var = np.where(over, t1[0], t1[1]); st = ((y - x * .7) + 1e4) % 25; line_ = np.clip((3.6 - np.abs(st - 12.5)) / 1.2, 0, 1)
    A, B = np.array(hexc(c0)[:3]), np.array(hexc(c1)[:3]); A = np.where(over[..., None], A, np.array(hexc('#8f6442')[:3])); C = A * (1 - line_[..., None]) + B * line_[..., None]; C = C * (1 + .09 * var + .10 * tw + .05 * rng.normal(0, 1, C.shape[:2]))[..., None] * (.66 + .40 * ht[..., None]); m = mat(n, '#808080', .85, 0., Sheen_Weight=.35, Sheen_Roughness=.4)
    for key, arr in (('col', C), ('hgt', np.repeat((ht + .08 * tw)[..., None], 3, 2))):
        im = bpy.data.images.new(key, N, N, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([np.clip(arr, 0, 1), np.ones((N, N, 1))], 2).astype(np.float32).ravel()); im.pack(); c, q, i = node(m, 'NewGeometry'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'); q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / 4.8, 1 / 4.8, 1), (.5 - DX / 480, .5, 0); i.image = im; link(m, c.outputs['Position'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); bump(m, i.outputs[0], .022, .9) if key == 'hgt' else link(m, i.outputs[0], psh(m).inputs['Base Color'])
    return plate(n, polys, z, 3, 2.6, m, 6)


def strap():
    """a watch that is dressed: a strap of striped cloth, a gold case, a light dial"""
    cloth('strap', P('strap'), 0, '#d8b189', '#120d0b'); g = gold(rough=.12); rim('case', 93, 103, 0, 26, g, 4.6, dome=1.5); dial('dial', 94, 15, ivory()); knob('crown', 107, 18, 22, g, 10, 26); k = mat('ink', '#0a0a0c', .2, .3, Coat_Weight=1., Coat_Roughness=.04); facet('hour', HR, bat(54, 11, 20, -1), 18, 4, k); facet('minute', MN, bat(78, 10, 18, -1), 21, 4, k); hub(24, 11, k)
    for y in (-1, 1): tube('bar', [(-49, y * 107, 9), (49, y * 107, 9)], 5.5, g, 32); [ball('end', (x * 49, y * 107, 9), 5.5, g, seg=48) for x in (-1, 1)]
    for a in range(0, 360, 30): facet('bar', a, [(76, 3.4), (90, 3.4)] if a % 90 else [(68, 5), (90, 5)], 15, 1.6, g, side=1.)
    floor(ground('#070708', .42, .6, .12)); table(1.2)


def chrono():
    """crown and two pushers: the outline alone says watch"""
    s = mat('steel', STL, .13, 1., Coat_Weight=.2, Coat_Roughness=.05); g = gold(rough=.13); rim('case', 121, 134, 0, 28, s, 5.5, dome=2.); dial('dial', 122, 13, onyx('dial', '#0a0a0c')); knob('crown', 138, 20, 21, s, 11, 26, 8, 12)
    for a in (55, 125): knob('push', 143, 16, 21, s, 11, 26, 12, 13, a, 0.)
    w = mat('silver', '#efece4', .3, .15, Coat_Weight=.5, Coat_Roughness=.06)
    for x, y, r, a, l, q in ((-34, -58, 47, 60, 38, 1.), (57, -35, 29, 330, 22, .75)):
        dial('sub', r - 2, 13.8, w, x, y); rim('subrim', r - 3.5, r, 12, 16.5, s, 1.6, x, y); [facet('tick', b, [(r - 11 * q - 4, 2.2 * q), (r - 5.5, 2.2 * q)], 13.6, .5, onyx('tick'), x, y, .4) for b in range(0, 360, 30)]; facet('subhand', a, bat(l * .92, 6 * q, 8 * q, -8 * q), 16, 2, g, x, y); hub(17, 5.8 * q, g, 0, None, x, y, 3)
    [facet('min', a, [(112 if a % 30 else 104, 1.3 if a % 30 else 4.2), (118, 1.3 if a % 30 else 4.2)], 13, .6, w if a % 30 else g, side=.5) for a in range(0, 360, 6)]
    facet('hour', HR, bat(76, 11, 24, -1), 19, 4, g); facet('minute', MN, bat(112, 10, 21, -1), 22, 4, g); hub(25, 12, g); f = mat('plate', (.66, .585, .50), .38, 1., Coat_Weight=.2, Coat_Roughness=.15); noise(f, 2.2, 7, (1, 90, 1), .0022, .5); floor(f); day(1.1, 11., 36)


def many():
    """one watch and more faces behind it, like cards in a hand"""
    e = gold('edge', .11); k = onyx('ink'); C = [(41, 30, onyx('front')), (-9, 15, ivory()), (-59, 0, brushed('gold', rough=.3, x=-59))]
    for i, (x, z, m) in enumerate(C): rim('rim', 106, 112, z - (0 if i == 2 else 3), z + 13, e, 3, x, 0); dial('dial', 107, z + 9, m, x)
    for a in (0, 90, 180, 270): facet('bar', a, [(82, 9.5), (101, 9.5)], 39, .8, e, 41, side=1.6)
    for a in (225, 247.5, 270, 292.5, 315): x, y = marks.at(a, 90); lathe('dot', [(1e-3, 28.)] + [(7 * q, 24.5 + 3.5 * math.sqrt(1 - q ** 2.4)) for q in np.linspace(.05, 1, 24)] + [(7, 23)], k, 96, 40, (x - 9, y)); facet('bar2', a, [(78, 8.5), (100, 8.5)], 9, 2., k, -59, side=1.2)
    facet('hour', HR, bat(60, 12, 24, -1), 43, 4, e, 41); facet('minute', MN, bat(88, 11, 21, -1), 47, 4, e, 41); hub(50, 12, e, 0, None, 41); knob('crown', 157, 18, 22, e, 36, 28); floor(ground('#5c0b14', .36, .8, .09)); table(1.2)


def bezel():
    """the ring of a watch for the sea, turned until its light meets the minute hand: this is your moment"""
    s = brushed('ring', STL, .30, aniso=.8, coat=.2); p = mat('steel', STL, .12, 1., Coat_Weight=.2, Coat_Roughness=.05); O = P('bezel'); plate('ring', O, 3, 9, 2.2, s, 5); rim('in', 90, 97, 0, 28, p, 3); rim('out', 128, 131, 10, 28.2, p, 1.2)
    b = brushed('dial', (.010, .040, .030), .3, coat=1.); dial('dial', 92, 8, b); L = mat('lume', '#dffbe6', .35, 0., Emission_Color='#a9ffd0', Emission_Strength=1.5, Coat_Weight=1., Coat_Roughness=.03); x, y = marks.at(MN, 117); rim('cup', 15.5, 21, 18, 30, p, 2., x, y); lathe('lume', [(1e-3, 34)] + [(15.8 * q, 26 + 8 * math.sqrt(1 - q ** 2.2)) for q in np.linspace(.04, 1, 40)] + [(15.8, 20)], L, 160, 0, (x, y))
    ink = onyx('cut'); [facet('mark', MN + 30 * i, [(107, 5.5), (125, 5.5)], 27.2, .5, ink, side=.3) for i in range(1, 12)]
    facet('hour', HR, bat(58, 12, 25, -1), 13, 4, p); facet('minute', MN, bat(85, 11, 22, -1), 16, 4, p); hub(19, 14, p); knob('crown', 150, 18, 24, p, 12, 28); floor(ground('#06352b', .36, .8, .09)); G['GLOW'] = 1.; table(1.2, .5)


globals()[name](); print(f'## built {name} in {time.time() - t0:.0f}s', flush=True); GLASS = False
for o in bpy.data.objects:
    if o.type in ('MESH', 'CURVE') and not o.name.startswith('floor'): o.location.x += DX * U
if TOP:                                                              # the lamp right above is for the metal only: lacquer would show it as a square
    q = bpy.data.collections.new('no top light'); [q.objects.link(o) for o in bpy.data.objects if o.type in ('MESH', 'CURVE') and o.data.materials and o.data.materials[0].name.split('.')[0] in DARK]
    for t in q.collection_objects: t.light_linking.link_state = 'EXCLUDE'
    for l in TOP: l.light_linking.receiver_collection = q
exec(compile(W[W.index("cam = bpy.data.objects.new('cam'"):], 'wow.py', 'exec'), G)
