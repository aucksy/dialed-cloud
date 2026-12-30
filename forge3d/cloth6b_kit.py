"""cloth6b_kit.py <camel|tartan|silk> <look 0..3> <folder> [parts]: a loved cloth face of cloth5b_faces.py taken apart for a real watch face (30 Dec 2026).
Writes <folder>/<name>.npz (suit_draw.py in its "kit" view draws every shot that stands in it) and kit.json. A hand is drawn as it lies at 12 under eight lamps.
camel: base0 (the horn is dark), lit (the horn glows all round).  tartan: base0 (without the round middle), disc-0..5 (the middle alone, six lamps), ring, pointer-0..7.
silk: cloth0 (the wave where it starts), flat (the same threads in one colour = only light and shadow), metal (rim, marks, date plate), test (another place of the wave)."""
import json, os, sys
import numpy as np
import suit_make as sm
import cloth5b_faces as cf
from cloth5b_faces import lin, ease, noise, R0, R1
from kit import box

FULL = [-240, -240, 240, 240]; LIT = 8
METAL = {n: dict(base=b, rough=r) for n, b, r in (('steel', '#e4e8ee', .11), ('gold', '#f0c987', .10), ('rose', '#eda988', .12), ('deeprose', '#c4714f', .12), ('bronze', '#4a3120', .16))}
LOOKS = dict(
    camel=[dict(n='Camel'),
           dict(n='Grey', yarn=['#63666d', '#6f727a'], nap=['#858992', '#91959e', '#7a7e87', '#b0b4bc'], back='#1d1e22', horn=('#575459', '#29272b', '#0b0a0c'), light=('#f1ddc0', '#a98f78'), metal='steel'),
           dict(n='Navy', yarn=['#222b41', '#29334c'], nap=['#3f4a66', '#475373', '#38425c', '#646f8c'], back='#0c101a', horn=('#bf7f2c', '#7c420f', '#341706'), light=('#ffc35a', '#ff8a22'), metal='gold'),
           dict(n='Cream', yarn=['#d6c3a6', '#dfcdb2'], nap=['#eedfc8', '#f4e8d4', '#e4d3b8', '#fbf4e6'], back='#7a6850', horn=('#f0c896', '#cf9560', '#93592f'), light=('#ffd08a', '#ff9d4a'), metal='deeprose')],
    tartan=[dict(n='Evening'),
            dict(n='Forest', yarn=['#3d5c49', '#42526b', '#1c2a3d', '#cdb380'], back='#08110d', plate='#0c1712', metal='gold'),
            dict(n='Winter', yarn=['#7793ad', '#85888f', '#38414f', '#e3ebf2'], back='#10141a', plate='#151c26', metal='steel'),
            dict(n='Berry', yarn=['#79364d', '#654363', '#33182c', '#e0b09a'], back='#14070d', plate='#230c17', metal='rose')],
    silk=[dict(n='Emerald'),
          dict(n='Midnight', silk=['#06113a', '#1c429c', '#acc9f8'], back='#030716', plate='#060d28', metal='steel'),
          dict(n='Burgundy', silk=['#36040f', '#8f1433', '#f3aab0'], back='#160207', plate='#24040c', metal='gold'),
          dict(n='Champagne', silk=['#8f7048', '#d6b680', '#fff4da'], back='#4a3821', plate='#2a1b11', metal='bronze')])
OWN = dict(camel='champ', tartan='old', silk='fine')


def horn(L, glow):
    """cloth5b_faces.horn with the colours of a look. glow 0 = no light inside, 1 = the same light all round"""
    def f(k, n=2400, R=240, bars=True):
        v = (np.arange(n) + .5) / n * 2 * R - R; X, Y = np.meshgrid(v, -v); r = np.hypot(X, Y); w1, w2 = noise(31, 16, 16), noise(32, 16, 16); x, y = X + 12 * w1(X, Y), Y + 12 * w2(X, Y)
        deep = ease((noise(41, 20, 20)(x, y) + 1.0) / 2.2); mid = ease((noise(42, 11, 11)(x, y) - .0) / 1.5); fine = ease((noise(43, 4.5, 4.5)(x + 5 * w2(Y, X), y) - .7) / 1.1); grain = noise(44, 1.2, 6)(X, Y)
        dark = 1 - (1 - .82 * deep) * (1 - .84 * mid) * (1 - .5 * fine); c = [lin(h) for h in L.get('horn', ('#a85d1a', '#5e2508', '#1a0803'))]; t = dark[..., None]; col = np.where(t < .5, c[0] * (1 - 2 * t) + c[1] * 2 * t, c[1] * (2 - 2 * t) + c[2] * (2 * t - 1)) * (1 + .05 * grain[..., None])
        u = (r - R0) / (R1 - R0); edge = .45 + .55 * ease(u / .16) * ease((1 - u) / .16); g = glow * (np.exp(-((u - .52) / .30) ** 2) + .10); clear = (1 - dark) ** .8 * .92 + .08; a, b = (lin(h) for h in L.get('light', ('#ffb24a', '#ff7a1c')))
        light = a * (g * clear)[..., None] * 1.9 + b * (g * clear ** .4 * .16)[..., None]; col = col * (edge * .46)[..., None]
        srgb = lambda a: (np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype(np.uint8); one = np.full((n, n, 1), 255, np.uint8)
        return np.concatenate([srgb(col), one], -1), np.concatenate([srgb(light.clip(0, 1)), one], -1)
    return f


REAL = {n: getattr(cf, n) for n in ('hand', 'seconds', 'cap', 'baton', 'window', 'weave', 'nap', 'turned', 'spin', 'water', 'silk_colour')}


def wave(s):
    """water() of cloth5b_faces with only the phase that runs: after s = 1 it is the same picture again"""
    n1, n2, n3, w = noise(5, 36, 130), noise(8, 13, 70), noise(12, 50, 60), noise(3, 40, 80); jig_ = np.random.default_rng(1).normal(0, .032, 600)
    def f(x, y):
        y2 = y + 7 * w(x, y); d = .95 * n1(x, y2) + .24 * n2(x, y2) + .011 * y2; c = .5 + .5 * np.cos(2 * np.pi * (d + s + jig_[np.round(y / 1.15).astype(int) % 600])); amp = .72 + .28 * np.tanh(n3(x, y)); return np.clip(c ** 1.25 * amp + .10 * (.5 + .5 * np.cos(6 * np.pi * (d + s))), 0, 1)
    return f


def scene(face, L, glow=0., s=0., flat=None):
    """the scene of the loved picture, each thing with its part"""
    n = dict(hand=0, weave=0, turned=0); sc = sm.Scene(); body = dict(silk='cloth').get(face, 'base'); steel = dict(silk='metal').get(face, 'base')
    def part(name, fn, mark=0):
        def g(sc, *a, **k): i = len(sc.items); fn(sc, *a, **k); [it.update(part=it.get('part', name), mark=mark) for it in sc.items[i:]]
        return g
    def hand(sc, a, *r, **k): n['hand'] += 1; part(('hour', 'minute')[n['hand'] - 1], REAL['hand'])(sc, 0, *r, **k)
    def weave(sc, draft, warp, weft, yarns, **k):
        n['weave'] += 1; k['back'] = L.get('back', k.get('back')); i = len(sc.items); top = REAL['weave'](sc, draft, warp, weft, L.get('yarn', yarns), **k); [it.update(part='disc' if face == 'tartan' and n['weave'] == 2 else body) for it in sc.items[i:]]; return top
    def nap(sc, m, cols, *a, **k): REAL['nap'](sc, m, L.get('nap', cols), *a, **k)
    def turned(sc, *a, **k): n['turned'] += 1; part('ring' if face == 'tartan' and n['turned'] == 2 else steel, REAL['turned'])(sc, *a, **k)
    def spin(sc, i, a, *r): [it.update(part='pointer') for it in sc.items[i:]]
    def window(sc, words, x, y, w, h, z, frame, plate, ink, *a, **k): old, sm.words = sm.words, lambda *a, **k: None; part(steel, REAL['window'])(sc, words, x, y, w, h, z, frame, plate if plate == 'plate' else L.get('plate', plate), ink, *a, **k); sm.words = old
    cf.hand, cf.weave, cf.nap, cf.turned, cf.spin, cf.window = hand, weave, nap, turned, spin, window; cf.seconds = part('second', lambda sc, a, *r, **k: REAL['seconds'](sc, 0, *r, **k)); cf.cap = part('cap', REAL['cap']); cf.baton = part(steel, REAL['baton'], 1); cf.horn = horn(L, glow); cf.water = lambda shift: wave(s)
    if 'silk' in L: cf.SILK = L['silk']
    cf.silk_colour = REAL['silk_colour'] if flat is None else lambda m, x, y: np.full((*np.shape(m), 3), flat, np.float32)
    if 'metal' in L:
        for q in ('', '_satin'): cf.STUFF[OWN[face] + q].update(base=METAL[L['metal']]['base'], rough=METAL[L['metal']]['rough'] + .2 * bool(q))
    getattr(cf, face)(sc, 100 if face == 'tartan' else 0); return sc


def save(sc, face, path, shots): sc.save(path, back=sc.mats.get('back', '#050506'), exposure=cf.EXPOSURE[face], stuff=cf.STUFF, shots=shots)


def main(face, look, out, only=''):
    L = LOOKS[face][look]; os.makedirs(out, exist_ok=True); sc = scene(face, L); parts = sorted({it.get('part', 'base') for it in sc.items}); boxes = {p: box(sc, p) for p in parts if p in ('hour', 'minute', 'second', 'cap', 'pointer')}; S = []
    if face == 'silk': S += [dict(out='cloth0', part='cloth', rot=0, box=FULL, cast=['metal']), dict(out='metal', part='metal', rot=0, box=FULL, cast=['cloth']), dict(out='marks', part='metal', rot=0, box=FULL, only='mark')]
    else: S += [dict(out='base0', part=None, rot=0, box=FULL, cast=['ring', 'disc']), dict(out='marks', part=None, rot=0, box=FULL, only='mark')]
    if face == 'tartan': b = [-152, -152, 152, 152]; S += [dict(out='ring', part='ring', rot=0, box=b, cast=['disc'])] + [dict(out=f'disc-{k}', part='disc', rot=-60 * k, box=b) for k in range(6)]
    for p, b in boxes.items(): S += [dict(out=p, part=p, rot=0, box=b)] if p == 'cap' else [dict(out=f'{p}-{k}', part=p, rot=-k * 360 / m, box=b) for m in (4 if p == 'second' else LIT,) for k in range(m)]
    if only: S = [s for s in S if s['out'].split('-')[0] in only.split(',')]
    save(sc, face, os.path.join(out, 'a.npz'), S); print('##', face, look, parts, boxes, len(S), 'shots', flush=True)
    if face == 'camel': save(scene(face, L, glow=1.), face, os.path.join(out, 'b.npz'), [dict(out='lit', part=None, rot=0, box=FULL)])
    if face == 'silk' and look == 0:
        save(scene(face, L, flat=.30), face, os.path.join(out, 'b.npz'), [dict(out='flat', part='cloth', rot=0, box=FULL, cast=['metal'])]); save(scene(face, L, s=.375), face, os.path.join(out, 'c.npz'), [dict(out='test', part='cloth', rot=0, box=FULL, cast=['metal'])])
    json.dump(dict(face=face, look=look, L=L, boxes=boxes), open(os.path.join(out, 'kit.json'), 'w'))


if __name__ == '__main__': main(sys.argv[1], int(sys.argv[2]), sys.argv[3], *sys.argv[4:])
