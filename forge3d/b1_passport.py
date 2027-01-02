"""b1_passport.py: the printed parts of Passport for the watch -> forge/art/passport/ink/*.webp + art.json. Run after info_take.py passport.
All from the drawing file info_passport_prep.py: the outline of each stamp, the big frame with its two lines, the ten figures and the two dots, each as a worn mask (white, the face gives the ink), and the bird of foil at 12 positions of the wrist."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from info_b5_draw import *
O = os.path.join(os.path.dirname(HERE), 'forge', 'art', 'passport', 'ink'); os.makedirs(O, exist_ok=True)
src = open(os.path.join(HERE, 'info_passport_prep.py'), encoding='utf8').read(); look, out, Q, N = 0, '', 4, 1920; art = {}
stamps_, holo_ = src[src.index('# ---------- stamps'):src.index("stamp('green'")], src[src.index('# ---------- the hologram'):src.index('way = lambda')]; big_ = src[src.index('def big('):src.index("for t, a, n in")]
exec(stamps_); exec(holo_)


def put(name, a, q=82):
    """a mask or a picture of 4 (or 2) points a unit, its middle = the middle of the dial"""
    k = a.shape[0] / 480; im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'L' if a.ndim == 2 else 'RGBA').resize((480, 480), Image.LANCZOS)
    if a.ndim == 2: im = Image.merge('RGBA', [Image.new('L', im.size, 255)] * 3 + [im])
    b = im.getchannel('A').point(lambda v: 255 if v > 3 else 0).getbbox(); w, h = b[2] - b[0], b[3] - b[1]; im = im.crop(b); half = name[:4] == 'bird'
    if half: im = im.resize((w // 2, h // 2), Image.LANCZOS)
    im.save(os.path.join(O, name + '.webp'), quality=q, alpha_quality=70 if half else 85, method=6); art[name] = [b[0] - 240, b[1] - 240, w, h, 'webp']


def ink_(m, seed):
    """a mask of the big stamp with the life of its ink: the fibres of the paper stand up in it, and the colours of the page shine through where the ink is thin. The face gives it the ink divided by BASE"""
    g = .7 * cloud(m.shape, 9, seed, n=3) + .9 * fibres(N, seed, 1500) - .9 * fibres(N, seed + 1, 1500); gy, gx = np.gradient(blur(g, 1.4)); rel = np.clip((gx + gy) * 2.2, -.4, .4); t = np.clip(cloud(m.shape, 120, seed + 2, n=3) - .1, 0, 1)[..., None]; u = np.clip(cloud(m.shape, 150, seed + 3, n=3), 0, 1)[..., None]
    c = np.array((.45, .50, .55)) * (1 + .7 * rel[..., None]) + t * (.20, .07, .02) + u * (.03, .10, .05); return np.dstack([np.clip(c, 0, 1), m * (.97 - np.clip(.27 * t + .08 * u, 0, .24)[..., 0])])


what = sys.argv[1:] or ['stamps', 'big', 'bird']
if 'stamps' in what:
    T_, S_ = Ink.text, Ink.sign; Ink.text = Ink.sign = lambda *a, **k: 0
    for name, x, y, a, seed, fn in (('steps', -122, 124, -9, 11, steps), ('heart', 116, 127, 8, 12, heart), ('temp', 0, 156, 3, 13, weather), ('rain', -114, -124, 7, 14, rain), ('date', 0, -160, -6, 15, date), ('battery', 117, -122, -8, 16, battery)):
        I = Ink(Q, 150, 150); fn(I); m = np.zeros((N, N), np.float32); s = I.out(a); k = s.shape[0]; X0, Y0 = int((x + 240) * Q - k / 2), int((240 - y) * Q - k / 2); m[Y0:Y0 + k, X0:X0 + k] = s; put('st_' + name, worn(m, seed))
    Ink.text, Ink.sign = T_, S_
if 'big' in what:
    exec(big_.replace("I.text(t, 0, 0, 156, F, gap=1.5, wide=1.03, fat=.6)", "I.text(t, 0, 0, 156, F, gap=1.5, wide=1.03, fat=.6) if t else 0")); put('frame', ink_(big('', 0, 40), 90))
    P = ImageFont.truetype(font(F, 1000).path, 1000) if hasattr(font(F, 1000), 'path') else font(F, 1000); L = [P.getlength(c) for c in '10:08']; print('widths', L, 'kern', P.getlength('10:08') - sum(L))
    for i, c in enumerate('0123456789:'): I = Ink(Q); I.text(c, 0, 0, 156, F, wide=1.03, fat=.6); put(f'fig{i}', ink_(np.clip(worn(I.out(), 40 + i, .25) * 1.18, 0, .985), 60 + 4 * i))
if 'bird' in what:
    got = {}; save = lambda a, f: got.__setitem__('a', a)
    for i in range(12): w = -1 + 2 * i / 11; holo('x', 0, w); put(f'bird{i}', got['a'], 62)
J = os.path.join(O, 'art.json'); old = json.load(open(J))['art'] if os.path.exists(J) else {}; json.dump(dict(name='passport', look='ink', art={**old, **art}), open(J, 'w')); print({k: os.path.getsize(os.path.join(O, k + '.webp')) // 1024 for k in art})
