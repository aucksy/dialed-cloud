"""CARGO, taken apart for the watch: info_cargo2.py as it is, but the roofs carry no words, and each stroke of a figure is a part of its own, at the middle of a figure (x = 0). No thing throws a shadow here: cargo_art.py and the face make all shadows, so they can walk with the sun.
s_* = roofs under three suns, seen from straight above; w_* = the same seen from the left and the right (their walls). t = 100: without the sun (how dark the shade is)."""
_s = open(os.path.join(HERE, 'info_cargo2.py'), encoding='utf8').read()
def _r(a, b):
    global _s; assert _s.count(a) == 1, a; _s = _s.replace(a, b)
_r("SWING, GLOW, EXP = 12., 56.,", "SWING, GLOW, EXP = 12., 40.,")
_r("    yard = matte('yard'", "    part('court'); yard = matte('yard'")
_r("    for x in range(-160, 161, 40): lathe('bollard'", "    part('small')\n    for x in range(-160, 161, 40): lathe('bollard'")
_r("    for x in range(-180, 181, 24): plate('fender'", "    part('court')\n    for x in range(-180, 181, 24): plate('fender'")
_r("'#d8432b'", "'#a5271c'"); _r("'#d9803a'", "'#74253a'")      # looks 1 and 2: strong dark words on the pale roofs
a, b = _s.index("    x = DX['a']; b = (SW"), _s.index("    # the numbers"); _s = _s[:a] + """    b = (SW - .9) / 2
    for q in SEGS: part('s_' + q); seg(q, 0., co)
    for q, i, j in (('tl', -1, 1), ('tr', 1, 1), ('bl', -1, -1), ('br', 1, -1)): part('s_' + q); [box(i * 29, CY + j * (H - SW) / 2 + k * (b + .9) / 2, 26., b, 0, HI, co[(k + 1) // 2], False, deep=CALM) for k in (-1, 1)]
    part('s_flag'); [box(-11 - 1.6, CY + (H - SW) / 2 + k * (b + .9) / 2, 19.6, b, 0, HI, co[(k + 1) // 2], False, deep=CALM) for k in (-1, 1)]; part('s_dot')
    for s in (-1, 1): [box(k * 6.1, CY + s * 24, 22, 11.4, 0, HI, co[(k + 1) // 2], True, deep=CALM) for k in (-1, 1)]
    part('load'); seg('ll', 0., co); part('rows')
""" + _s[b:]
_r("; plate('fact', [[(p[0] + x, p[1] + y) for p in q] for q in fact(s, t, 19.4, FONT, 26, 7.)], HI + 1.05, .32, inkW if c == 'P' else inkP, .06, 1)", "")
_r("; plate('date', figure('WED 17', -22, y, 19.4, FONT), HI - 3.35, .32, inkP, .06, 1)", "")
_r("((-196, 60, 40, 'C'), (206, 24, 200, 'P'), (211, 29, 230, 'C'), (-60, QUAY + 11, 100, 'W')): person", "((-60, QUAY + 11, 100, 'W'), (-196, 60, 40, 'C'), (206, 24, 200, 'P'), (211, 29, 230, 'C')): part('small' if y < 0 else 'folk'); person")
_r("part('mast'); plate('foot', [rr(19, 19, 1.6, MX, MY)], 0, 2.4, P['W'], .7);", "part('small'); plate('foot', [rr(19, 19, 1.6, MX, MY)], 0, 2.4, P['W'], .7); part('mast');")
_s = _s[:_s.index('\ndef pose(n)')]
exec(compile(_s, 'info_cargo2.py', 'exec'), globals())


def pose(n):
    for o in col.objects:
        if o.type == 'LIGHT': o.hide_render = n.t >= 99
    for o in of('court'): o.hide_render = n.t in (50., 200.)                          # the water without the shadow of the quay: the face makes it
    move('arm', 0, x=-MX, y=-120 - MY); move('trolley', -AIM, about=(MX, MY), x=-MX, y=-MY - REACH)
    move('hook', 0, x=-(DX['d'] - (W - SW) / 2), y=-(CY - H / 4), z=LIFT + HI + .5); move('load', 0, x=(W - SW) / 2, y=-(CY - H / 4 - .225), z=LIFT)


# tl .. br = the corners of a figure that has no upright there
ST = [*SEGS, 'flag', 'dot', 'tl', 'tr', 'bl', 'br']; _3 = (0, -1, 1)
APART = dict(live=('ropes',), base=dict(clear=True),
             layers=dict(sea=dict(parts=('sea',), clear=False, wide=1.1, box=(-256, -256, 256, -100), t=50.), seax=dict(parts=('sea',), also=True, clear=False, wide=1.1, box=(-256, -256, 256, -100), t=200.), courtx=dict(parts=('court',), also=True, t=100.),
                         small=dict(parts=('small',)), folk=dict(parts=('folk',)), mast=dict(parts=('mast',)), rows=dict(parts=('rows',), w=_3, lean=False), rowsl=dict(parts=('rows',), w=(-1, 1)), rowsx=dict(parts=('rows',), t=100.),
                         truck=dict(parts=('truck',), w=_3, lean=False), truckl=dict(parts=('truck',), w=(-1, 1)), ship=dict(parts=('ship',), w=(-1, -.5, 0, .5, 1)),
                         **{f's_{q}': dict(parts=(f's_{q}',), w=_3, lean=False) for q in ST}, **{f'w_{q}': dict(parts=(f's_{q}',), w=(-1, 1)) for q in ST}, x_ul=dict(parts=('s_ul',), t=100.)),
             turn=dict(arm=8, hook=8, trolley=4, load=8))
