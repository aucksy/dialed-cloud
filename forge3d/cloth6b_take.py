"""cloth6b_take.py <camel|tartan|silk> <folder with the four cloud folders kit6b-<face>-<look>-*>: the pictures of cloth6b_kit.py become forge/art/<face>/<look>/ (y goes DOWN here, 0,0 = the middle)."""
import glob, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import take
from take import lin, back, trim, shadow, save, ROOT
from cloth_take import small, pic, rgb

INK = dict(champ='#ffe9c8', old='#f6e2b8', fine='#f8e4b6', gold='#fbe3b4', steel='#eef2f6', rose='#fbd9c8', deeprose='#fbd9c8', bronze='#f8e8cb')
TINT = dict(champ='#efd9b4', old='#ecc987', fine='#ecc987', gold='#ecc987', steel='#e2e6ea', rose='#eeb79d', deeprose='#eeb79d', bronze='#e9c998')   # the thin edge of a hand in the night
OWN = dict(camel='champ', tartan='old', silk='fine')
Y, X = np.mgrid[0:480, 0:480] - 239.5; RR = np.hypot(X, Y); TH = np.degrees(np.arctan2(X, -Y)) % 360
ramp = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1)
smooth = lambda t: t * t * (3 - 2 * t)


def night_hand(a, metal, w=1.15, inside=.16):
    q = 8; H, W = a.shape[:2]; m = np.asarray(Image.fromarray(a[..., 3].astype(np.float32)).resize((W * q, H * q), Image.BICUBIC)); m = nd.gaussian_filter(m, q * .35) > .5; d = nd.distance_transform_edt(m) / q; e = np.clip((w + .15 - d) * 4, 0, 1)[..., None]
    c = rgb(metal) * (e + inside * (1 - e)); o = np.dstack([c * m[..., None], m]).reshape(H, q, W, q, 4).mean((1, 3)); return np.dstack([o[..., :3] / np.maximum(o[..., 3:], 1e-4), o[..., 3]])


class Look:
    def __init__(s, face, n, src, keep=()):
        s.face, s.n, s.src = face, n, src; s.K = json.load(open(os.path.join(src, 'kit.json'))); s.L = s.K['L']; s.d = os.path.join(ROOT, 'forge', 'art', face, str(n)); os.makedirs(s.d, exist_ok=True); [os.remove(os.path.join(s.d, f)) for f in os.listdir(s.d)]; s.out = {}
        s.k = Image.open(s.P('marks')).width // 480; m = s.L.get('metal', OWN[face]); s.metal = TINT[m]; s.looks = dict(n=s.L['n'], ink=INK[m], metal=TINT[m])

    P = lambda s, f: os.path.join(s.src, f + '.png')
    get = lambda s, *f: small(*[s.P(x) for x in f], k=s.k)
    def put(s, name, im, x=-240, y=-240, q=86, a=100): take.ALPHA = a; save(im if isinstance(im, Image.Image) else pic(im), s.d, name, q, s.out, x, y); take.ALPHA = 100

    def thin(s):
        """the seconds hand is thinner than a dot of the watch: it takes the light of its brightest side and stays a clear line"""
        q = [s.get(f'second-{j}') for j in range(4)]; a = max(q, key=lambda v: (v[..., :3] * v[..., 3:]).sum()).copy(); a[..., :3] = np.maximum(a[..., :3], rgb(s.metal) * .82); a[..., 3] = np.clip(a[..., 3] * 1.5, 0, 1); return a

    def hands(s, second=True, dark=dict(hour=(3.4, .50), minute=(4.2, .45), second=(3., .36))):
        for part in ('hour', 'minute') + (('second',) if second else ()) + ('cap',):
            b_ = s.K['boxes'][part]; at = b_[0], -b_[3]; ims = {part: s.thin()} if part == 'second' else {part: s.get('cap')} if part == 'cap' else {f'{part}{j}': s.get(f'{part}-{j}') for j in range(8)}
            first = next(iter(ims.values())); b = pic(first).getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox(); x, y = at[0] + b[0], at[1] + b[1]
            for name, a in ims.items(): s.put(name, pic(a).crop(b), x, y, 88)
            if part in dark: im, x2, y2 = shadow(pic(first), *at, *dark[part]); s.put(part + 'shade', im, x2, y2, 60)
            if part in ('hour', 'minute'): s.put(part + 'night', pic(night_hand(first, s.metal)).crop(b), x, y, 88)

    def done(s):
        json.dump(dict(name=s.face, look=s.n, wells=[], looks=s.looks, art=s.out), open(os.path.join(s.d, 'art.json'), 'w')); print(s.face, s.n, s.L['n'], sum(os.path.getsize(os.path.join(s.d, f)) for f in os.listdir(s.d)) // 1024, 'KB', {q: os.path.getsize(os.path.join(s.d, f'{q}.{v[4]}')) // 1024 for q, v in s.out.items() if v[2] > 200}, flush=True)


over = lambda a: a[..., :3] * a[..., 3:]                                              # on black
ring_line = lambda r, w: np.clip(w / 2 + .5 - np.abs(RR - r), 0, 1)


def camel(s):
    """base0 = no light in the horn; lit = the ring with light all round, clear outside the ring; a soft wedge (camel.py) uncovers a part of it"""
    b, l = over(s.get('base0')), over(s.get('lit')); s.put('base0', b, q=86)
    a = ramp(RR, 184.5, 187.5); s.put('lit', np.dstack([l * (a > 0)[..., None], a]), q=84, a=60)
    m = over(s.get('marks')); w = np.clip(1 - np.abs(RR - 211) / 21, 0, 1) ** .7
    glow = np.clip(l * 1.05 - .12, 0, 1) * (w * .42)[..., None]                       # in the night the horn glows, only softly
    line = (ring_line(188.6, 1.1) * .55 + ring_line(236.6, 1.1) * .40)[..., None] * rgb(s.metal); s.put('night', np.maximum(np.maximum(m * .92, line), 0), q=88); v = glow.max(-1, keepdims=True); s.put('ember', pic(np.dstack([nd.gaussian_filter(glow / np.maximum(v, 1e-3), (3, 3, 0)), v])).resize((240, 240), Image.LANCZOS), -120, -120, q=86, a=80); s.hands()


FACES = dict(camel=camel)
if __name__ == '__main__':
    face, src = sys.argv[1:3]
    for n in range(4):
        d = sorted(glob.glob(os.path.join(src, f'kit6b-{face}-{n}-*')))
        if d: s = Look(face, n, d[0]); FACES[face](s); s.done()
