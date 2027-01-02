"""LEVEL: the glowing display of a hi-fi from 1983, and the watch is its volume knob: the knurled ring round the glass turns once in a minute. Fine mesh and hair thin wires lie in front of the light. The bars in the middle dance with the heart; the sound goes left and right with the wrist."""
LEAN, SWING, GLOW, EXP = 12., 34., .42, .3
SEA, AMB, RED = [((.16, 1., .78), (1., .50, .10), (1., .13, .07)), ((.25, .62, 1.), (1., .85, .6), (1., .2, .3)), ((1., .62, .2), (1., .9, .7), (1., .16, .08)), ((.75, 1., .35), (.3, .9, 1.), (1., .25, .1))][look]
ALU = [(.90, .80, .62), (.80, .81, .84), (.20, .20, .22), (.88, .88, .90)][look]
CO, RO = 13, 9
PARTS = 'ONLY' in globals()                                                          # info_parts.py takes it apart: no lamp is on (forge/level_art.py makes their light); the parts that are off are there everywhere
APART = dict(base=dict(clear=False, lean=False), layers=dict(knob=dict(parts=('knob',), lean=False), teeth=dict(parts=('teeth',), lean=False), mark=dict(parts=('mark',), lean=False), glass=dict(parts=('glass',), lean=False)))
SEG = dict(zip('0123456789', ('abcdef', 'bc', 'abdeg', 'abcdg', 'bcfg', 'acdfg', 'acdefg', 'abc', 'abcdefg', 'abcdfg')))


def segs(x, y, h, w=None, t=None, lean=5.5):
    """the seven pieces of one figure, its middle at x,y"""
    w, t = w or h * .58, t or h * .125; g, H = max(.45, h * .011), h / 2
    q = dict(a=[(g, h), (w - g, h), (w - t - g, h - t), (t + g, h - t)], d=[(g, 0), (w - g, 0), (w - t - g, t), (t + g, t)], g=[(t / 2 + g, H), (t + g, H + t / 2), (w - t - g, H + t / 2), (w - t / 2 - g, H), (w - t - g, H - t / 2), (t + g, H - t / 2)],
             f=[(0, h - g), (t, h - t - g), (t, H + t / 2 + g), (t / 2, H + g), (0, H + g)], e=[(0, g), (t, t + g), (t, H - t / 2 - g), (t / 2, H - g), (0, H - g)])
    q['b'], q['c'] = [(w - a, b) for a, b in q['f']], [(w - a, b) for a, b in q['e']]; k = math.tan(math.radians(lean)); return {n: [(x + a - w / 2 + k * (b - H), y + b - H) for a, b in P] for n, P in q.items()}


def num(s, x, y, h, m, dim=None):
    """a small number made of the same pieces"""
    W = {':': .22, '.': .2, '%': .72, '°': .3}; w = [W.get(c, .58) * h for c in s]; gap = .17 * h; at_ = x - (sum(w) + gap * (len(s) - 1)) / 2
    for c, k in zip(s, w):
        X = at_ + k / 2; at_ += k + gap
        if c in SEG:
            P = segs(X, y, h, t=h * .15); plate('n', [P[a] for a in SEG[c]], 0, .5, m, .05, 0)
            if dim and SEG[c] != 'abcdefg': plate('u', [P[a] for a in 'abcdefg' if a not in SEG[c]], 0, .4, dim, .05, 0)
        elif c == ':': plate('n', [disc(h * .07, X + (h * .02), y + h * .2, 20), disc(h * .07, X - h * .02, y - h * .2, 20)], 0, .5, m, .05, 0)
        elif c == '°': plate('n', [disc(h * .15, X, y + h * .35, 32), disc(h * .075, X, y + h * .35, 24)], 0, .5, m, .02, 0)
        else: text(c, X, y, .1, h * 1.12, m, 'sairasemicondensed_600', .3, .05)


def ring(n, prof, m, N=0, depth=0., M=1440):
    """a turned ring; where the third number is 1 it is cut into N teeth"""
    a = np.linspace(0, 2 * np.pi, M, endpoint=False); f = np.abs((a * N / (2 * np.pi)) % 1 - .5) * 2; V = []
    for r, z, k in prof: q = r - depth * k * f; V.append(np.stack([q * np.sin(a), q * np.cos(a), np.full(M, z)], -1))
    i, j = np.meshgrid(np.arange(len(prof) - 1), np.arange(M), indexing='ij'); j2 = (j + 1) % M; return mesh(n, np.concatenate(V), np.stack([i * M + j, (i + 1) * M + j, (i + 1) * M + j2, i * M + j2], -1).reshape(-1, 4)[:, ::-1], m, 25)


def veil(n, f, color):
    """thin wires from a picture: the rest is open"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); c, q, i, a, b, x = node(m, 'TexCoord'), node(m, 'Mapping'), node(m, 'TexImage', extension='EXTEND', interpolation='Cubic'), node(m, 'BsdfTransparent'), node(m, 'BsdfGlossy'), node(m, 'MixShader')
    q.inputs['Scale'].default_value, q.inputs['Location'].default_value = (1 / 4.8, 1 / 4.8, 1), (.5, .5, 0); i.image = bpy.data.images.load(os.path.abspath(os.path.join(prep, f))); i.image.colorspace_settings.name = 'Non-Color'; b.inputs[0].default_value, b.inputs['Roughness'].default_value = (*color, 1), .35
    link(m, c.outputs['Object'], q.inputs[0]); link(m, q.outputs[0], i.inputs[0]); link(m, i.outputs[0], x.inputs[0]); link(m, a.outputs[0], x.inputs[1]); link(m, b.outputs[0], x.inputs[2]); link(m, x.outputs[0], next(o for o in t.nodes if o.bl_idname == 'ShaderNodeOutputMaterial').inputs[0]); return m


def build():
    global GHOST_, COLON, SPEC
    sea, amb, red = light('sea', SEA, 2.6), light('amb', AMB, 2.7), light('red', RED, 2.9); GHOST_, COLON = light('last', SEA, 2.6), light('colon', SEA, 2.6); dim, dimr = matte('dim', (.030, .085, .078), .5), matte('dimr', (.095, .026, .022), .5)
    plate('back', [disc(208)], -7, 6, gloss('back', (.003, .006, .007), .1), .3)
    # the time
    for i, x in enumerate((-119, -45, 45, 119)):
        P = segs(x, 36, 106, 62, 13.); c = '1008'[i]; on = [a for a in SEG[c] if not (i == 3 and a == 'e')]; plate(f'time{i}', [P[a] for a in on], 0, .6, sea, .1, 1)
        if PARTS: plate(f'more{i}', [P[a] for a in 'abcdefg' if a not in SEG[c]], 0, .6, sea, .1, 1); plate(f'off{i}', list(P.values()), 0, .4, dim, .1, 0)
        elif len(SEG[c]) < 7: plate(f'off{i}', [P[a] for a in 'abcdefg' if a not in SEG[c]], 0, .4, dim, .1, 0)
        if i == 3: plate('last', [P['e']], 0, .6, GHOST_, .1, 1)
    plate('colon', [disc(6.4, 2, 56, 40), disc(6.4, -2, 16, 40)], 0, .6, COLON, .1, 1)
    # facts
    text('WED', -28, 151, .1, 30, amb, 'sairasemicondensed_600', .3, .05); num('17', 33, 151, 25, amb, dim)
    text('LUNCH', -45, 114, .1, 27, sea, 'sairasemicondensed_600', .3, .05); num('12:30', 49, 114, 24, sea, dim)
    sign('steps', -122, -43, 0, 21, amb, .5, .05); num('6432', -119, -71, 27, amb, dim); sign('battery', 121, -43, 0, 21, sea, .5, .05); num('78', 120, -71, 27, sea, dim)
    sign('heart', -108, -119, 0, 21, red, .5, .05); num('68', -76, -119, 26, red, dim); sign('sun', -24, -119, 0, 23, amb, .5, .05); num('21°', 13, -119, 26, amb, dim); sign('drop', 65, -119, 0, 21, sea, .5, .05); num('10%', 101, -119, 26, sea, dim)
    sign('sunrise', -42, -160, 0, 24, amb, .5, .05); num('5:24', 14, -160, 25, amb, dim)
    # two long rows of lamps on the sides: steps to the goal, battery
    for s, k, m in ((-1, .643, amb), (1, .78, sea)):
        L, O = [], []
        for i in range(30): a = 146 - i * (112 / 30); q = sector(s * (a - 1.25), s * (a + 1.25), 187, 200, 4); (L if i < round(k * 30) else O).append(q)
        plate('lit', L, 0, .5, m, .1, 0); O = O if not PARTS else [sector(s * (146 - i * (112 / 30) - 1.25), s * (146 - i * (112 / 30) + 1.25), 187, 200, 4) for i in range(30)]; plate('unlit', O[:-4], 0, .4, dim, .1, 0); plate('unlitr', O[-4:], 0, .4, dimr, .1, 0)
    # the dancing bars
    SPEC = []
    for c in range(CO):
        for r in range(RO):
            q = rr(6.6, 4.4, .6, (c - (CO - 1) / 2) * 9.2, -88 + r * 6.3, 2); part(''); plate('b0', [q], -.3, .3, dimr if r > 6 else dim, .02, 0); part(f'b{c}_{r}'); plate('b', [q], .1, .5, red if r > 6 else amb if r > 4 else sea, .02, 0)
    part('')
    plate('mesh', [disc(207)], 6, .1, veil('mesh', 'mesh.png', (.34, .36, .37)), .01, 0); hot = light('hot', (1., .22, .05), .5)
    for y in (-150, -95, -18, 92, 134): h = math.sqrt(205 ** 2 - y * y); tube('wire', [(-h, y, 13), (h, y, 13)], .32, hot, 6)
    part('glass'); plate('glass', [disc(209)], 19, 1.5, pane('glass', '#f2fffb', .9), .3)
    part('')
    # the minute scale and the knob
    ring('seat', [(206, -4, 0), (206, 21, 0), (207.2, 22.4, 0), (214.5, 22.4, 0), (215.5, 18, 0), (215.5, -4, 0)], gloss('seat', '#08090a', .12)); wh = matte('white', '#efe7d6', .5)
    for i in range(60): plate('tick', [sector(i * 6 - (.42 if i % 5 else .8), i * 6 + (.42 if i % 5 else .8), 208.6 if i % 5 else 207.8, 213.4, 3)], 22.3, .3, wh, .02, 0)
    part('knob'); al = brushed('alu', ALU, .24, True, .3); ring('knobtop', [(216.5, -4, 0), (216.5, 29.5, 0), (217.6, 31, 0), (219.5, 31, 0), (230, 25.2, 0), (231, 24.4, 0)], al); ring('knurl', [(231, 24.4, 0), (232, 24, .3), (240.5, 17, 1), (241.2, 13, 1), (241.2, -4, 1)], metal('knurl', ALU, .2), 0 if PARTS else 150, 0. if PARTS else 2.6)
    if PARTS: part('teeth'); ring('knurl', [(231, 24.4, 0), (232, 24, .3), (240.5, 17, 1), (241.2, 13, 1), (241.2, -4, 1)], metal('knurl', ALU, .2), 150, 2.6); part('mark')
    plate('mark', [sector(-1.7, 1.7, 218.6, 230.6, 5)], 25., 6.4, light('mark', (1., .35, .08) if look != 2 else (1., 1., 1.), 1.7), .3, 1); part('')
    studio(.72, 15, (1, .95, .88), 42); lamp(318, 24, (7, 2.4), 3.4, (1, .95, .86), see='shine'); lamp(120, 26, (6, 1.6), 1.5, (.9, .95, 1), see='shine')
    if PARTS:
        shiny = {'sea', 'amb', 'red', 'last', 'colon'}
        for o in [o for o in col.objects if o.type in ('MESH', 'CURVE', 'FONT') and o.data.materials and o.data.materials[0].name.split('.')[0] in shiny]: bpy.data.objects.remove(o)


def pose(n):
    new = n.new; GH = 2.6 if new < 0 else 2.6 * math.exp(-new / .22); shine(GHOST_, max(.02, GH)); shine(COLON, 2.6 if n.f < .5 else .25); [move(q, n.second) for q in ('knob', 'mark', 'teeth')]; loud = .42 + .58 * n.pulse; wave = math.exp(-((new - .35) / .28) ** 2) if n.i is not None else 0.
    for c in range(CO):
        x = (c - (CO - 1) / 2) / 6.; t = n.t; a = .55 + .22 * math.sin(7.1 * t + 2.3 * c) + .16 * math.sin(11.7 * t + 5.1 * c * c) + .1 * math.sin(4.3 * t - 1.7 * c); shape = math.exp(-((x - .75 * n.w) / (.62 - .1 * abs(n.w))) ** 2); v = (a * shape * (.62 + .55 * loud) + .9 * wave * math.exp(-((x - (new - .35) * 3.2) / .4) ** 2)) * RO
        for r in range(RO): move(f'b{c}_{r}', show=r < max(1, v))
