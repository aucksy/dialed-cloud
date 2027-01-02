"""info_take.py <key> <folder> [<option>=<value> ...]: the pictures of info_parts.py become forge/art/<key>/<look>/*.webp + art.json (y goes DOWN here, 0,0 = the middle).
All parts*.json below the folder are read; a larger picture wins over a smaller one. Light is added up as light, 480 dots wide at the end.
  side=shared   the lamps from the side (base1, base2) are kept once for all looks, as soft shade and light over base0, half as large (side1, side2). side=full: three whole grounds a look (much larger)
  rest=edges    always-on: only the thin edges of the openings of a clear ground. rest=crush: the ground with its lights off. rest=no
  q=88          quality; q.earth=78 for one picture (a clear ground: 86 is enough)
  on.clouds=earth   thin things that lie over another picture: they cover as much as in the drawing
  tint.earth=.91,1,1.09   the colour that the glass before it gives      crop.earth=250   nothing higher or lower than this (a picture that only slides sideways)
  fine=base0,earth  these keep their fine texture (sharper way to 480 dots; without it a third of the texture is lost). fine.earth=.6: how much is given back on top (0 = only the sharper way; .3 without it). Names without their figures work too. thin=clouds: a fine picture whose texture is in how much it covers
  dark=.45 blur=4   the shadow of the hands
  soft=card,stones  a layer drawn with w=(0, -1, 1): its side lamps as soft shade, once for all looks (card1side, card2side) | skip=beamon,beamoff   pictures that another script takes"""
import glob, json, os, sys
import numpy as np
from PIL import Image
from take import lin, back, trim, shadow, outline, crush, ROOT

pic = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))


def load(P):
    """light (linear, times alpha) and alpha, 1 dot = 1 unit"""
    f, px = P; k = px // 480; a = np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255; a = np.dstack([lin(a[..., :3]) * a[..., 3:], a[..., 3]]); H, W = a.shape[0] // k, a.shape[1] // k; return a[:H * k, :W * k].reshape(H, k, W, k, 4).mean((1, 3))


def fine(P, more, thin=False):
    """as load, but the fine texture stays: Lanczos and not the mean of each box, and then `more` of what a small blur would take away (on the picture as the eye sees it, never on the edge of a clear part)"""
    from scipy import ndimage as nd
    m = load(P); H, W = m.shape[:2]; f, px = P; k = px // 480; a = np.asarray(Image.open(f).convert('RGBA'), np.float32)[:H * k, :W * k] / 255; v = a[..., 3]; p = a[..., :3] * v[..., None]
    q = np.stack([np.asarray(Image.fromarray(c).resize((W, H), Image.LANCZOS)) for c in (*np.moveaxis(p, 2, 0), v)], -1); c = q[..., :3] / np.maximum(q[..., 3:], .02); w = m[..., 3]; far = lambda z: nd.gaussian_filter(z, .9)
    soft = np.stack([far(c[..., i] * w) for i in range(3)], -1) / np.maximum(far(w), .02)[..., None]; c = np.clip(c + more * (c - soft), 0, 1); keep = (nd.minimum_filter(w, 3) > .02)[..., None]
    if thin: v = np.clip(q[..., 3] + more * (q[..., 3] - far(q[..., 3])), 0, 1)[..., None]; return np.dstack([lin(c) * v, v])
    return np.dstack([np.where(keep, lin(c) * m[..., 3:], m[..., :3]), m[..., 3]])


def plain(a, glass=False, B=None):
    """back to a picture with true transparency. B = the light of the picture that lies behind it: then a thin cloud covers as much on the watch as in the drawing. glass: thin glass (little alpha) darkens the light behind it as much as real glass does, although the watch mixes colours and not light"""
    c, v = a[..., :3], a[..., 3:]; col = back(c / np.maximum(v, 1e-4))
    if B is not None: b = back(B[..., :3]); T = back(c + (1 - v) * B[..., :3]); q = col - b; al = np.where(np.abs(q.sum(-1, keepdims=True)) > .25, ((T - b) * q).sum(-1, keepdims=True) / np.maximum((q * q).sum(-1, keepdims=True), 1e-4), v); return np.dstack([col, al]).clip(0, 1)
    if not glass: return np.dstack([col, v]).clip(0, 1)
    t = v < .9; al = np.where(t, 1 - (1 - np.minimum(v, .999)) ** (1 / 2.2), v); col = np.where(t, back(c) / np.maximum(al, 1e-3), back(c / np.maximum(v, 1e-4))); return np.dstack([col, al]).clip(0, 1)


def shade_of(base, a):
    """what a lamp from the side changes, as black and white with alpha, half as large"""
    v = np.minimum(base[..., 3], a[..., 3]); f = lambda q: back((q[..., :3] @ np.array([.3, .59, .11], np.float32)) / np.maximum(q[..., 3], .02)); A, B = f(a), f(base); al = np.where(A > B, np.clip((A - B) / np.maximum(1 - B, .05), 0, 1), np.clip(1 - A / np.maximum(B, .03), 0, 1)) * (v > .9) * v; g = np.dstack([(A > B) * al] * 3 + [al]); h = g.reshape(240, 2, 240, 2, 4).mean((1, 3)); return pic(np.dstack([h[..., :3] / np.maximum(h[..., 3:], 1e-3), h[..., 3]]))


def main(key, root, *opt):
    O = dict(side='shared', rest='edges', q='88', dark='.45', blur='4'); O.update(o.split('=', 1) for o in opt); looks = {}
    for j in sorted(glob.glob(os.path.join(root, '**', 'parts*.json'), recursive=True), key=lambda j: json.load(open(j))['px']):
        J = json.load(open(j)); L = looks.setdefault(J['look'], dict(pics={}, J=dict(turn={}, away=[]))); L['J'].update({k: v for k, v in J.items() if v and k != 'pics'}); L['pics'].update({n: (os.path.join(os.path.dirname(j), n + '.png'), J['px'], b) for n, b in J['pics'].items()})
    for n, L in sorted(looks.items()):
        P, J = L['pics'], L['J']; d = os.path.join(ROOT, 'forge', 'art', key, str(n)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out = {}; get = lambda f: load(P[f][:2])

        def put(name, im, x, y):
            q = int(O.get('q.' + name.rstrip('0123456789'), O.get('q.' + name, O['q']))); im.save(os.path.join(d, name + '.webp'), quality=q, method=6, alpha_quality=int(O.get('aq', 90)), exact=False); out[name] = [int(x), int(y), im.width, im.height, 'webp']

        def cut(name, a, extra=None):
            b = list(P[name][2]['box']); on = O.get('on.' + name)
            if O.get('tint.' + name): a = a * np.array([float(q) for q in O['tint.' + name].split(',')] + [1.], np.float32) ** np.array([2.2, 2.2, 2.2, 1], np.float32)
            o = plain(a, name[:4] == 'base', best(on) if on else None)
            if O.get('crop.' + name): q = round(b[3] - float(O['crop.' + name])); o = o[q:len(o) - q]; b[3] -= q
            im = pic(o); c = P[name][2]['clear']; x, y = round(b[0]), round(-b[3])
            if not c: return put(name, im.convert('RGB'), x, y)
            if im.size[0] < 480: im, x, y = trim(im, x, y)
            put(name, im, x, y)
        def best(name):
            stem = name.rstrip('0123456789'); on = O.get('fine', '').split(','); return fine(P[name][:2], float(O.get('fine.' + name, O.get('fine.' + stem, .3))), stem in O.get('thin', '').split(',')) if name in on or stem in on else get(name)
        base = get('base0') if 'base0' in P else None
        for name in P:
            stem = name.rstrip('0123456789')
            if name in O.get('skip', '').split(',') or stem in O.get('soft', '').split(',') and name != stem: continue
            if name.endswith('.on') or name == 'ground' or stem in J['turn'] or name in ('base1', 'base2') and O['side'] == 'shared': continue
            cut(name, best(name))
        if O['side'] == 'shared' and n == 0 and 'base1' in P:
            for k in (1, 2):
                a, b = get(f'base{k}'), base; v = base[..., 3]; f = lambda q: back((q[..., :3] @ np.array([.3, .59, .11], np.float32)) / np.maximum(q[..., 3], .02)); A, B = f(a), f(b); up = np.clip((A - B) / np.maximum(1 - B, .05), 0, 1); dn = np.clip(1 - A / np.maximum(B, .03), 0, 1); al = np.where(A > B, up, dn) * (v > .9) * v; g = np.dstack([(A > B) * 1.] * 3 + [al]); g[..., :3] *= al[..., None]
                h = g.reshape(240, 2, 240, 2, 4).mean((1, 3)); put(f'side{k}', pic(np.dstack([h[..., :3] / np.maximum(h[..., 3:], 1e-3), h[..., 3]])), -240, -240)
        for s in [q for q in O.get('soft', '').split(',') if q and n == 0 and q + '1' in P]:
            def full(name):
                a, b = get(name), P[name][2]['box']; o = np.zeros((480, 480, 4), np.float32); x, y = round(b[0]) + 240, 240 - round(b[3]); h, w = min(480 - y, len(a)), min(480 - x, a.shape[1]); o[y:y + h, x:x + w] = a[:h, :w]; return o
            for k in '12': put(f'{s}{k}side', shade_of(full(s), full(s + k)), -240, -240)
        if O['rest'] == 'crush': put('rest', crush(pic(plain(base, True))), -240, -240)
        if O['rest'] == 'edges':
            from scipy import ndimage as nd
            q = 4; m = np.asarray(Image.fromarray((base[..., 3] > .9).astype(np.float32)).resize((480 * q,) * 2, Image.BICUBIC)) > .5; e = np.clip(1.3 - np.abs(nd.distance_transform_edt(m) / q - 1.), 0, 1) * m; e = e.reshape(480, q, 480, q).mean((1, 3)); y, x = np.mgrid[:480, :480] - 239.5; e *= np.hypot(x, y) < 236; im, x, y = trim(pic(np.dstack([np.ones((480, 480, 3)), e])), -240, -240); put('rest', im, x, y)
        for name in J.get('away') or []:
            if name + '.on' not in P: continue
            g, o = (back(get(f)[..., :3]).mean(-1) for f in ('ground' if 'ground' in P else 'base0', name + '.on')); al = np.clip(1 - o / np.maximum(g, .02) - .015, 0, 1); im, x, y = trim(pic(np.dstack([al * 0] * 3 + [al])), -240, -240); put(name + 'shade', im, x, y)
        for p, k in J['turn'].items():
            if (f'{p}0' if k > 1 else p) not in P: continue                  # this look was drawn without it: it takes the one of another look
            ims = [get(f'{p}{i}' if k > 1 else p) for i in range(k)]; b = P[f'{p}0' if k > 1 else p][2]['box']; m = pic(plain(ims[0])); q = m.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); x, y = b[0] + q[0], -b[3] + q[1]
            for i, a in enumerate(ims): put(f'{p}{i}' if k > 1 else p, pic(plain(a)).crop(q), x, y)
            put(p + 'shade', *shadow(m, b[0], -b[3], float(O['blur']), float(O['dark']))); put(p + 'night', outline(m, '#e8eaee', 1.6).crop(q), x, y)
        json.dump(dict(name=key, look=n, wells=[], looks={}, at=J.get('at'), art=out), open(os.path.join(d, 'art.json'), 'w')); S = {f: os.path.getsize(os.path.join(d, f + '.webp')) // 1024 for f in out}; print(key, n, sum(S.values()), 'KB', S, flush=True)


if __name__ == '__main__': main(*sys.argv[1:])
