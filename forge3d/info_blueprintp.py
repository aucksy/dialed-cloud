"""BLUEPRINT, taken apart for the watch: info_blueprint2.py as it is. The metal is always metal here and lies flat (the watch lifts it); the drawing comes as lines from info_blueprintp_prep.py; the words are never drawn.
t above 500 = everything stands at its full height: only for the shadows that it throws on the paper (what the lamp is for the left and the right wrist: w)."""
exec(compile(open(os.path.join(HERE, 'info_blueprint2.py'), encoding='utf8').read(), 'info_blueprint2.py', 'exec'), globals())
_build = build


def build():
    _build()
    for o in list(col.objects):
        if o.name[:5] == 'screw' and '|' in o.name: o.name = 'balance|screw'
    # Blender fills such fine teeth wrongly when they are so small (gaps in the rims). Made 60 times larger and then made small again they are whole
    P = json.load(open(os.path.join(prep, 'parts.json')))['parts']; L = 60.
    for n, m in dict(barrel='brass', centre='gold', third='brass', fourth='brass', escape='steel', balance='gold').items():
        [bpy.data.objects.remove(o) for o in list(col.objects) if o.name.partition('|')[0] == n and o.name.partition('|')[2].split('.')[0] == n]
        part(n); o = plate(n, [[(u * L, v * L) for u, v in q] for q in P[n]['o']], 0, P[n]['h'] * L, bpy.data.materials[m], .8 * L if n != 'escape' else .5 * L, 3); o.location = o.location / L; o.scale = (1 / L,) * 3
    part('')


def pose(n):
    high = n.t > 500; glint(n, 980., 1330.)
    for k in KNOBS: k.default_value = 2.9
    for p, (x, y, l) in PIV.items():
        if p[:5] != 'screw': move(p, z=LIFT[l] if high else 1.)
    move('spring', z=LIFT[3] if high else 1.); move('jewels', z=LIFT[4] if high else 1.); move('marks', z=LIFT[5] + 3.6 if high else 1.4)
    move('hour', a=n.hour, z=6.); move('minute', a=n.minute, z=6.); move('cap', z=6.)


_W = (-1, -.5, .5, 1); _L = lambda *p, w=_W: dict(parts=p, w=w, lean=False); _S = lambda *p: dict(parts=('',), w=(-1, 1), clear=False, also=True, lean=False, t=1036., cast=p)
APART = dict(live=('arc*', 'point', 'fact*', 'chain'), base=dict(w=(0, -1, 1), lean=False),
             layers=dict(ring=_L('ring'), case=_L('case'), top=_L('bridge*', 'cock', 'jewels'), spring=_L('spring', w=(0,)), marks=dict(parts=('marks',), shade=True, lean=False), cap=_L('cap', w=(0,)),
                         shring=_S('ring', 'marks'), shlow=_S('case', 'barrel', 'third', 'escape', 'centre', 'fourth'), shtop=_S('balance', 'spring', 'bridge*', 'cock', 'jewels')),
             turn=dict(barrel=4, third=4, escape=4, centre=4, fourth=4, balance=4, hour=8, minute=8))
