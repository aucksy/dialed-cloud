"""hero_kit.py: a hero watch (hero_make.py) in parts, for a real face. kit.py calls it: python kit.py hero <name> <look> <folder>
Writes dial.npz with all shots, kit.json, and the prints. A thing that turns lies at 12 in its pictures, once for each of 8 places of the lamp."""
import json, os
import numpy as np
from PIL import Image
import hero_make as hm
from kit import box, LIT, SWAY

FULL = [-240, -240, 240, 240]
MANY = ('hour', 'minute', 'tail', 'body', 'head')                                  # eight lights; the others: the mean of four, or one
MEAN = ('second', 'wheelmini')


def build(name, look, out):
    os.makedirs(out, exist_ok=True); hm.KIT = True; sc = hm.Scene(); hm.HERO[name](sc, look); K = sc.kit; parts = sorted({it['part'] for it in sc.items if 'part' in it}); shots, boxes = [], {}
    for n, d in enumerate((0, -SWAY, SWAY)): shots.append(dict(out=f'base{n}', part=None, rot=d, box=FULL))
    shots.append(dict(out='marks', part=None, rot=0, box=FULL, only='mark'))
    for p in parts:
        if p in ('prints', 'sheet', 'bare'): shots.append(dict(out=p, part=p, rot=0, box=FULL)); continue
        b = boxes[p] = box(sc, p); lit = LIT if p in MANY else 4 if p in MEAN else 1; cast = ['base'] if p.startswith('ball') else []
        if lit == 1: shots.append(dict(out=p, part=p, rot=0, box=b, cast=cast))
        else: shots += [dict(out=f'{p}-{n}', part=p, rot=-n * 360 / lit, box=b) for n in range(lit)]
    for w in K['wells']: Image.new('RGBA', (int(2 * w['r'] * 8),) * 2, (0, 0, 0, 0)).save(os.path.join(out, f'print-{w["floor"]}.png'))
    if 'dial' in K: K['dial'].im.resize((960, 960), Image.LANCZOS).save(os.path.join(out, 'print-dial.png'))
    st = sc.mats.get('stuff', {}); [s.pop('fume', None) for s in st.values()]; L = K['looks']; sc.save(os.path.join(out, 'dial.npz'), back='#050506', stuff=st, exposure=L.get('ex', hm.EXPOSURE[name]), shots=shots)
    json.dump(dict(name=name, look=look, lume=False, wells=K['wells'], needles=[], boxes=boxes, print={w['floor']: w['r'] for w in K['wells']}, looks=L), open(os.path.join(out, 'kit.json'), 'w')); print(name, look, len(sc.items), 'parts', len(shots), 'shots', boxes, flush=True)
