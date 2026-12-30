"""WIND ROSE: the compass of a fine old yacht from above. In a brass bowl with clear liquid floats a round card of cream enamel with a wind rose in relief: gold, coral, pale blue. Round it stand eight facts. The bowl hangs in a ring; the card stays level, comes too late, swings past its place and settles; the net of light moves over it."""
exec(open(os.path.join(HERE, 'info_b10_kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP = 7., 40., .0, .0
INK, HANDC, CORAL, BLUE, PALE, DEEP = [('#10244a', '#0c1c3e', '#ee6a4c', '#86b9d0', '#fbf6ea', '#0a1a30'), ('#3b1230', '#2f0e28', '#d8a13a', '#b48fb0', '#fdf8f8', '#1c0a1a'), ('#e9d9b0', '#f4ead0', '#e0684a', '#3f6fa8', '#1b3560', '#050c18'), ('#123a34', '#0e2f2b', '#e58a3a', '#8cc0a4', '#fbfaf0', '#08201c')][look]
CZ = -16.      # the card floats here
FACTS = [('steps', '6,432', 0, 163, 37), ('sun', '21°', 45, 165, 40), ('battery', '78%', 90, 165, 35), ('heart', '68', 135, 165, 40), ('event', '12:30', 180, 163, 37), ('mail', '2', 225, 165, 40), ('drop', '10%', 270, 165, 35), ('sunrise', '19:16', 315, 162, 32)]
SW, CM = [], []


def point(n, a, L, w, r0, h, ma, mb, z):
    """one point of the rose: two sides that meet in a sharp ridge, one light, one dark"""
    e = lambda x, y, z_: (*(np.array(at(a, y)[:2]) + np.array(at(a + 90, x)[:2])), z + z_); T, C, l, r = e(0, L, .4), e(0, 0, h), e(-w, r0, .5), e(w, r0, .5); lo = [e(0, L, -1), e(-w, r0, -1), e(w, r0, -1)]
    mesh(n, [C, l, T, lo[0], lo[1]], [(0, 2, 1), (1, 2, 3), (1, 3, 4)], ma, 1); mesh(n, [C, r, T, lo[0], lo[2]], [(0, 1, 2), (2, 1, 4), (2, 4, 3)], mb, 1)


def netlight(m, tint, k=.85):
    """the net of light on the stuff m, and one ring that runs out with the new minute"""
    a, b = tiles(m, 'net1.png', 330, 'n1'), tiles(m, 'net2.png', 280, 'n2'); s = math_(m, 'ADD', a, b); s = math_(m, 'MULTIPLY', s, k, 'net'); c, l = node(m, 'TexCoord'), node(m, 'VectorMath', operation='LENGTH'); link(m, c.outputs['Object'], l.inputs[0]); d = math_(m, 'SUBTRACT', l.outputs['Value'], 0., 'ringr'); d = math_(m, 'DIVIDE', d, .10); d = math_(m, 'MULTIPLY', d, d); e = math_(m, 'EXPONENT', math_(m, 'MULTIPLY', d, -1.)); e = math_(m, 'MULTIPLY', e, 0., 'ringk'); s = math_(m, 'ADD', s, e); psh(m).inputs['Emission Color'].default_value = hexc(tint); link(m, s, psh(m).inputs['Emission Strength']); CM.append(m); return m


def build():
    global SW, SW2; SW = swim(21., .82, .30); SW2 = swim(1., .62, .26)
    brass = metal('brass', (.93, .64, .27), .13); brush = brushed('brushed', (.90, .62, .27), .24, True, .22); dark = matte('dark', DEEP, .35); deep = gloss('deep', DEEP, .05); goldc = metal('gold', (1., .72, .32), .19); netlight(goldc, '#ffd890', .22)
    # the ring that holds all, with two pivots
    lathe('ring', [(228.5, -40)] + [(234.4 - 5.9 * math.cos(t), 6.5 * math.sin(t)) for t in np.linspace(0, math.pi, 20)] + [(240.3, -20)], brass, 360, 25); lathe('gap', [(232, -40), (0, -40)], dark, 180)
    for a in (90, 270): plate('ear', [shift(rr(17, 20, 5), *at(a, 223)[:2], a)], -4, 9.5, brush, 1.6, 4); tube('pin', [at(a, 214, 1.5), at(a, 236, 1.5)], 3.4, brass, 24)
    # the bowl
    part('bowl'); lathe('rim', [(208.5, -34), (208.5, 5), (209, 8), (210.4, 9.4), (212, 9.2), (212.8, 7.6), (213, 5.4)] + [(219.2 - 6.2 * math.cos(t), 5.4 + 5.6 * math.sin(t)) for t in np.linspace(0, math.pi * .97, 18)] + [(225.6, 0), (225.6, -34)], brass, 360, 25); lathe('wall', [(208.4, 4), (207.5, -20), (196, -36), (120, -40), (0, -40)], deep, 360, 20)
    for i in range(8): a = 22.5 + i * 45; lathe('screw', [(3.3, 7.6), (3.3, 11.2), (2.7, 11.9), (0, 11.9)], brush, 48, 25, at(a, 218.2)[:2]); plate('slot', [shift(rr(5.0, .9, .1), *at(a, 218.2)[:2], i * 37)], 11.5, .5, dark, .05)
    plate('glass', [disc(209, n=200)], 7.4, .5, pane('glass', '#ffffff', .75), .05).visible_shadow = False
    # the card
    part('card'); card = mat('card', '#f3ead6', .42, 0., Coat_Weight=.6, Coat_Roughness=.08); picture(card, 'card.png'); netlight(card, '#fff3d8', .24); lathe('card', [(0, CZ), (206.2, CZ), (207.2, CZ - .8), (207.2, CZ - 3)], card, 360, 40); lathe('edge', [(205.2, CZ - .3), (205.6, CZ + 1.4), (207.4, CZ + 1.4), (207.9, CZ), (207.9, CZ - 4)], brass, 360, 25)
    ink = gloss('ink', INK, .12); coral = netlight(gloss('coral', CORAL, .10), CORAL, .20); blue = netlight(gloss('blue', BLUE, .10), '#d8f0fa', .20); pale = netlight(gloss('pale', PALE, .10), '#fff3d8', .22); navy = gloss('navy', INK, .06)
    # the small points between the facts, then the great rose in the middle
    for i in range(8): point('dart', 22.5 + i * 45, 193, 7.4, 141, 3.2, goldc, coral, CZ)
    for i in range(16): point('ray', 11.25 + i * 22.5, 108, 6.5, 40, 4., goldc, goldc, CZ + .2)
    for a in (45, 135, 225, 315): point('p2', a, 109, 17, 34, 6.6, blue, pale, CZ + .5)
    for a in (0, 90, 180, 270): point('p1', a, 110, 20, 30, 8.8, goldc, coral, CZ + .9)
    # the minutes: a navy ring with cream marks and gold bars
    lathe('track', [(111, CZ - 1), (111, CZ + 1.5), (111.8, CZ + 2.1), (129.2, CZ + 2.1), (130, CZ + 1.5), (130, CZ - 1)], navy, 360, 25)
    for r in (110.6, 130.4): lathe('wire', [(r - .9, CZ), (r - .9, CZ + 2.2), (r, CZ + 3), (r + .9, CZ + 2.2), (r + .9, CZ)], brass, 360, 0)
    crm = matte('cream', '#fff6e2', .5)
    for i in range(60):
        a = i * 6
        if i % 5: plate('m', [shift(rr(1.7, 7, .4), *at(a, 123)[:2], a)], CZ + 1.8, .8, crm, .1)
        else: plate('h', [shift(rr(5.4, 14.5, 1.2), *at(a, 120.5)[:2], a)], CZ + 1.8, 2.4, goldc, .7, 3)
    for s, t, a, r, size in FACTS: x, y = at(a, r)[:2]; plate('num', glyphs(t, x, y - 13.5, size, 'jost_600'), CZ - .1, .9, ink, .15, 2); plate('sign', [shift(p, x, y + 18, 0, 24) for p in SIGNS[s]], CZ - .1, .9, ink, .15, 2)
    # the date on a small plate
    plate('plate', [rr(76, 27, 5, 0, -63)] + glyphs('WED 17', 0, -63, 22, 'jost_600'), CZ + 7.4, 2.4, crm if look != 2 else ink, .45, 3); plate('fill', [rr(74, 25, 4, 0, -63)], CZ + 7.2, 1.4, ink if look != 2 else crm, .1); plate('frame', [rr(80, 31, 6.6, 0, -63), rr(75.6, 26.6, 4.6, 0, -63)], CZ + 6, 4.4, brass, .9, 3)
    han = gloss('hand', HANDC, .03)
    for p, L, w, z in (('hour', 78, 11.5, -5.5), ('min', 121, 9.2, -.8)): part(p); leaf('rim', L + 2.2, w + 1.7, brass, 2.2, 28, z, 5.4, .40); leaf('body', L - 2.5, w - .4, han, 3.6, 25.5, z + .9, 4., .40); lathe('b', [(11, z), (11, z + 2.6), (10, z + 3.4), (0, z + 3.4)], brass, 96)
    part('sec'); q = gloss('needle', '#e2412c', .08); plate('needle', [[(-1.5, -34), (1.5, -34), (1.3, 0), (.55, 127), (-.55, 127), (-1.3, 0)]], 4.6, 1.3, q, .4); plate('ring', [disc(6.2, 0, -34, 48), disc(3.4, 0, -34, 48)], 4.4, 1.7, q, .5); lathe('cap', [(6, 3), (6, 6.4), (5.2, 7.2), (0, 7.2)], brass, 96)
    part('bubble'); ball('bubble', (0, 0, 0), 6.2, pane('air', '#f2fbff', 3.2), (1, 1, .7), seg=40); lathe('glint', [(5.9, -1.5), (6.3, -1.2), (5.9, -.9)], addlight('glint', k=.8, color='#ffffff'), 64, 0)
    part(''); sky(('#141d2c', '#2a1a2a', '#0c1220', '#14261f')[look], ('#e6eef8', '#f0e8f2', '#b8c8e4', '#e8f2ea')[look], .85); sun(316, 46, 3.4, (1, .94, .84), 1.2)
    lamp(320, 43, (4.6, 4.4), 3.6, (1, .95, .88), see='shine'); lamp(352, 52, (4.5, 2.2), 1.5, see='shine'); lamp(325, 73, (4.4, 2.6), 1.9, (1, .95, .88), see='shine'); lamp(330, 62, (6, .5), 13., see='shine'); lamp(104, 38, (4.6, 2.4), 1.6, (.86, .93, 1), see='shine'); lamp(205, 32, (6, 1.2), 1.1, (1, .9, .78), see='shine')


def pose(n):
    i = n.i; f = i is not None; w = n.w; q = 2 * math.pi * ((i if f else 20) / 112); calm = 1 - ease((i - 104) / 14) if f else 1.
    a = 1.1 * math.sin(q) + (SW[i] * calm if f else -11 * w); s = SW2[i] * calm if f else -.6 * w; x, y = 5. * s + .7 * math.sin(q * 2), .8 * math.cos(q) - 1.5 * abs(s); tip = 4.6 * s + .5 * math.sin(q + 1)
    move('bowl', 0, tip=2.4 * w, toward=90)
    st = n.M * 6. if not f or n.new < 0 else 48 + 6 * ease(n.new / .4) + .6 * spring(n.new - .35, 2.0, 6.)
    H = lambda p, b: move(p, a + b, x, y, 0, tip=0)
    move('card', a, x, y, 0, tip=tip, toward=90, about=(0, 0, CZ)); H('hour', n.hour); H('min', st); H('sec', n.second)
    b = 247.5 + 3 * math.sin(q) + (-70 * ease((late(n, .10) + 0) if late(n, .1) > 0 else 0) + 65 * ease(-late(n, .10))); bx, by = at(b, 186)[:2]; move('bubble', b, bx, by, 1.5)
    k = n.new if f else -1; R = max(0, k) * 1.7; amp = .9 * math.exp(-k * 1.5) * ease(k / .1) if k > 0 else 0.
    for m in CM:
        slide(m, 'n1', .22 * w + .055 * math.sin(q) + .30, .05 * math.cos(q) + .1 * w); slide(m, 'n2', -.16 * w + .7 - .06 * math.cos(q), .06 + .05 * math.sin(q)); N = m.node_tree.nodes; N['ringr'].inputs[1].default_value = R; N['ringk'].inputs[1].default_value = amp
