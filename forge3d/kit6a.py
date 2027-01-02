"""kit6a.py corduroy|linen <look> <folder>: the two loved dials of cloth5a_faces.py in parts, for a real watch face. The drawing itself is the one of cloth5a_faces.py, only its colours change.
Writes <folder>/kit.json and two scenes that suit_draw.py draws with the view "kit": a.npz (base = nothing brushed or sewn, marks, hands at 12 under 8 lamps, cap, patch) and b.npz (full = all brushed or sewn)."""
import inspect, json, os, sys
import numpy as np
import cloth5a_faces as c5
from kit import box, LIT
from suit_make import Scene, lin, rbox

LOOKS = dict(
    corduroy=[dict(),
              dict(swap={'#8c3a22': '#1c5a3e', '#80321c': '#175037', '#98452a': '#24674a', '#dd9258': '#a9b765', '#d2854b': '#9dac59', '#e8a56c': '#b8c578'}, stuff=dict(velvet='#04170e')),
              dict(swap={'#8c3a22': '#25407f', '#80321c': '#1f3873', '#98452a': '#2e4b8e', '#dd9258': '#93acd6', '#d2854b': '#88a2ce', '#e8a56c': '#a3bade'}, stuff=dict(velvet='#070d22', champ='#e4eaf2', hands='#e6ecf5')),
              dict(swap={'#8c3a22': '#54203f', '#80321c': '#4a1b37', '#98452a': '#602849', '#dd9258': '#dc94a6', '#d2854b': '#d2889b', '#e8a56c': '#e6a4b4'}, stuff=dict(velvet='#180611', champ='#ffc9ae', hands='#ffd0b8'))],
    linen=[dict(thread='#1d3a98'),
           dict(thread='#8f2c12', steel='gold', swap={'#eae2d2': '#cdb692', '#f3ede0': '#dac6a5', '#fbf7ee': '#e6d5b8', '#f7f2e6': '#e0cdad', '#f5efe2': '#e3d1b2', '#ece3d2': '#d4be9b', '#8d7f6a': '#5e4526', '#2348b4': '#b03a18'}, stuff=dict(ink='#6e1c0a', thread='#5a1606')),
           dict(thread='#f4f6fa', swap={'#eae2d2': '#6f9ac8', '#f3ede0': '#7ea8d3', '#fbf7ee': '#90b7de', '#f7f2e6': '#87b0d9', '#f5efe2': '#8cb3da', '#ece3d2': '#769fcb', '#8d7f6a': '#1f3c60', '#2348b4': '#f8f9fc'}, stuff=dict(ink='#f2f5fa', thread='#c3cad6')),
           dict(thread='#e0aa48', steel='gold', swap={'#eae2d2': '#34343a', '#f3ede0': '#404047', '#fbf7ee': '#4c4c54', '#f7f2e6': '#46464d', '#f5efe2': '#4c4c54', '#ece3d2': '#3a3a40', '#8d7f6a': '#08080a', '#2348b4': '#e2ab45'}, stuff=dict(ink='#ffd486', thread='#7a5418'))])

SRC = {f: inspect.getsource(getattr(c5, f)) for f in LOOKS}


def scene(face, look, full):
    L = LOOKS[face][look]; src = SRC[face]; swap = dict(L.get('swap', {}))
    if L.get('steel'): swap["'steel'"] = repr(L['steel'])
    for a, b in swap.items(): assert a in src, a; src = src.replace(a, '\0' + b)
    exec(src.replace('\0', ''), c5.__dict__); sc = Scene(); hands = iter(('hour', 'minute')); o = {n: getattr(c5, n) for n in ('hand', 'cap', 'words', 'satin', 'baton', 'turned', 'relief')}

    def tagged(fn, name=None, mark=0):
        def g(sc, *a, **k):
            i = len(sc.items); fn(sc, *a, **k)
            for it in sc.items[i:]:
                if name: it.setdefault('part', name() if callable(name) else name)
                if mark and (mark == 1 or a[0] == mark): it['mark'] = 1
        return g
    now = [None]; c5.hand = lambda sc, a, *r, **k: (now.__setitem__(0, next(hands)), tagged(o['hand'], now[0])(sc, 0, *r, **k)); c5.cap = tagged(o['cap'], 'cap'); c5.words = lambda *a, **k: None; c5.satin = lambda *a, **k: None; c5.baton = tagged(o['baton'], None, 1); c5.turned, c5.relief = tagged(o['turned'], None, 'champ'), tagged(o['relief'], None, 'champ')
    if face == 'corduroy': c5.corduroy(sc, 75 if full else -15)
    else:
        c5.linen(sc, 60 if full else 0)
        if not full:                                                               # a piece of satin stitch: the watch cuts the live date out of it
            t = c5.text; c5.text = lambda X, Y, *a, **k: rbox(X, Y, 128, 40, 0, -96, 1); o['satin'](sc, 'xxxxxxxxxxxx', '', 30, 0, -96, 2., L['thread']); c5.text = t
            for it in sc.items[-2:]: it['part'] = 'patch'
    for n, f in o.items(): setattr(c5, n, f)
    st = {k: dict(v) for k, v in c5.STUFF.items()}
    for k, v in L.get('stuff', {}).items(): st[k]['base'] = v
    if face == 'linen' and look == 2: st['ink'].update(metal=.35, rough=.2)
    return sc, st


if __name__ == '__main__':
    face, look, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True); dial = [-240, -240, 240, 240]
    sc, st = scene(face, look, False); boxes = {p: box(sc, p) for p in ('hour', 'minute', 'cap', 'patch') if any(it.get('part') == p for it in sc.items)}
    shots = [dict(out='base', part=None, rot=0, box=dial), dict(out='marks', part=None, rot=0, box=dial, only='mark')] + [dict(out=f'{p}-{n}', part=p, rot=-n * 360 / LIT, box=boxes[p], cast=['base']) for p in ('hour', 'minute') for n in range(LIT)] + [dict(out=p, part=p, rot=0, box=boxes[p], cast=['base']) for p in ('cap', 'patch') if p in boxes]
    save = lambda sc, n, shots: sc.save(os.path.join(out, n), back=sc.mats.get('back', '#050506'), exposure=c5.EXPOSURE[face], stuff=st, shots=shots)
    save(sc, 'a.npz', shots); print('##', face, look, boxes, flush=True); json.dump(dict(name=face, look=look, boxes=boxes), open(os.path.join(out, 'kit.json'), 'w')); sc, st = scene(face, look, True); save(sc, 'b.npz', [dict(out='full', part=None, rot=0, box=dial)])
