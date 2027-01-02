"""ALL WEATHER: a mountain guide's instrument. Bead-blasted titanium, four bolts, a deep liquid crystal glass: black figures that throw a soft shadow on a pale ground. TODAY'S WEATHER LIES ON THE GLASS.
look 0 = rain (true drops), 1 = frost (ferns grow from the edge), 2 = sun (a warm flare, hard shadows), 3 = night (the back light)."""
exec(open(os.path.join(HERE, 'info_w1kit.py'), encoding='utf8').read(), globals())
LEAN, SWING, GLOW, EXP, GLASS = 9., 34., [0., 0., .25, .5][look], [.44, .3, .2, -.2][look], look == 0
GROUND = ['#dbe2dd', '#d3dadb', '#d9d4bd', '#0f2b2a'][look]; INK = '#0c0f10'; ORANGE = '#ff6a13'; F_ = 'barlowsemicondensed_700'
WX = [('rain', 'cloud', '17°', '90%', '19°  12°'), ('frost', 'snow', '-6°', '20%', '-2°  -9°'), ('sun', 'sun', '21°', '10%', '24°  14°'), ('night', 'moon', '16°', '10%', '24°  14°')][look]
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgcde', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
RW, ZF, ZS, ZG = 211., -8., -12.4, 4.6        # window, figures, top of the glass


def seg(x, y, w, h, t, g=1.5):
    """the seven fields of one figure"""
    a, b, c, d = x - w / 2, x + w / 2, y - h / 2, y + h / 2; k = t / 2; r = 5.
    return dict(a=[(a + g + r, d), (b - g - r, d), (b - g - 2, d - 2), (b - t - g, d - t), (a + t + g, d - t), (a + g + 2, d - 2)], d=[(a + g + r, c), (b - g - r, c), (b - g - 2, c + 2), (b - t - g, c + t), (a + t + g, c + t), (a + g + 2, c + 2)],
                b=[(b, d - g - r), (b, y + g), (b - k, y + g), (b - t, y + k + g * .4), (b - t, d - t - g), (b - 2, d - g - 2)], c=[(b, c + g + r), (b, y - g), (b - k, y - g), (b - t, y - k - g * .4), (b - t, c + t + g), (b - 2, c + g + 2)],
                f=[(a, d - g - r), (a, y + g), (a + k, y + g), (a + t, y + k + g * .4), (a + t, d - t - g), (a + 2, d - g - 2)], e=[(a, c + g + r), (a, y - g), (a + k, y - g), (a + t, y - k - g * .4), (a + t, c + t + g), (a + 2, c + g + 2)],
                g=[(a + k + g + 1, y), (a + t + g + .5, y + k), (b - t - g - .5, y + k), (b - k - g - 1, y), (b - t - g - .5, y - k), (a + t + g + .5, y - k)])


def window(R=RW, lug=31., n=720):
    """the opening: a circle with a soft bay round each bolt"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False); q = np.minimum.reduce([np.abs((a - math.radians(c) + math.pi) % (2 * math.pi) - math.pi) for c in (45, 135, 225, 315)]); s = np.linspace(0, math.pi / 4, 4000); B = 216.; inn = np.where(np.sin(s) * B < lug, B * np.cos(s) - np.sqrt(np.maximum(0, lug ** 2 - (B * np.sin(s)) ** 2)), 999); r = -6 * np.log(np.exp(-np.minimum(inn, 400) / 6 + R / 6) + 1) + R; r = np.interp(q, s, r); return [(x * math.cos(t), x * math.sin(t)) for x, t in zip(r, a)]


def wet():
    """where the drops lie: many small ones, some large ones beside the figures"""
    R = np.random.default_rng(11); L = []; big = [(-58, 168, 9), (88, 150, 7.5), (-186, 62, 9.5), (194, 40, 7), (-196, -38, 7), (168, -96, 10.5), (-150, -128, 8), (104, -182, 8.5), (-96, -186, 10), (4, 92, 6.5), (-118, 88, 5.5), (118, 92, 6), (0, -52, 7.5), (-44, -98, 5), (188, -54, 5), (60, -140, 6), (-4, 196, 6.5), (-166, 104, 6), (150, 92, 4.5)]
    for x, y, r in big: L.append((x, y, r * 1.3, .72, R.uniform(1.05, 1.35)))
    free = lambda x, y, r, g: all((x - a) ** 2 + ((y - b) / 1.1) ** 2 > (r + c * 1.15 + g) ** 2 for a, b, c, *_ in L)
    words = lambda x, y, q: any(abs(x) < w + q and abs(y - v) < 15 + q for v, w in ((160, 80), (116, 136), (-77, 150), (-120, 146), (-163, 92)))
    def figure(x, y, q):
        y = abs(y - 22)
        if y > 59 + q or abs(x) > 183 + q: return False
        if abs(x) < 8 + q: return True
        for i, c in enumerate((-142, -51, 51, 142)):
            u = x - c
            if abs(u) < 40 + q: return u > 21 - q if i == 0 else not (abs(u) < 21 - q and y < 39 - q and (i < 3 or y > 10 + q))
        return False
    near = lambda x, y, q: words(x, y, q) or figure(x, y, q); L = [d for d in L if not near(d[0], d[1], d[2])]
    for lo, hi, k, g in ((4., 6.5, 40, 5), (2., 3.6, 110, 2.5), (.8, 1.7, 330, 1.2)):
        for _ in range(k * 6):
            if k <= 0: break
            r, a = 206 * math.sqrt(R.random()), R.uniform(0, 6.3); x, y, q = r * math.cos(a), r * math.sin(a), R.uniform(lo, hi); calm = (abs(x) < 190 and -44 < y < 88 and R.random() < (.85 if lo > 1.5 else .55))
            if (q > 1.1 and near(x, y, q)) or calm or (abs(abs(x) - 153) < 32 and abs(abs(y) - 153) < 32) or not free(x, y, q, g): continue
            L.append((x, y, q, .74, R.uniform(1., 1.25))); k -= 1
    return L


RUN = [(-158, 88, 16, 8.5), (-188, 66, -14, 7.), (194, 62, -8, 7.5)]                 # drops that run: x, from, now, size
way = lambda i, y: RUN[i][0] + 3.5 * math.sin(y / 17 + i * 2) + 1.6 * math.sin(y / 7.3 + i)


def build():
    ink, pr, ti = matte('ink', INK if look < 3 else '#041010', .45), matte('print', '#4a524c' if look < 3 else '#8fd8c6', .6), grain(metal('titan', (.60, .575, .545), .40), 210, .22, .005); ring = metal('lip', (.70, .67, .64), .16); orange = gloss('orange', ORANGE, .12); W = window()
    g = grain(matte('ground', GROUND, .5), 260, .06)
    if look == 3: psh(g).inputs['Emission Color'].default_value = hexc('#4fe3c4'); psh(g).inputs['Emission Strength'].default_value = .62
    plate('ground', [disc(226)], -17, 3, g, .3); ghost = mat('ghost', '#3c463f', .6, 0., Alpha=.055)
    part('dig'); X = (-142, -51, 51, 142)
    for i in range(4):
        for v in ('old', 'new'):
            if v == 'new' and i < 3: continue
            part(f'd{i}{v}'); S = seg(X[i], 22, 79, 114, 17.5); on = SEG[('1008' if v == 'old' else '1009')[i]]; plate('on', [S[k] for k in on], ZF, .7, ink, .15)
        part(''); o = plate('off', [S[k] for k in 'abcdefg' if k not in SEG['1008'[i]]], ZF, .1, ghost, .02); o.visible_shadow = False
    part('colon'); plate('colon', [rr(13, 13, 3, 0, 42), rr(13, 13, 3, 0, 2)], ZF, .7, ink, .15); part('')
    for y, w in ((93, 182), (-50, 200)): plate('line', [rr(2 * w, 1.5, .7, 0, y)], -14, .2, pr, .05)
    for x, y0, y1 in ((-50, 103, 130), (50, 103, 130), (0, -92, -62), (0, -134, -106)): plate('line', [rr(1.5, y1 - y0, .7, x, (y0 + y1) / 2)], -14, .2, pr, .05)
    T('WED 17 JUN', 0, 160, ZS, 21, ink, F_); fact('heart', '68', -100, 116, ZS, 21, ink); fact('mail', '2', 98, 116, ZS, 21, ink)
    fact('steps', '6,432', -88, -77, ZS, 24, ink); fact('battery', '78%', 88, -77, ZS, 24, ink); 
    for p, W_ in (('wa', WX), ('wb', ('', 'sun', '21°', '10%', '24°  14°'))):
        if p == 'wb' and look: continue
        part(p); fact('drop', W_[3], 0, 116, ZS, 21, ink); fact(W_[1], W_[2], -70, -120, ZS, 24, ink); hi, lo = W_[4].split('  ')
        for t, x, u in ((hi, 50, 1), (lo, 118, -1)): plate('tri', [[(x - 24, -120 + 6 * u), (x - 31, -120 - 5 * u), (x - 17, -120 - 5 * u)]], ZS, .5, ink, .1); T(t, x - 12, -120, ZS, 20, ink, F_, 'LEFT')
    part('')
    fact('event', 'Lunch 12:30', 0, -163, ZS, 21, ink)
    # the frame
    hole = [(214 * math.cos(c) + 11.5 * math.cos(t), 214 * math.sin(c) + 11.5 * math.sin(t)) for c in [0] for t in [0]]; plate('frame', [disc(246, n=360), shift(W, k=1.028), *[disc(13.2, 217 * sx * .7071, 217 * sy * .7071, 64) for sx in (1, -1) for sy in (1, -1)]], -16, 26, ti, 1.6, 4)
    V = np.array(W); k = len(V); nrm = np.roll(V, -1, 0) - np.roll(V, 1, 0); nrm = np.stack([nrm[:, 1], -nrm[:, 0]], -1) / np.linalg.norm(nrm, axis=1)[:, None]; tube('gasket', [(*(p + q * 2.3), 6.2) for p, q in zip(V, nrm)], 2.9, orange, 12, True); tube('lip', [(*(p - q * .6), 2.) for p, q in zip(V, nrm)], 3., matte('black', '#0b0c0d', .5), 10, True)
    for i in range(60):
        a = i * 6
        if min(abs((a - c + 180) % 360 - 180) for c in (45, 135, 225, 315)) < 9: continue
        L = 7 if i % 5 == 0 else 3.5; p = shift(rr(2.2 if i % 5 == 0 else 1.2, L, .5), *at(a, 236 - L / 2)[:2], a); plate('tick', [p], 9.9, .25, matte('tickink', '#1b1a19', .5) if i == 0 else bpy.data.materials['tickink'], .05)
    bolt = brushed('bolt', (.72, .70, .67), .24, False, .15); dark = matte('deep', '#0d0d0e', .6)
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = 217 * sx * .7071, 217 * sy * .7071; lathe('well', [(13.4, 10), (12.6, 9), (12.4, 0), (0, 0)], dark, 64, 30, (x, y)); s = 20 * sx + 8 * sy; hexa_ = [(x + 5.4 * math.cos(math.radians(s + 60 * q)), y + 5.4 * math.sin(math.radians(s + 60 * q))) for q in range(6)]; plate('bolt', [disc(11.3, x, y, 72), hexa_], 2, 9.6, bolt, 1.5, 4); plate('floor', [disc(7, x, y)], 2, 3, dark, .2)
    part('bead'); plate('bead', [rr(5.4, 11, 2.6, 0, 229.5)], 9.6, 2.4, orange, .9); part('')
    plate('pane', [shift(W, k=1.01)], ZG - .6, .6, pane('pane', '#ffffff', .55), .1).visible_shadow = False
    if look == 0:
        w = water('water', '#ffffff', 1.5, .62); WET = wet()
        for k in range(NG): part(f'g{k}'); drops('wet', WET[k::NG], ZG, w, seed=k)
        part('flare'); flat('flare', 480, 480, 0, 0, 14, film_('flare', 'flare.png', None, 480, k=0., add=True)); part('')
        for i, (x, y0, y1, r) in enumerate(RUN):
            part(f'run{i}'); drops('run', [(0, 0, r, .74, 1.75)], ZG, w, 48, 3 + i); R = np.random.default_rng(40 + i); y = y0
            j = 0
            while y > y1 - 190: part(f'bead{i}_{j}'); q = R.uniform(.9, 2.4); drops('b', [(way(i, y), y, q, .74, 1.3)], ZG, w, 20, j); BEADS.append((i, j, y)); j += 1; y -= R.uniform(5.5, 11)
        part('')
    if look == 1:
        m, o_ = bare('ice'); x, t, d, s = node(m, 'MixShader'), node(m, 'BsdfTransparent'), node(m, 'BsdfDiffuse'), node(m, 'AddShader'); e = node(m, 'Emission'); d.inputs[0].default_value = hexc('#f4fbff'); e.inputs[0].default_value = hexc('#dff1ff'); e.inputs[1].default_value = .22; a = tex(m, 'frost.png', 480, 480, 0, 0, True); b = node(m, 'Bump'); b.inputs['Distance'].default_value, b.inputs['Strength'].default_value = .03, 1.; link(m, a.outputs[0], b.inputs['Height']); link(m, b.outputs[0], d.inputs['Normal']); link(m, d.outputs[0], s.inputs[0]); link(m, e.outputs[0], s.inputs[1]); link(m, a.outputs[0], x.inputs[0]); link(m, t.outputs[0], x.inputs[1]); link(m, s.outputs[0], x.inputs[2]); link(m, x.outputs[0], o_); flat('ice', 440, 440, 0, 0, ZG + .3, m).visible_shadow = True
    if look == 2: part('flare'); flat('flare', 480, 480, 0, 0, 14, film_('flare', 'flare.png', None, 480, k=1., add=True)); part('')
    if look == 3: studio(.16, 13.5, (.8, .9, 1), 48)
    else: studio(.50 if look != 2 else .3, 13.5, (1, .97, .93) if look != 1 else (.93, .97, 1), 46); sun(316, 50 if look != 2 else 40, 1.5 if look != 2 else 4.2, (1, .93, .82) if look != 1 else (.95, .98, 1), 1.6 if look != 2 else .6)


BEADS, NG, ENERGY = [], 30, {}


def air(k):
    """0 = rain, 1 = the sun is here: light, ground, flare and the small numbers"""
    for o in col.objects:
        if o.type == 'LIGHT': e = ENERGY.setdefault(o.name, o.data.energy); o.data.energy = e * (mix(1, 2.6, k) if o.data.type == 'SUN' else mix(1, .62, k))
    a, b = hexc(GROUND), hexc('#e2d9ba'); psh(bpy.data.materials['ground']).inputs['Base Color'].default_value = [mix(p, q, k) for p, q in zip(a, b)]
    for q in bpy.data.materials['flare'].node_tree.nodes:
        if q.bl_idname == 'ShaderNodeEmission': q.inputs[1].default_value = .9 * k
    move('wa', show=k < .5); move('wb', show=k >= .5)


def pose(n):
    move('bead', (n.tick + ease(n.f / .14)) * 6); i = n.i
    for v in ('old', 'new'): move('d3' + v, show=(n.new >= 0) == (v == 'new'))
    if look: return
    Y = []; dry = 0. if i is None else max(1 - ease((i - 1) / 12), ease((i - 84) / 16)); air(dry); move('flare', SWING * n.w * .5)
    for k in range(NG):                                                                # drops land one after the other; when the wrist turns they run off the glass
        if i is None: move(f'g{k}'); continue
        land = ease((i - 2 - 16 * ((k * 7) % NG) / NG) / 2.5); g = ((k * 11) % NG) / NG; go = max(0., (i - 62 - 13 * g) / 17); z = land * (1 - ease((i - 80 - 8 * g) / 7)); s = go * go * (150 + 190 * g); move(f'g{k}', x=s * .55, y=-s, about=(0, 0, ZG), k=(1, 1, max(z, .02)), show=z > .03)
    for k, (x, y0, y1, r) in enumerate(RUN):
        if i is None: y = y1
        else: t = i / 20; go = [(1.1, 34), (1.9, 46), (2.5, 60)][k]; y = y1 - go[1] * ease((t - go[0]) / 1.1) - 320 * ease((t - 3.05 - k * .12) / 1.) ** 1.6
        Y.append(y); on = i is None or (4 + 3 * k < i and y > -225); move(f'run{k}', x=way(k, y) + 5 * late(n, .1 * k), y=y, show=on)
    for k, j, y in BEADS: move(f'bead{k}_{j}', show=y > Y[k] + RUN[k][3] * 1.6 and (i is None or 4 + 3 * k < i < 84 + j % 9))
