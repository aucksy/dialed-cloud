"""kit.py chrono|suit <dial> <look> <folder>: a watch in parts, for a real face. The dial without its hands, needles and data; each hand and each needle alone.
Writes <folder>/dial.npz (suit_draw.py draws all shots that stand in it), print-*.png (the scales of the small dials) and kit.json (where all of it stands).
A hand is drawn as it lies at 12, once for each of LIT places of the lamp: the watch fades from one to the next while the hand turns, so the light stays where it is."""
import json, os, sys
import numpy as np
import suit_make as sm
import chrono_make as cm
from PIL import Image

LIT, SWAY = 8, 20                                                                  # lights round a hand; how far the lamp goes when the wrist tilts
SAMPLE = ('SAT', '27', '84', '72', '6.4K', 'SAT 27')


class Kit:
    def __init__(s, mod): s.mod, s.part, s.wells, s.needles, s.prints, s.hands, s.shots, s.inside = mod, {}, [], [], {}, 0, [], False

    def mark(s, sc, i, name):
        for it in sc.items[i:]: it.setdefault('part', name)

    def wrap(s):
        m, o = s.mod, {}
        for n in ('hand', 'glow_hand', 'seconds', 'cap', 'needle', 'well', 'stuff', 'words', 'data'):
            if hasattr(m, n): o[n] = getattr(m, n)

        def only(name, fn):
            def g(sc, *a, **k):
                if s.inside: return fn(sc, *a, **k)
                i = len(sc.items); s.inside = True; fn(sc, *a, **k); s.inside = False; s.mark(sc, i, name() if callable(name) else name)
            return g

        def nexthand(): s.hands += 1; return ('hour', 'minute')[s.hands - 1]
        def marked(fn):                                                            # hour marks: at rest they stand alone on black
            def g(sc, *a, **k): i = len(sc.items); fn(sc, *a, **k); [it.update(mark=1) for it in sc.items[i:]]
            return g
        for n in ('stick', 'baton'):
            if hasattr(m, n): setattr(m, n, marked(getattr(m, n)))
        m.hand = only(nexthand, lambda sc, a, *r, **k: o['hand'](sc, a if s.inside == 'needle' else 0, *r, **k)); m.seconds = only('second', lambda sc, a, *r, **k: o['seconds'](sc, 0, *r, **k)); m.cap = only('cap', o['cap'])
        if 'glow_hand' in o: m.glow_hand = only(nexthand, lambda sc, a, *r, **k: o['glow_hand'](sc, 0, *r, **k))
        if 'needle' in o:
            def needle(sc, x, y, a, *r, **k):
                n = len(s.needles); i = len(sc.items); s.inside = True; o['needle'](sc, 0, 0, 0, *r, **k); s.inside = False; s.needles.append([x, -y]); s.mark(sc, i, f'needle{n}')
            m.needle = needle
        if 'well' in o:
            def well(sc, x, y, r, floor, *a, **k):
                k.setdefault('groove', 2.8); k.setdefault('amp', .14)              # at 480 dots finer rings would make a false pattern
                p, base, fume = s.prints[floor]; sc.a['P' + floor] = m.Print(p.r).on(base, fume); s.wells.append(dict(x=x, y=-y, r=r, floor=floor, **s.facts[id(p)])); o['well'](sc, x, y, r, floor, *a, **k)
            m.well = well

            def stuff(sc, name, base, prt=None, fume=None, **k):
                if prt is not None: s.prints[name] = prt, base, fume
                return o['stuff'](sc, name, base, prt, fume, **k)
            m.stuff = stuff; s.facts = {}; txt = m.Print.text

            def data(p, icon, words, ink, size=19, y=-.60, iy=.30, z=12.5, font=m.SC, soft=None): p.icon(icon, 0, p.r * iy, z, soft or ink); s.facts[id(p)] = dict(own=icon, size=size, ty=-p.r * y, iy=-p.r * iy, z=z, ink=ink, soft=soft or ink, font=font)
            m.data = data
            m.Print.text = lambda p, t, *a, **k: None if t in SAMPLE else txt(p, t, *a, **k)
        if 'words' in o: m.words = lambda sc, t, *a, **k: None if t.startswith('SAT') else o['words'](sc, t, *a, **k)


def box(sc, part, more=3):
    b = [9e9, 9e9, -9e9, -9e9]
    for it in sc.items:
        if it.get('part') == part:
            v = sc.a[it['key'] + ('V' if it['kind'] == 'mesh' else 'P')]; ox, oy = it.get('org', (0, 0)); b = [min(b[0], v[:, 0].min() + ox), min(b[1], v[:, 1].min() + oy), max(b[2], v[:, 0].max() + ox), max(b[3], v[:, 1].max() + oy)]
    return [int(np.floor(b[0] - more)), int(np.floor(b[1] - more)), int(np.ceil(b[2] + more)), int(np.ceil(b[3] + more))]


def build(kind, name, look, out):
    mod = cm if kind == 'chrono' else sm; os.makedirs(out, exist_ok=True); sm.KIT = True; K = Kit(mod); K.wrap(); sc = mod.Scene(); mod.DIALS[name](sc, look); parts = sorted({it['part'] for it in sc.items if 'part' in it}); full = [-240, -240, 240, 240]
    for n, d in enumerate((0, -SWAY, SWAY)): K.shots.append(dict(out=f'base{n}', part=None, rot=d, box=full))
    lume = any(str(n).startswith('lume_') for it in sc.items for n in np.atleast_1d(it['mat'])); K.shots.append(dict(out='night', part=None, rot=0, box=full, view='dark') if lume else dict(out='marks', part=None, rot=0, box=full, only='mark')); boxes = {}
    if 'floor' in parts: K.shots += [dict(out=f'floor{n}', part='floor', rot=d, box=full, cast=['base']) for n, d in enumerate((0, -SWAY, SWAY))]; parts = [p for p in parts if p != 'floor' and p[-1] != 'x']
    for p in parts:
        b = boxes[p] = box(sc, p); lit = p.startswith(('needle', 'digit')) and 4 or p in ('hour', 'minute', 'button', 'stone') and LIT or 1
        if p.startswith('digit') or p in ('cap', 'lamp'): K.shots.append(dict(out=p, part=p, rot=0, box=b))
        else:
            for n in range(lit if lit > 1 else 4): K.shots.append(dict(out=f'{p}-{n}', part=p, rot=-n * 360 / max(lit, 4), box=b))
        if p in ('hour', 'minute') and lume: K.shots.append(dict(out=f'{p}-night', part=p, rot=0, box=b, view='dark'))
    for w in K.wells: K.prints[w['floor']][0].im.save(os.path.join(out, f'print-{w["floor"]}.png'))
    if 'dial' in K.prints: im = K.prints['dial'][0].im; im.resize((960, 960), Image.LANCZOS).save(os.path.join(out, 'print-dial.png'))
    for s in sc.mats.get('stuff', {}).values(): s.pop('fume', None)
    sc.save(os.path.join(out, 'dial.npz'), back=sc.mats.get('back', '#050506'), stuff=sc.mats.get('stuff', {}), exposure=mod.EXPOSURE.get(name, .05 if kind == 'chrono' else 0.), shots=K.shots)
    json.dump(dict(name=name, look=look, lume=lume, wells=K.wells, needles=K.needles, boxes=boxes, print={w['floor']: K.prints[w['floor']][0].r for w in K.wells}, looks=mod.LOOKS[name][look]), open(os.path.join(out, 'kit.json'), 'w')); print(name, look, len(sc.items), 'parts', len(K.shots), 'shots', boxes)
    return sc, K


if __name__ == '__main__':
    if sys.argv[1] == 'hero': import hero_kit; hero_kit.build(sys.argv[2], int(sys.argv[3]), sys.argv[4]); sys.exit()
    build(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])
