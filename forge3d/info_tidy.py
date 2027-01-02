"""info_tidy.py <key> <what> ...: the last touch on pictures of info_take.py, before the face is written.
  shade=<name>:x0,x1,y0,y1[/more fields][:less]   a shadow lives only inside this field (y up), soft at its edge; a weak grain is taken away
  near=<n>:<less>                    each shadow of the face lives only n around its own part
  sharp=<name>:percent,look,k         clearer threads; in this look the darkest dots are lifted by k
  soft=<name>:n                      its upper n rows fade in (it hangs from another part)
  right=<name>:x                     nothing left of x
  above=<name>:y                     nothing of this picture below y (it stands behind a shelf)"""
import json, os, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key, *do = sys.argv[1:]


def near(q):
    t = q.split('=')[0] == 'near'; v = q.partition('=')[2].split(':') if t else [0, 0]
    return t, float(v[0]), v[1]


for look in sorted(os.listdir(os.path.join(ROOT, 'forge', 'art', key))):
    d = os.path.join(ROOT, 'forge', 'art', key, look); J = json.load(open(os.path.join(d, 'art.json')))
    for q in [f'shade={k}:{b[0] - n},{b[0] + b[2] + n},{-b[1] - b[3] - n},{-b[1] + n}:{less}' if t else q for q in do for t, n, less in [near(q)] for k, b in ([(k, J['art'][k[:-5]]) for k in list(J['art']) if k.endswith('shade') and k[:-5] in J['art']] if t else [(0, 0)])]:
        how, _, r = q.partition('='); name, v = r.split(':', 1)
        if name not in J['art']: continue
        x, y, w, h, kind = J['art'][name]; f = os.path.join(d, name + '.webp'); im = Image.open(f).convert('RGBA'); a = np.asarray(im, np.float32).copy(); X, Y = np.arange(w) + x + .5, -(np.arange(h) + y + .5)
        if how == 'sharp':
            from PIL import ImageFilter
            s, n, dark = [float(t) for t in v.split(',')]; q = im.convert('RGB').filter(ImageFilter.UnsharpMask(1.0, int(s), 0)); b = np.asarray(q, np.float32)
            if int(look) == n: t = b.max(-1, keepdims=True); b = b * (1 + dark * np.exp(-t / 30))
            Image.fromarray(b.clip(0, 255).astype(np.uint8)).save(f, quality=90, method=6); continue
        if how == 'shade':
            v, _, less = v.partition(':'); e = lambda t: np.clip(t / 8, 0, 1); m = np.max([(e(X - x0) * e(x1 - X))[None] * (e(Y - y0) * e(y1 - Y))[:, None] for x0, x1, y0, y1 in ([float(t) for t in r.split(',')] for r in v.split('/'))], 0); from PIL import ImageFilter; a[..., 3] = np.asarray(im.getchannel('A').filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1)), np.float32); a[..., 3] = np.clip(a[..., 3] - float(less or 4), 0, 255) * m; a[..., :3] = 0
        elif how == 'soft': a[..., 3] *= np.clip((np.arange(h) - 1) / float(v), 0, 1)[:, None]
        elif how == 'right': a[..., 3] *= np.clip((X - float(v)) / 2, 0, 1)[None]
        else: a[Y < float(v), :, 3] = 0
        im = Image.fromarray(a.astype(np.uint8)); b = im.getchannel('A').point(lambda t: 255 if t > 2 else 0).getbbox()
        if not b: print('empty', name); continue
        im.crop(b).save(f, quality=86, method=6, alpha_quality=90); J['art'][name] = [x + b[0], y + b[1], b[2] - b[0], b[3] - b[1], kind]
    json.dump(J, open(os.path.join(d, 'art.json'), 'w'))
print(key, 'tidy')
