"""wow_logo4.py: the logo "Many Faces" (his pick of 31 December 2026), better versions and variations.   blender -b -P wow_logo4.py -- <scene> <look> <any folder> out.png pixels samples
Shapes from marks4.json (marks4.py), tools from wow_logo3.py. Look 1 = another ground or other colours."""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T3 = open(os.path.join(D, 'wow_logo3.py'), encoding='utf8').read(); G = globals()
exec(compile(T3[:T3.index('def ten():')].replace("'marks3.json'", "'marks4.json'").replace('DX = dict(case=-8, new=-8, cut=-8, strap=-6, chrono=-10, bezel=-8)', 'DX = dict(nest=-8)'), 'wow_logo3.py', 'exec'), G)
DARK = DARK + ('sun', 'front', 'blue', 'green', 'red'); LOOK = int(look); ALT = LOOK % 2
FIVE = (225, 247.5, 270, 292.5, 315); TIGHT = (235, 252.5, 270, 287.5, 305)
WEAVE = T3[T3.index('def cloth('):T3.index('def strap():')]


def sun(n, c, x, y=0., rough=.27): return brushed(n, c, rough, x, y, .86, 1.)
def black(x, y=0.): return sun('front', (.017, .016, .017), x, y, .30)
def ink(): return mat('ink', '#0a0a0c', .2, .3, Coat_Weight=1., Coat_Roughness=.04)
def body(x, y, z, R, m, e, w=6.): rim('rim', R - w, R, z - 3 if z else 0, z + 13, e, 3, x, y); dial('dial', R - w + 1, z + 9, m, x, y)


def beads_(x, y, z, R, A, r, d, m):
    for a in A: u, v = marks.at(a, R - d); lathe('dot', [(1e-3, z + 3.5)] + [(r * q, z + 3.5 * math.sqrt(1 - q ** 2.4)) for q in np.linspace(.05, 1, 24)] + [(r, z - 1)], m, 96, 40, (x + u, y + v))


def bars_(x, y, z, R, A, w, l, d, m, h=2.):
    for a in A: facet('bar', a, [(R - d - l, w), (R - d, w)], z, h, m, x, y, side=1.3)


def front(x, y, z, R, e, hm, k=1.15, w=10.5, l=22., d=11.5, cx=None, cr=None, cz=6, hub_=None):
    """what the first watch wears: four marks, the two hands, the crown"""
    q = z + 9; bars_(x, y, q, R - 4, (0, 90, 180, 270), w, l, d - 4, hm, 1.2); facet('hour', HR, bat(.54 * R, .107 * R * k, .214 * R * k, -1), q + 4, 4, hm, x, y); facet('minute', MN, bat(.80 * R, .098 * R * k, .188 * R * k, -1), q + 8, 4, hm, x, y); hub(q + 11, .107 * R * k, hub_ or hm, 0, None, x, y); s = R / 112; knob('crown', (x if cx is None else cx) + (R if cr is None else cr) + 4, 18.5 * s, 23 * s, e, z + cz, 28, y0=y)


_knob = knob
def knob(n, x, w, r, m, z=6., teeth=30, stem=8., rs=11., a=90., dep=1.7, y0=0.):
    had = set(bpy.data.objects); _knob(n, x, w, r, m, z, teeth, stem, rs, a, dep)
    for o in set(bpy.data.objects) - had: o.location.y += y0 * U


# black and gold as in the app (Room.kt: #09090A and #D8BC7A); looks 2 .. 5
GOLDA, BRONZE, PALE = (.92, .69, .29), (.33, .185, .052), (.97, .84, .55)
def edge(): return gold('edge', .11) if LOOK < 2 else gold('edge', .11, GOLDA)
def g_(c, x, y=0., rough=.3): return brushed('gold', c, rough, x, y)
def deep(): return mat('ink', '#050506', .55, 0., Specular_IOR_Level=.12)          # black hands on gold: no mirror, or they look grey
def bg(old): return ground(old if LOOK < 2 else '#09090a', .36, .8, .09)


def trio(B, M, F):
    """the three dials (back, middle, front) and what lies on them: bars, beads, hands"""
    k = onyx('ink'); e = edge()
    if LOOK < 2: return brushed('gold', rough=.3, x=B[0], y=B[1]), ivory(), black(*F), k, k, e
    if LOOK == 2: return g_(BRONZE, *B), g_(GOLDA, *M), black(*F), gold('pale', .15, GOLDA), k, e            # two golds behind black
    if LOOK == 3: return g_(GOLDA, *B), sun('night', (.017, .016, .017), *M), g_(GOLDA, *F), deep(), e, deep()         # gold, black, gold in front
    return g_(GOLDA, *B), sun('night', (.017, .016, .017), *M), black(*F), k, e, e                             # gold, black, black


def close():
    """the loved one, larger and closer, with stronger hands"""
    e = edge(); R, q, x = 134., 40., 36.; b, m, f, kb, kd, hm = trio((x - 2 * q, 0), (x - q, 0), (x, 0))
    body(x - 2 * q, 0, 0, R, b, e); body(x - q, 0, 15, R, m, e); body(x, 0, 30, R, f, e)
    beads_(x - q, 0, 24.5, R, TIGHT, 7, 18, kd); bars_(x - 2 * q, 0, 9, R, TIGHT, 8.5, 19, 11, kb); front(x, 0, 30, R, e, hm); floor(bg(('#5c0b14', '#0b0b0d')[ALT])); table(1.2)


def stairs():
    """the faces step down from the upper left: the sign is as high as it is wide"""
    e = edge(); R, q, x, y = 122., 38., 38., -38.; A = (270, 292.5, 315, 337.5, 360); b, m, f, kb, kd, hm = trio((x - 2 * q, y + 2 * q), (x - q, y + q), (x, y))
    body(x - 2 * q, y + 2 * q, 0, R, b, e); body(x - q, y + q, 15, R, m, e); body(x, y, 30, R, f, e)
    beads_(x - q, y + q, 24.5, R, A, 7, 20, kd); bars_(x - 2 * q, y + 2 * q, 9, R, A, 8.5, 20, 12, kb); front(x, y, 30, R, e, hm); floor(bg(('#06352b', '#5c0b14')[ALT])); table(1.2)


def nest():
    """one watch; inside it lies the next one, and inside that one more"""
    e = edge(); X = (0., 24., 48.); R = (154., 126., 98.); b, m, f, kb, kd, hm = trio((X[0], 0), (X[1], 0), (X[2], 0))
    body(X[0], 0, 0, R[0], b, e, 8); body(X[1], 0, 13, R[1], m, e); body(X[2], 0, 26, R[2], f, e)
    beads_(X[1], 0, 22.5, R[1], FIVE, 7, 25, kd); bars_(X[0], 0, 9, R[0], FIVE, 9.5, 23, 14, kb); front(X[2], 0, 26, R[2], e, hm, 1.2, 9.5, 18, 10.5, cx=0., cr=154., cz=-14); floor(bg(('#0a1838', '#070708')[ALT])); table(1.2)


def straps():
    """three whole watches with straps of striped cloth, side by side as in a box"""
    e = gold('edge', .11); k = onyx('ink'); R, q, x = 104., 54., 44.; s = P('strap'); C = (('#d8b189', '#120d0b', '#8f6442'), ('#efe6d2', '#7d1420', '#cdbf9f'), ('#23345c', '#d9b679', '#16223f'))
    for i, (c0, c1, weft) in ((2, C[2]), (1, C[1]), (0, C[0])):
        exec(compile(WEAVE.replace("'#8f6442'", repr(weft)), 'cloth', 'exec'), G); z = 40 - 20 * i; cloth(f'strap{i}', [[(u + x - q * i, v) for u, v in r] for r in s], z, c0, c1)
        body(x - q * i, 0, z + 4, R, (black(x), ivory(), brushed('gold', rough=.3, x=x - 2 * q))[i], e)
    beads_(x - q, 0, 33.5, R, FIVE, 6.5, 20, k); bars_(x - 2 * q, 0, 13, R, FIVE, 8.5, 20, 11, k); front(x, 0, 44, R, e, e, 1.2, 9.5, 18, 11); floor(ground(('#5c0b14', '#0b0b0d')[ALT], .36, .8, .09)); table(1.2)


NAVY, BLUE, TEAL, AQUA, SKY = (.007, .024, .10), (.012, .070, .26), (.008, .135, .165), (.22, .47, .47), (.23, .42, .62)
RED, WINE, ORANGE, SAND = (.30, .012, .022), (.115, .010, .050), (.62, .125, .020), (.86, .56, .30)
# never blue + red + green + gold together (Google), never orange + white + green (a flag)


def colour(n, c, x, y=0.): return ivory() if not c else brushed('gold', rough=.3, x=x, y=y) if n == 'gold' else sun(n, c, x, y)


def four():
    """four faces in the colours of the sea, close like a paint fan"""
    e = gold('edge', .11); R, q, x = 128., 30., 42.; L = [[('ivory', None), ('sun', AQUA), ('sun', TEAL), ('blue', NAVY)], [('blue', NAVY), ('ivory', None), ('sun', ORANGE), ('red', WINE)]][ALT]
    for i, (n, c) in enumerate(L): p = x - q * (3 - i); body(p, 0, i * 13, R, colour(n, c, p), e, 5)
    front(x, 0, 39, R, e, e, hub_=e); floor(ground('#e9dfcc', .5, .3, .15, .002, 50)); day(1.12, 11.5, 36, fill=.8)


def steps():
    """from day to night: the colours of the sky step down like stairs"""
    e = edge(); R, q, x, y = 116., 30., 45., -45.; L = [[('gold', FINE), ('sun', ORANGE), ('red', WINE), ('blue', NAVY)], [('ivory', None), ('sun', SKY), ('blue', BLUE), ('blue', NAVY)]][ALT]
    if LOOK > 1: L = [('p', PALE), ('g', GOLDA), ('b', BRONZE), ('k', None)] if LOOK == 2 else [('k', None), ('b', BRONZE), ('g', GOLDA), ('p', PALE)]
    for i, (n, c) in enumerate(L): p, o = x - q * (3 - i), y + q * (3 - i); body(p, o, i * 13, R, colour(n, c, p, o) if LOOK < 2 else g_(c, p, o) if c else black(p, o), e, 5)
    front(x, y, 39, R, e, e if LOOK != 3 else deep()); floor(bg('#0b0b0d')); table(1.45)


exec(compile(T3[T3.index('globals()[name]();'):], 'wow_logo3.py', 'exec'), G)
