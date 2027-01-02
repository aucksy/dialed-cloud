# wow_prism.py: the scene suncatcher() of wow7.py ("Prism": twelve crystals on plaster) taken apart for a real face. wow.py reads this file after wow7.py.
# Parts: '' = bare plaster; glass = crystals, caps, ring and pips; hour, minute, second, cap.  Then: forge3d/prism_take.py -> forge/art/prism/<look>/ -> forge/prism.py
LAMP5, LAMP2 = (-50, -25, 0, 25, 50), (-40, 0, 40)


def prismface():
    global EXP, MYSHOTS, each; EXP = .38; globals()['GLASS'] = True
    m = mat('plaster', ['#ece2d4', '#e9ebef', '#dcc0b4', '#c4ccd6'][look], .78, 0., Sheen_Weight=.15, Specular_IOR_Level=.3); i = photo(m, 'light.png'); link(m, i.outputs[0], psh(m).inputs['Emission Color']); power = psh(m).inputs['Emission Strength']; power.default_value = 1.35; noise(m, 95, 4, dist=.0045, k=.6)
    lathe('dial', [(138, -2.2), (143, -.2), (146, 0), (226, 0), (229, 1.2), (231, 4), (235, 6.4), (242, 7), (262, 7)], m, 480, 0)
    N, na, nr = 72, 72 * 14, 70; aa, rr = np.meshgrid(np.linspace(0, 2 * np.pi, na, endpoint=False), np.linspace(0, 139, nr), indexing='xy'); f = np.abs(np.cos(aa * N / 2)) ** .8; V = np.stack([rr * np.sin(aa), rr * np.cos(aa), -2.6 + 2.3 * f * (rr / 139) ** 1.1 + 2.2 * (1 - (rr / 139) ** 2)], -1).reshape(-1, 3); a_, b_ = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing='ij'); j2 = (b_ + 1) % na; mesh('fan', V, np.stack([a_ * na + b_, a_ * na + j2, (a_ + 1) * na + j2, (a_ + 1) * na + b_], -1).reshape(-1, 4)[:, ::-1], m, 0)
    part('glass'); go = mat('go', [GOLD, STEEL, ROSE, GOLD][look], .11, 1.); lathe('wire', [(142.4 + 1.1 * math.cos(b), .6 + 1.1 * math.sin(b)) for b in np.linspace(0, 6.2832, 13)], go, 480, 0)
    glass = mat('glass', '#ffffff', 0., 0., IOR=1.22, Transmission_Weight=1., Specular_IOR_Level=1., Coat_Weight=1., Coat_Roughness=0., Coat_IOR=1.7); o_ = glass.node_tree.nodes['Material Output']; lp, t, x = node(glass, 'LightPath'), node(glass, 'BsdfTransparent'), node(glass, 'MixShader'); t.inputs[0].default_value = (.93, .93, .94, 1); link(glass, lp.outputs['Is Shadow Ray'], x.inputs[0]); link(glass, t.outputs[0], x.inputs[2]); link(glass, x.outputs[0], o_.inputs[0]); rf, gs, fr, k2, m2 = node(glass, 'BsdfRefraction'), node(glass, 'BsdfGlossy'), node(glass, 'LayerWeight'), node(glass, 'Math', operation='MULTIPLY_ADD'), node(glass, 'MixShader'); rf.inputs['IOR'].default_value, rf.inputs['Roughness'].default_value = 1.24, 0.; rf.inputs[0].default_value = (1.12, 1.13, 1.17, 1); gs.inputs['Roughness'].default_value = 0.; fr.inputs[0].default_value = .45; k2.inputs[1].default_value, k2.inputs[2].default_value = .7, .09; k2.use_clamp = True; link(glass, fr.outputs[0], k2.inputs[0]); link(glass, k2.outputs[0], m2.inputs[0]); link(glass, rf.outputs[0], m2.inputs[1]); link(glass, gs.outputs[0], m2.inputs[2]); link(glass, m2.outputs[0], x.inputs[1])
    def crystal(a, r0, r1, w, h, z):
        """a six sided needle of glass that lies on the dial"""
        A = math.radians(-a); R = np.array([[math.cos(A), -math.sin(A), 0], [math.sin(A), math.cos(A), 0], [0, 0, 1]]); cr = [(-w, h * .42), (-w * .52, h), (w * .34, h * .96), (w, h * .52), (w * .5, 0), (-w * .55, 0)]; tip = w * 3.4; V = [(x, r0 + tip, zz) for x, zz in cr] + [(x, r1 - 7, zz) for x, zz in cr] + [(0, r0, h * .45)] + [(x * .9, r1, zz) for x, zz in cr]; F = [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)]; mesh('crystal', np.array(V) @ R.T + (0, 0, z), F, glass, 1); mesh('crystal tip', np.array(V) @ R.T + (0, 0, z), [(12, (j + 1) % 6, j) for j in range(6)], glass, 1)
        ys = [r1 - 12, r1 - 11.4, r1 - 10, r1 - 9.4, r1 - 8.8, r1 - 3, r1 - 1, r1 + .6, r1 + 1]; tube('cap', np.array([(0, y, h * .52) for y in ys]) @ R.T + (0, 0, z), np.array([1.0, 1.16, 1.16, 1.0, 1.08, 1.08, .98, .7, .05]) * w, go, 40)
    for q in range(12): crystal(q * 30, 152 if q % 3 else 144, 222, 6.4 if q % 3 else 7.8, 10 if q % 3 else 12, .4)
    for q in range(60): q % 5 and ball('min', at(q * 6, 218, .6), 1.25, go, (1, 1, .7), seg=16)
    ink = mat('ink', ['#0a1830', '#06302c', '#3c0a20', '#0b1226'][look], .22, .75, Coat_Weight=.5, Coat_Roughness=.05); part('hour'); hand('h', HA, 124, 8.2, 13, ink, 28, 4.6); part('minute'); hand('m', MA, 194, 6.6, 19, ink, 32, 4.2); part('second'); tube('s', [at(SA, -40, 25), at(SA, 188, 25)], .9, go, 10); part('cap'); lathe('cap', [(0, 32), (6, 31.6), (8.6, 30), (9, 27), (9, 8)], go, 96, 30); part()
    sky('#8794ac', '#e6ebf6', .56); lamp(304, 27, (.75, .75), 1150, (1, .89, .73), see='matt', dist=16); lamp(120, 60, (8, 8), .35, (.8, .88, 1), see='matt'); lamp(312, 30, (5, 3), 5, (1, .95, .88), see='shine'); lamp(340, 62, (6, .7), 14, see='shine'); lamp(80, 24, (.7, 5), 9, see='shine'); lamp(200, 30, (5, .7), 6, (1, .9, .8), see='shine')
    pics = {d: bpy.data.images.load(os.path.abspath(os.path.join(prep, f'light{d}.png'))) for d in LAMP2} if KIT else {}

    def each(s):
        """before each picture: the rainbows lie on the plaster only when the glass looks at them, and they lie where the lamp of this picture throws them"""
        power.default_value = 1.35 if s.get('lit') else 0.
        if s.get('lit'): i.image = pics[s['lamp']]
    MYSHOTS = dict(prismface=[dict(out=f'base{d}', lamp=d) for d in (LAMP5 if look == 0 else (0,))] + ([dict(out='ghost', lamp=0, ghost=['glass'])] if look == 0 else []) + [dict(out=f'glass{d}', show=['glass'], lamp=d, clear=True, lit=True) for d in LAMP2]
                   + [dict(out=f'{p}-{k}', show=[p], lamp=-45 * k, clear=True) for p in ('hour', 'minute') for k in range(8)] + [dict(out=p, show=[p], clear=True) for p in ('second', 'cap')])
