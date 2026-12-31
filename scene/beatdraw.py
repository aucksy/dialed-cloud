"""beatdraw.py: draws one face of "Sound on" at the moments of ads/beat.py.   blender -b -P scene/beatdraw.py -- <face> 0 <pixels> <samples> <out folder> <list.json>
It is the photographer of info.py (same light, same camera, wrist still), with the moments of a list: [[name, clock t, edition], ...]. The scene files are copies; what is different for the film stands here."""
import json, math, os, sys
_a = sys.argv[sys.argv.index('--') + 1:]; LIST = json.load(open(_a[5])); HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'info.py'), encoding='utf8').read()
a, b = src.index("    for q in SHOTS:\n"), src.index("    os.makedirs(out, exist_ok=True)\n")
src = src[:a] + "    todo = [(n, Now(t, 0., -1000)) for n, t, v in LIST]\n" + src[b:]
src = src.replace("build(); TAG = ''", "before(); build(); TAG = ''").replace("        pose(n); s = far", "        n.name = f; pose(n); after(n); s = far").replace("f'{name}.{look}.{f}.png'", "f'{name}-{f}.png'")
assert 'after(n)' in src and 'before()' in src


def before():
    """small changes of the scene for this film"""
    g = globals()
    if name in ('passport', 'paper'): g['when'] = lambda n: 's' if name == 'passport' else f'{round(n.t * 15) / 15:.3f}'      # the living picture of the paper: 15 a second
    if name == 'desk':                                                                   # the heart beats once a second: 60
        old = g['text']; g['text'] = lambda t, *q, **k: old('60' if t == '68' else t, *q, **k)


def after(n):
    if name == 'desk':                                                                   # boom: both needles jump on the full second and fall back; at the new minute as the face does it
        x = n.t - math.floor(n.t + 1e-6); j = min(1., (x + .02) / .05) * math.exp(-max(0., x - .05) / .19); A = 46
        for i, (v, k) in enumerate(((-A + 2 * A * 20 / 120, 74.), (-A + 2 * A * .643, 36.))): X, Y = VU[i]; move(f'needle{i}', a=min(48., v + k * j), about=(X, Y - 30))
        for i, m in enumerate(LEDS):                                                     # the row of small lamps is the level of the bass: up with the boom, then it falls back
            u = min(1., max(0., 12.6 * j - i)); shine(m, max(.12 if n.s < i * 5 else 1.5, 5.5 * u))


sys.argv = sys.argv[:sys.argv.index('--') + 1] + _a[:5] + ['s']
exec(compile(src, 'info.py', 'exec'), globals())
