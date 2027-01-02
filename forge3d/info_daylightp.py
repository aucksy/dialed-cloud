"""DAYLIGHT, taken apart for the watch: info_daylight.py as it is, but the patch of sun is not drawn into it (the watch slides it over everything).
look 0..3 = the whole dial in the sun | 10..13 = the same, the sun hidden (what the shade makes of it) | 20..23 = without the wall before the window: for the parts that turn under the lamp"""
SUNLESS, OPEN = look // 10 == 1, look // 10 == 2; look %= 10
_s = open(os.path.join(HERE, 'info_daylight.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("part('base'); plate('floor',", "part('floor'); plate('floor',")
_r("    plate('plate', [disc(206, n=480)]", "    part('base'); plate('plate', [disc(206, n=480)]")
_r("part('base'); arm = roundpoly", "part('cock'); arm = roundpoly")
_r("    for x, y, a in ((-76, 158, 50)", "    part('base')\n    for x, y, a in ((-76, 158, 50)")
_s = _s.replace("-135 + 270 * v", "0")
_r("((.55, .57, .61), (.12, .125, .14), (.86, .88, .92), '#eef0f4', '#14161b')", "((.13, .14, .165), (.10, .105, .12), (.90, .92, .96), '#f4f1e8', '#101217')")        # graphite plate: the silver hands stand clear on it
_r("disc(6.2, 0, -46, 48), disc(3.4, 0, -46, 48)", "disc(6.4, 0, -46, 64), disc(4.4, 0, -46, 64)")        # an open ring: never a second red stone
_r("lathe('scap'", "part('scap'); lathe('scap'")
_r("window_light([PL(.0, 1.5)], 300., 315., 42.); sun(315, 42, 5.4, (1, .85, .62), .35)", "OPEN or window_light([PL(0. if SUNLESS else -.45, 1.5)], 300., 315., 42.); sun(315, 42, 0. if SUNLESS else 5.4, (1, .85, .62), .35)")
exec(compile(_s, 'info_daylight.py', 'exec'), globals())
_text, _sign = text, sign


def text(*a, **k): old = TAG; part('word'); r = _text(*a, **k); part(old); return r
def sign(*a, **k): old = TAG; part('word'); r = _sign(*a, **k); part(old); return r
def pose(n):
    for p in ('hour', 'min', 'sec'): move(p, 0.)


APART = dict(live=('word',), base=dict(clear=True, w=(0, -1, 1), lean=False, behind=('floor',)),
             layers=dict(floor=dict(parts=('floor', 'base'), also=True, clear=False, box=(-160, -178, 28, 10)), cock=dict(parts=('cock',), behind=('base',)), hair=dict(parts=('hair',)), needles=dict(parts=('n_steps', 'n_battery'))),
             turn=dict(hour=8, min=8, hub=1, sec=1, scap=1, esc=4, bal=8, n_heart=8))
