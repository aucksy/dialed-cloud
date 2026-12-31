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


def after(n):
    if name == 'desk':                                                                   # boom, on each full second (the numbers for the real face: DESK-BEAT.txt)
        x = n.t - math.floor(n.t + 1e-6); g = lambda up, end: math.sin(math.pi / 2 * x / up) if x < up else (lambda u: (1 - u) ** 2 * (1 + 2 * u))(min(1., (x - up) / (end - up)))
        for i, v in enumerate((-46 + 92 * 28 / 120, -46 + 92 * .643)): X, Y = VU[i]; move(f'needle{i}', a=v + 14. * g(.07, .60), about=(X, Y - 30))      # from the true value 14 degrees up, never more
        for i, m in enumerate(LEDS): u = min(1., max(0., 12. * g(.10, .55) - i)); shine(m, max(.03 if n.s < i * 5 else .08, (.3,.4,.5,.6,.75,.3,.4,.5,.6,.75,.4,.55)[i] * u))                        # the row of small lamps is the level of the bass


sys.argv = sys.argv[:sys.argv.index('--') + 1] + _a[:5] + ['s']
exec(compile(src, 'info.py', 'exec'), globals())
