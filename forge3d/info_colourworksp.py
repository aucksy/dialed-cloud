"""COLOUR WORKS, taken apart for the watch: info_colourworks2.py as it is, without words. `floor0..2` = all that stands still, with the shade of the wheels on it. What turns: big0..4 and centre = only the toothed steel rings (their light stands still: the face turns them back by whole teeth),
pins = the rivets of one rim, spokes and gold = under eight places of the lamp, nd0..4 = the coloured pointers (they point to 12), hands."""
_s = open(os.path.join(HERE, 'info_colourworks2.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("((.80, .81, .83), (.20, .21, .24), '#0c1017', STEEL), ((.93, .76, .66), (.40, .33, .31)", "((.40, .60, .82), (.20, .23, .28), '#0c1017', STEEL), ((.93, .68, .57), (.40, .31, .29)")
_r("    put('WED 17', 0, -186, 19.5, ink, -4.3, 'din', thick=.5, bevel=.1, gap=.03)\n", "")
_r("; plate('spokes', [disc(RC - 6.2, n=240)]", "; part('spokes'); plate('spokes', [disc(RC - 6.2, n=240)]"); _r("; lathe('groove'", "; part('centre'); lathe('groove'"); _r("; lathe('boss'", "; part('boss'); lathe('boss'")
_r("; lathe('rim', [(RB - 4.6", "; part('base'); lathe('rim', [(RB - 4.6"); _r("        for j in range(12): p = at", "        part(f'pins{i}')\n        for j in range(12): p = at")
_r("        part(f'dial{i}'); lathe", "        part('base'); lathe")
a, b = _s.index("        sign(s, x, y + 20"), _s.index("        part(f'nd{i}')"); _s = _s[:a] + _s[b:]
_r("x, y, -135 + 270 * v)]", "x, y, 0)]")
_s = _s[:_s.index('\ndef pose(n)')]
exec(compile(_s, 'info_colourworks2.py', 'exec'), globals())


def pose(n):
    glint(n, 980., 1330.)                                                            # the two bright strips stand far out; left in the middle they make all metal white
    for i in range(5): x, y = at(72 * i, HUB)[:2]; move(f'nd{i}', 0, x=-x, y=-y)


_3 = (0, -1, 1)
APART = dict(base=dict(clear=False),
             layers=dict(floor=dict(parts=('base',), clear=False, also=True, w=_3, lean=False, cast=('big*', 'centre', 'spokes', 'gold', 'boss')), boss=dict(parts=('boss',), w=_3, lean=False), centre=dict(parts=('centre',), w=_3, lean=False),
                         **{f'big{i}': dict(parts=(f'big{i}',), w=_3, lean=False) for i in range(5)}, **{f'pins{i}': dict(parts=(f'pins{i}',), w=_3 if i == 0 else (0,), lean=False) for i in range(5)}, **{f'nd{i}': dict(parts=(f'nd{i}',)) for i in range(5)}, hub=dict(parts=('hub',), w=_3, lean=False)),
             turn=dict(gold=8, spokes=8, hour=8, min=8, sec=4))
