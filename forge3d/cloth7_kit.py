"""cloth7_kit.py <denim|flannel> <look 0..3> <folder>: a loved cloth face of cloth5c_faces.py taken apart for a real watch face (31 Dec 2026). The same way as cloth6b_kit.py.
Writes <folder>/<name>.npz (suit_draw.py in its "kit" view draws every shot that stands in it) and kit.json. A hand is drawn as it lies at 12 under eight lamps.
denim: new, mid, old = the dial at 0:10 (raw), 10:08 (the loved picture) and 23:50 (worn).
flannel: silk0, silk1 = the lining with the wrist at rest and turned; flannel (in the middle), cord, plate (what lies in the opening of the date), under and under2 (the silk without and with the shadow of the flannel), rim, marks."""
import json, os, sys
import suit_make as sm
import cloth5c_faces as cf
from kit import box

FULL = [-240, -240, 240, 240]; LIT = 8; SLOT_BOX = [-44, 70, 44, 110]
METAL = {n: dict(base=b, rough=r) for n, b, r in (('steel', '#e4e8ee', .11), ('gold', '#f0c987', .10), ('rose', '#eda988', .12), ('bronze', '#5a3a26', .15))}
LOOKS = dict(
    denim=[dict(n='Indigo', thread='#c96f34'),
           dict(n='Black', dye=['#08090b', '#26282d', '#54575e', '#7f8289', '#a6a9af'], core=('#83868d', '#d4d6da'), thread='#b4b8bf', back='#060607', plate='#0b0c0f', metal='steel'),
           dict(n='Tobacco', dye=['#1d0d05', '#4d2911', '#84502a', '#a87246', '#cb9a68'], core=('#a88460', '#ecd3ae'), thread='#e0b45c', back='#0d0703', plate='#1c0e06', metal='gold'),
           dict(n='Wine', dye=['#22050f', '#611830', '#a14a62', '#bd7083', '#dc9fae'], core=('#ab8690', '#f6dade'), thread='#e79a80', back='#0d0307', plate='#23060f', metal='rose')],
    flannel=[dict(n='Grey'),
             dict(n='Navy', silk=['#3a1403', '#c4661a', '#ffd894'], dot='#fff0c0', enamel='#c8641a', back='#1a0a02', metal='gold'),
             dict(n='Cream', silk=['#04103a', '#12419c', '#92c0f4'], dot='#f0ead8', enamel='#0f49b8', back='#020820', metal='bronze'),
             dict(n='Black', silk=['#01200f', '#0b7048', '#90e4b8'], dot='#f2d890', enamel='#0b7a4c', back='#011008', metal='gold')])
OWN = dict(denim='copper', flannel='white'); AGES = dict(new=10, mid=608, old=1430)
REAL = {n: getattr(cf, n) for n in ('pointer', 'cap', 'baton', 'window', 'weave', 'turned', 'spin', 'move', 'threads', 'rim', 'ball', 'lin')}
REAL.update(seconds=sm.seconds, words=sm.words)


def scene(face, L, minute=608, wrist=-13 / 17):
    """the scene of the loved picture, each thing with its part; the wrist at -13/17 = the flannel lies in the middle"""
    sc = sm.Scene(); n = dict(pointer=0, cap=0); inside = []; cloth = 'base' if face == 'denim' else 'flannel'
    def mark(sc, i, part, **k): [it.update(part=it.get('part', part), **k) for it in sc.items[i:]]
    def part(name, fn, **m):
        def g(sc, *a, **k): i = len(sc.items); inside.append(1); r = fn(sc, *a, **k); inside.pop(); mark(sc, i, name() if callable(name) else name, **m); return r
        return g
    def nth(w, names): n[w] += 1; return names[n[w] - 1]
    def spin(sc, k, a, *r):
        if inside: REAL['spin'](sc, k, 0, *r)
        else: mark(sc, k, 'second')
    def weave(sc, *a, **k): i = len(sc.items); k.update({'back': L['back']} if 'back' in L else {}); r = REAL['weave'](sc, *a, **k); face == 'flannel' and i == 0 and mark(sc, i, 'silk'); return r
    def move(sc, k, x, y):
        REAL['move'](sc, k, x, y)
        if face == 'denim': mark(sc, k, 'base', mark=1)
        else: mark(sc, k, 'flannel')
    def threads(sc, *a): i = len(sc.items); REAL['threads'](sc, *a); mark(sc, i, 'cord' if face == 'flannel' else 'base')
    def window(sc, words, x, y, w, h, z, frame, plate, *a, **k): old, sm.words = sm.words, lambda *a, **k: None; REAL['window'](sc, words, x, y, w, h, z, frame, L.get('plate', plate), *a, **k); sm.words = old
    cf.pointer = part(lambda: nth('pointer', ('hour', 'minute')), lambda sc, a, *r, **k: REAL['pointer'](sc, 0, *r, **k)); cf.cap = part(lambda: nth('cap', ('cap', 'top')), REAL['cap']); cf.ball = part('second', REAL['ball']); sm.seconds = part('second', lambda sc, a, *r, **k: REAL['seconds'](sc, 0, *r, **k)); sm.SD = 0
    cf.baton = part('base' if face == 'denim' else 'marks', REAL['baton'], mark=1); cf.rim = part('base' if face == 'denim' else 'rim', REAL['rim']); cf.spin, cf.weave, cf.move, cf.threads, cf.window = spin, weave, move, threads, window; cf.words = lambda *a, **k: None
    swap = {'#c96f34': L.get('thread'), '#86102b': '#d6d6d6', '#a02c44': '#e4e4e4', '#f2c880': L.get('dot')}
    if 'core' in L: swap.update({'#8494b4': L['core'][0], '#f4f7fb': L['core'][1]})
    cf.lin = lambda c: REAL['lin'](swap.get(c) or c if isinstance(c, str) else c)
    if 'dye' in L: cf.OLDER = L['dye']
    if 'silk' in L: cf.WINE = L['silk']
    if 'enamel' in L: cf.STUFF['ruby'].update(base=L['enamel'])
    if 'metal' in L:
        for q in ('', '_satin'): cf.STUFF[OWN[face] + q].update(base=METAL[L['metal']]['base'], rough=METAL[L['metal']]['rough'] + .2 * bool(q))
    if face == 'denim': cf.denim(sc, minute)
    else: cf.flannel(sc, 0, 0, wrist)
    return sc


def save(sc, face, path, shots): sc.save(path, back=sc.mats.get('back', '#050506'), exposure=cf.EXPOSURE[face], stuff=cf.STUFF, shots=shots)


def main(face, look, out):
    L = LOOKS[face][look]; os.makedirs(out, exist_ok=True); sc = scene(face, L); parts = sorted({it.get('part', 'base') for it in sc.items}); boxes = {p: box(sc, p) for p in parts if p in ('hour', 'minute', 'second', 'cap', 'top')}; shot = lambda name, part, b=FULL, **k: dict(out=name, part=part, rot=0, box=b, **k)
    S = [shot('mid', None), shot('marks', None, only='mark')] if face == 'denim' else [shot('rim', 'rim'), shot('marks', 'marks'), shot('plate', 'silk', SLOT_BOX, cast=['flannel', 'cord'])]
    if face == 'flannel' and look == 0: S += [shot('flannel', 'flannel', cast=['cord']), shot('cord', 'cord', cast=['flannel']), shot('under', 'silk'), shot('under2', 'silk', cast=['flannel', 'cord'])]
    for p, b in boxes.items(): S += [shot(p, p, b)] if p in ('cap', 'top') else [dict(out=f'{p}-{k}', part=p, rot=-k * 360 / m, box=b) for m in (4 if p == 'second' else LIT,) for k in range(m)]
    save(sc, face, os.path.join(out, 'a.npz'), S); print('##', face, look, parts, boxes, len(S), 'shots', flush=True)
    if face == 'denim':
        for k in ('new', 'old') + (('test',) if look == 0 else ()): save(scene(face, L, dict(AGES, test=1030)[k]), face, os.path.join(out, f'{k}.npz'), [shot(k, None)])
    else:
        save(scene(face, L, wrist=0.), face, os.path.join(out, 'b.npz'), [shot('silk0', 'silk')] + ([shot('silk0r', 'silk', cast=['rim'])] if look == 0 else [])); save(scene(face, L, wrist=1.), face, os.path.join(out, 'c.npz'), [shot('silk1', 'silk')])
    json.dump(dict(face=face, look=look, L=L, boxes=boxes), open(os.path.join(out, 'kit.json'), 'w'))


if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
