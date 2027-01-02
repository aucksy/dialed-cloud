"""WIND ROSE: the compass of a fine old yacht from above. In a brass bowl with clear liquid floats a round card of cream enamel with a wind rose in relief: gold, coral, pale blue. Round it stand eight facts. The bowl hangs in a ring; the card stays level, comes too late, swings past its place and settles; the net of light moves over it."""
exec(open(os.path.join(HERE, 'info_b10_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 7., 40., .0, .0
INK, HANDC, CORAL, BLUE, PALE, DEEP = [('#10244a', '#0c1c3e', '#ee6a4c', '#86b9d0', '#fbf6ea', '#0a1a30'), ('#3b1230', '#2f0e28', '#d8a13a', '#b48fb0', '#fdf8f8', '#1c0a1a'), ('#e9d9b0', '#0a1830', '#e0684a', '#3f6fa8', '#1b3560', '#050c18'), ('#123a34', '#0e2f2b', '#e58a3a', '#8cc0a4', '#fbfaf0', '#08201c')][look]
CZ = -16.      # the card floats here
FACTS = [(None, 'WED 17', 0, 166, 36), ('sun', '21°', 45, 168, 41), ('battery', '78%', 90, 168, 34), ('heart', '68', 135, 168, 41), ('steps', '6,432', 180, 166, 39), ('mail', '2', 225, 168, 41), ('drop', '10%', 270, 168, 34), ('event', '12:30', 315, 174, 32)]
SW, CM, WATCH = [], [], 'At12' in globals()      # WATCH: info_parts.py takes the scene apart, so the card lies still and the net of light is a picture of its own
APART = dict(live=('facts', 'floor'), base=dict(clear=True, w=(0, -1, 1), lean=False), layers=dict(card=dict(parts=('card',), w=(0, -1, 1), lean=False), bubble=dict(parts=('bubble',), behind=('card',))), turn=dict(hour=4, min=4, sec=4))


def point(n, a, L, w, r0, h, ma, mb, z):
    """one point of the rose: two sides that meet in a sharp ridge, one light, one dark"""
    e = lambda x, y, z_: (*(np.array(at(a, y)[:2]) + np.array(at(a + 90, x)[:2])), z + z_); T, C, l, r = e(0, L, .4), e(0, 0, h), e(-w, r0, .5), e(w, r0, .5); lo = [e(0, L, -5), e(-w, r0, -5), e(w, r0, -5)]
    mesh(n, [C, l, T, lo[0], lo[1]], [(0, 2, 1), (1, 2, 3), (1, 3, 4)], ma, 1); mesh(n, [C, r, T, lo[0], lo[2]], [(0, 1, 2), (2, 1, 4), (2, 4, 3)], mb, 1)


def netlight(m, tint, k=.85):
    """the net of light on the stuff m, and one ring that runs out with the new minute"""
    a, b = tiles(m, 'net1.png', 430, 'n1'), tiles(m, 'net2.png', 370, 'n2'); s = math_(m, 'ADD', a, b); s = math_(m, 'MULTIPLY', s, k, 'net'); c, l = node(m, 'TexCoord'), node(m, 'VectorMath', operation='LENGTH'); link(m, c.outputs['Object'], l.inputs[0]); v = node(m, 'MapRange', interpolation_type='SMOOTHSTEP'); v.inputs['From Min'].default_value, v.inputs['From Max'].default_value = 1.25, 1.95; link(m, l.outputs['Value'], v.inputs[0]); s = math_(m, 'MULTIPLY', s, v.outputs[0]); s = math_(m, 'ADD', s, .07); d = math_(m, 'SUBTRACT', l.outputs['Value'], 0., 'ringr'); d = math_(m, 'DIVIDE', d, .10); d = math_(m, 'MULTIPLY', d, d); e = math_(m, 'EXPONENT', math_(m, 'MULTIPLY', d, -1.)); e = math_(m, 'MULTIPLY', e, 0., 'ringk'); s = math_(m, 'ADD', s, e); psh(m).inputs['Emission Color'].default_value = hexc(tint); link(m, s, psh(m).inputs['Emission Strength']); CM.append(m); return m


def build():
    global SW, SW2; SW = swim(5.5, .82, .28); SW2 = swim(1., .62, .26)
    brass = metal('brass', (1., .69, .27), .11); brush = brushed('brushed', (.90, .62, .27), .24, True, .22); dark = matte('dark', DEEP, .35); deep = gloss('deep', DEEP, .05); goldc = metal('gold', (1., .72, .32), .19)
    # the ring that holds all, with two pivots
    lathe('ring', [(228.5, -40)] + [(234.4 - 5.9 * math.cos(t), 6.5 * math.sin(t)) for t in np.linspace(0, math.pi, 20)] + [(240.3, -20)], brass, 360, 25); lathe('gap', [(232, -48), (209, -48)], dark, 180); part('floor'); lathe('gap', [(209, -48), (0, -48)], dark, 180); part('')
    for a in (90, 270): plate('ear', [shift(rr(17, 20, 5), *at(a, 223)[:2], a)], -4, 9.5, brush, 1.6, 4); tube('pin', [at(a, 214, 1.5), at(a, 236, 1.5)], 3.4, brass, 24)
    # the bowl
    part('bowl'); lathe('rim', [(208.5, -34), (208.5, 5), (209, 8), (210.4, 9.4), (212, 9.2), (212.8, 7.6), (213, 5.4)] + [(219.2 - 6.2 * math.cos(t), 5.4 + 5.6 * math.sin(t)) for t in np.linspace(0, math.pi * .97, 18)] + [(225.6, 0), (225.6, -34)], brass, 360, 25); lathe('wall', [(208.4, 4), (208.6, -42)], deep, 360, 20); part('floor'); lathe('wall', [(208.6, -42), (0, -46)], deep, 360, 20); part('bowl')
    for i in range(8): a = 22.5 + i * 45; lathe('screw', [(3.3, 7.6), (3.3, 11.2), (2.7, 11.9), (0, 11.9)], brush, 48, 25, at(a, 218.2)[:2]); plate('slot', [shift(rr(5.0, .9, .1), *at(a, 218.2)[:2], i * 37)], 11.5, .5, dark, .05)
    plate('glass', [disc(209, n=200)], 10.6, .5, pane('glass', '#ffffff', .30), .05).visible_shadow = False
    for o in of('bowl'): o.visible_shadow = False
    # the card
    part('card'); card = mat('card', '#f3ead6', .42, 0., Coat_Weight=.22 if look == 2 else .6, Coat_Roughness=.08); picture(card, 'card.png'); netlight(card, '#2f6cc0' if look == 2 else '#fff0cf', .10); lathe('card', [(0, CZ), (206.2, CZ), (207.2, CZ - .8), (207.2, CZ - 3)], card, 360, 40); lathe('edge', [(205.2, CZ - .3), (205.6, CZ + 1.4), (207.4, CZ + 1.4), (207.9, CZ), (207.9, CZ - 4)], brass, 360, 25)
    ink = mat('ink', INK, .8, 0., Specular_IOR_Level=0.); coral = matte('coral', CORAL, .5); sea = matte('sea', '#a9cdd9', .5); nvy = matte('nvy', '#1b3566', .5); pale = matte('pale', '#e9d3a0', .5); palegold = metal('palegold', (1., .84, .56), .30); psh(palegold).inputs['Emission Color'].default_value = hexc('#e8c47e'); psh(palegold).inputs['Emission Strength'].default_value = .18; navy = gloss('navy', INK, .06)
    # the small darts between the fields, then the great rose: from the middle out to the numbers
    for i in range(8): point('dart', 22.5 + i * 45, 196, 4.6, 150, 2.4, palegold, sea, CZ)
    for i in range(8): point('ray', 22.5 + i * 45, 111, 9., 46, 2., palegold, pale, CZ + .2)
    lathe('track', [(121.5, CZ - 1), (121.5, CZ + 1.2), (122.1, CZ + 1.8), (129.9, CZ + 1.8), (130.5, CZ + 1.2), (130.5, CZ - 1)], navy, 360, 25)
    for r in (121.2, 130.8): lathe('wire', [(r - .7, CZ), (r - .7, CZ + 1.8), (r, CZ + 2.5), (r + .7, CZ + 1.8), (r + .7, CZ)], brass, 360, 0)
    crm = matte('cream', '#fff6e2', .5)
    for i in range(60):
        a = i * 6
        if i % 5: plate('m', [shift(rr(1.8, 5.2, .4), *at(a, 126)[:2], a)], CZ + 1.5, .8, crm, .1)
        elif i % 15: plate('h', [shift(rr(6.4, 18, 1.2), *at(a, 118.5)[:2], a)], CZ + 1.2, 3., navy, .8, 3)
    for a in (45, 135, 225, 315): point('p2', a, 119, 19, 40, 4.4, sea, pale, CZ + .6)
    for a in (0, 90, 180, 270): point('p1', a, {0: 137, 180: 130.5}.get(a, 134), 23, 33, 6.4, nvy, coral, CZ + 4.6)
    part('facts')
    for s, t, a, r, size in FACTS:
        x, y = at(a, r)[:2]
        if s is None: plate('num', glyphs(t, x, y + 3, size, 'jost_600'), CZ - .1, .9, ink, .15, 2); continue
        d = 21 if a in (90, 270) else 18.5; plate('num', glyphs(t, x, y - 14, size, 'jost_600'), CZ - .1, .9, ink, .15, 2); plate('sign', [shift(p, x, y + d, 0, 25) for p in SIGNS[s]], CZ - .1, .9, ink, .15, 2)
    enam = gloss('enamel', '#fffdf6', .04); psh(enam).inputs['Emission Color'].default_value = hexc('#fff4e0'); psh(enam).inputs['Emission Strength'].default_value = .16; han = gloss('hand', HANDC, .03)
    for p, L, w, z in (('hour', 88, 25, -3.6), ('min', 126, 20.5, 1.4)):
        part(p); T = lambda L, w, t: roundpoly([(-w * .26, -t), (w * .26, -t), (w * .5, L * .62), (0, L), (-w * .5, L * .62)], [2.5, 2.5, 9, .7, 9], 9); plate('rim', [T(L, w + 10., 31)], z, 2.0, han, .7, 3); plate('body', [T(L - 11, w - .6, 25)], z + 1.6, 2.2, enam, .9, 4); lathe('b', [(13, z), (13, z + (4.5 if p == 'hour' else 4.4)), (12, z + 5.2), (0, z + 5.2)], han, 96) if p == 'min' else None
    part('sec'); q = gloss('needle', '#e2412c', .08); plate('needle', [[(-1.5, -34), (1.5, -34), (1.3, 0), (.55, 127), (-.55, 127), (-1.3, 0)]], 8., 1.3, q, .4); plate('ring', [disc(6.2, 0, -34, 48), disc(3.4, 0, -34, 48)], 7.8, 1.7, q, .5); lathe('cap', [(6.4, 5), (6.4, 9.4), (5.6, 10.2), (0, 10.2)], brass, 96)
    part('bubble'); ball('bubble', (0, 0, 0), 5., pane('air', '#f2fbff', 3.2), (1, 1, .7), seg=40); lathe('glint', [(4.7, -1.5), (5.1, -1.2), (4.7, -.9)], addlight('glint', k=.8, color='#ffffff'), 64, 0)
    part(''); sky(('#141d2c', '#2a1a2a', '#0c1220', '#14261f')[look], ('#e6eef8', '#f0e8f2', '#b8c8e4', '#e8f2ea')[look], .85); sun(316, 46, 3.4, (1, .94, .84), .9)
    lamp(320, 43, (4.6, 4.4), 5., (1, .95, .88), see='shine'); lamp(352, 52, (4.5, 2.2), 1.5, see='shine'); lamp(325, 73, (4.4, 2.6), 1.9, (1, .95, .88), see='shine'); lamp(330, 62, (6, .5), 26., see='shine'); lamp(104, 38, (4.6, 2.4), 1.6, (.86, .93, 1), see='shine'); lamp(205, 32, (6, 1.2), 1.1, (1, .9, .78), see='shine')


def pose(n):
    i = n.i; f = i is not None; w = n.w; q = 2 * math.pi * ((i if f else 20) / 112); calm = 1 - ease((i - 104) / 14) if f else 1.
    a = 0.6 * math.sin(q) + (SW[i] * calm if f else -3.2 * w); s = SW2[i] * calm if f else -.6 * w; x, y = 2.4 * s + .7 * math.sin(q * 2), .8 * math.cos(q) - .6 * abs(s); tip = 1.7 * s + .5 * math.sin(q + 1)
    if WATCH: a = x = y = tip = 0.
    move('bowl', 0, tip=0. if WATCH else 2.4 * w, toward=90)
    st = n.minute if WATCH else n.M * 6. if not f or n.new < 0 else 48 + 6 * ease(n.new / .4) + .6 * spring(n.new - .35, 2.0, 6.)
    H = lambda p, b: move(p, a + b, x, y, 0, tip=0)
    for p in ('card', 'facts'): move(p, a, x, y, 0, tip=tip, toward=90, about=(0, 0, CZ))
    H('hour', n.hour); H('min', st); H('sec', n.second)
    b = 247.5 + 3 * math.sin(q) + (-70 * ease((late(n, .10) + 0) if late(n, .1) > 0 else 0) + 65 * ease(-late(n, .10))); bx, by = at(b, 201)[:2]; move('bubble', b, bx, by, 1.5)
    k = n.new if f else -1; R = max(0, k) * 1.7; amp = .9 * math.exp(-k * 1.5) * ease(k / .1) if k > 0 else 0.
    for m in CM:
        slide(m, 'n1', .22 * w + .055 * math.sin(q) + .30, .05 * math.cos(q) + .1 * w); slide(m, 'n2', -.16 * w + .7 - .06 * math.cos(q), .06 + .05 * math.sin(q)); N = m.node_tree.nodes; N['ringr'].inputs[1].default_value = R; N['ringk'].inputs[1].default_value = amp * .5; N['net'].inputs[1].default_value = (0. if WATCH else .10) * (1 + 2.6 * ease(abs(w) * 1.2))
