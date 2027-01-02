# wow_b33.py: Tempo (metronome), Breeze (deskfan), Swing and Sector taken apart for the watch (31 Dec 2026). wow.py reads this file; it does something only when KIT=1.
# The loved scenes stay as they are: here their things only get the name of a moving part, a fourth colour, and lie at 12. The live words are not drawn.
if KIT and name in ('metronome', 'deskfan', 'swing', 'sector'):
    WALL4 = dict(metronome='#2a55c8', deskfan='#c4b2ea', swing='#21a884')
    HANDS4 = [None, (.36, .012, .03), (.012, .03, .11), (.012, .07, .045)]
    GROUPS = dict(metronome=dict(tower='body scale trim foot band nut', shelf='shelf', rod='rod tip', weight='weight screw', hub='hub jew'), deskfan=dict(cage='rim rim2 back wire loop bead plate', hour='h', minute='m'), swing=dict(swing='seat'), sector={})[name]
    PART = {q: p for p, l in GROUPS.items() for q in l.split()}
    text = lambda *a, **k: None; build_, look_ = globals()[name], look
    full = lambda *p: [dict(out='full', keep=list(p))] if look_ == 0 else []
    ring = lambda p, n=8: [dict(out=f'{p}-{k}', show=[p], lamp=-360 / n * k, clear=True) for k in range(n)]
    one = lambda *p: [dict(out=q, show=[q], clear=True) for q in p]
    MYSHOTS = {name: dict(metronome=[dict(out='base', keep=['shelf'])] + one('tower', 'shelf', 'rod', 'weight', 'hub') + full('tower', 'shelf', 'rod', 'weight', 'hub'),
                          deskfan=[dict(out='base'), dict(out='shade', ghost=['cage'])] + [dict(out=f'blades-{k}', show=['blades'], ghost=['cage'], lamp=-30 * k, clear=True) for k in range(3)] + one('cage', 'cap') + ring('hour') + ring('minute') + full('cage', 'blades', 'hour', 'minute', 'cap'),
                          swing=[dict(out='base')] + one('swing') + full('swing'),
                          sector=([dict(out='base')] if look_ == 0 else []) + one('cap') + ring('hour') + ring('minute') + ring('second', 4) + [dict(s, ghost=['leaves']) for s in full('hour', 'minute', 'second', 'cap')])[name]}

    def built():
        global look, FW
        look = min(look_, 2) if name != 'sector' else 0; FW = math.pi / 2; build_(); look = look_
        for o in col.objects:
            q = o.name.split('|')[-1].split('.')[0]
            if q in PART: o.name = PART[q] + '|' + q
            if name == 'swing' and o.name.startswith('swing|'): o.location.y -= 60 * U      # it hangs from a place above the dial: lower here, so that all of the rope is in the picture
        if name in WALL4 and look_ == 3:
            for m in ('wall', 'body'):
                if m in bpy.data.materials: psh(bpy.data.materials[m]).inputs['Base Color'].default_value = hexc(WALL4[name])
        if name == 'sector' and look_: psh(bpy.data.materials['bl']).inputs['Base Color'].default_value = (*HANDS4[look_], 1)
    globals()[name] = built
