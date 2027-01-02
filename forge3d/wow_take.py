"""wow_take.py <scene> <kit folder of look 0> [look 1 ...]: the parts that wow_kit.py drew become the art of a face: forge/art/<key>/<look>/ + art.json (y goes DOWN here, 0,0 = the middle).
Each part: hands and riders with their lights (name-0, name-1 ...), glowing things as the difference with and without them (name, name-under), the rest as one picture."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from hero_take import change
from take import ROOT, crush as _crush, flat, half, outline, save, shadow, trim

KEY = dict(inlay='palace', lens='aperture', shell='pearlshell', tesla='lightning', lock='cipher', astro='orrery', pins='skyline', ferro='thorn', melt='mercury', quill='papergarden', velo='velodrome')
# the looks: name, ink (words, and the edge of the hands at night), soft (small words), and what a face needs of its own
L = lambda *rows, **same: [dict(zip(('n', 'ink', 'soft'), r), **same) for r in rows]
LOOKS = dict(
    inlay=[dict(n=n, ink=i, gilt=g) for n, i, g in (('White marble', '#f0c978', '#ffdf9a'), ('Black marble', '#f0c978', '#ffe3a6'), ('Rose marble', '#f6cda6', '#ffdcae'), ('Lapis', '#f0c978', '#ffe3a6'))],
    lens=L(('Black', '#f7f4ec', '#ff7a1a'), ('Silver', '#101114', '#e0242c'), ('Green', '#f7f4ec', '#ffc21a'), ('Blue', '#f7f4ec', '#39c6ff')),
    radio=L(('Amber', '#ffdf9c'), ('Green', '#d5ffd9'), ('Red', '#ffd2c4'), ('Blue hour', '#cfe6ff')),
    knot=L(('Green', '#f4e6c4', '#cdb98a'), ('White', '#1b1b20', '#55555e'), ('Plum', '#ffe3d8', '#cfa7a0'), ('Wine', '#ffe9c4', '#d9b98a')),
    shell=L(('Sunset', '#ffd9a8'), ('Rose', '#ffc6d8'), ('Blue lagoon', '#bfe9ff'), ('Gold', '#ffdf9c')),
    velo=L(('Pine', '#f4efe2', '#9fd0c4'), ('Walnut', '#f4efe2', '#f0c668'), ('Birch', '#f4efe2', '#f0c0b0'), ('Blue boards', '#f4efe2', '#ffab7a')),
    prism=L(('Black', '#ffffff'), ('Plum', '#ffffff'), ('Midnight', '#ffffff'), ('Forest', '#ffffff')),
    tesla=L(('Violet', '#e6dcff', '#cfa96a'), ('Blue', '#d6ecff', '#c3d2dc'), ('Pink', '#ffe0ef', '#e6b09c'), ('Fire', '#ffe2c4', '#e39a68')),
    pins=L(('Gold', '#ffcf5a'), ('Mint', '#7dffc8'), ('Copper', '#ffb98c'), ('Pearl', '#20160e')), ferro=[dict(n=n, ink=i, line=l) for n, i, l in (('White', '#2b2b30', '#f4f4f2'), ('Red', '#2a0a0a', '#ff5a4a'), ('Yellow', '#2b2408', '#ffd23c'), ('Blue', '#071a38', '#6fb6ff'))],
    caravan=[dict(n=n, ink='#fff1dc', line=l) for n, l in (('Desert', '#ffcf94'), ('White desert', '#fff0dc'), ('Red desert', '#ff9a66'), ('Moonlight', '#b9c8ff'))],
    astro=L(('Gold', '#f2d79a'), ('Steel', '#e8edf5'), ('Rose gold', '#f5cbb2'), ('Black', '#f2d79a')),
    pond=L(('Green', '#fff6e8', '#ffd7e6'), ('Night', '#fff6e8', '#cfe0ff'), ('Dusk', '#fff6e8', '#ffd2a8'), ('Blue', '#fff6e8', '#cfeef2')),
    aloft=[dict(n=n, ink=i, soft=s, badge=b, line=l) for n, i, s, b, l in (('Summer', '#12355b', '#e8452a', '#12355b', '#fff3e0'), ('Spring', '#2b1f63', '#2b1f63', '#2b1f63', '#ffe08a'), ('Autumn', '#fff0d6', '#f6bd3c', '#3a1c3f', '#ffe6bd'), ('Winter', '#ffffff', '#ffd873', '#13295c', '#ffffff'))],
    melt=L(('Dawn', '#f3e6ff'), ('Sea', '#dff8ff'), ('Sunset', '#ffe6d0'), ('Night', '#e6ecff')), party=L(('Pink', '#ffffff'), ('Blue', '#ffffff'), ('Green', '#ffffff'), ('Night', '#ffffff')),
    beach=[dict(n=n, ink=i, line=l) for n, i, l in (('Day', '#8a5730', '#f4dcae'), ('Pink sand', '#8f4a3c', '#ffd2d2'), ('Night', '#35dcff', '#35dcff'), ('White sand', '#8c7248', '#ffeccb'))], quill=L(('White', '#ffffff'), ('Night', '#ffffff'), ('Rose', '#ffffff'), ('Mint', '#ffffff')),
    lock=L(('Brass', '#f0cf8a'), ('Steel', '#dfe6f2'), ('Rose gold', '#f3c3a6'), ('Green vault', '#f0cf8a')))
crush = lambda im, *q: _crush(im.convert('RGBA'), *q)
NEON = dict(radio=[('#ffd9d4', '#ff1f1a'), ('#fff0cf', '#ffa51e'), ('#d6f2ff', '#22a7ff'), ('#fff0cf', '#ffa51e')])
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.float32)


def neon(core, glow, lines, box, blur=5., k=4):
    """tubes of light, drawn: lines = [(x, y0, y1, width)] with y UP; box = [x0, y0, x1, y1]. A see-through picture"""
    x0, y0, x1, y1 = box; W, H = (x1 - x0) * k, (y1 - y0) * k; m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    for x, a, b, w in lines: d.rounded_rectangle(((x - w / 2 - x0) * k, (y1 - b) * k, (x + w / 2 - x0) * k, (y1 - a) * k), w * k * .45, fill=255)
    m1 = np.asarray(m, np.float32) / 255; near = np.asarray(m.filter(ImageFilter.GaussianBlur(1.3 * k)), np.float32) / 255; far = np.asarray(m.filter(ImageFilter.GaussianBlur(blur * k)), np.float32) / 255
    halo = np.clip(near * 1.0 + far * 1.25, 0, .92); al = np.maximum(m1, halo); c = rgb(glow) * (1 - m1[..., None]) + rgb(core) * m1[..., None]; o = np.dstack([c, al * 255]); return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8), 'RGBA').resize((x1 - x0, y1 - y0), Image.LANCZOS)


def colours(im, dim=.55, lo=.30, r=233):
    """at rest: only what has colour stays, on black"""
    a = np.asarray(im.convert('RGB'), np.float32) / 255; v = a.max(2); s = (v - a.min(2)) / np.maximum(v, 1e-3); k = np.clip((s - lo) / .18, 0, 1) * np.clip((v - .10) / .15, 0, 1); y, x = np.mgrid[0:480, 0:480] - 239.5; k *= np.hypot(x, y) < r
    return Image.fromarray((np.clip(a * k[..., None] * dim, 0, 1) * 255).astype(np.uint8))


def take(scene, folders):
    import take as store; store.ALPHA = 50 if scene == 'pins' else 100; key = KEY.get(scene, scene)
    for look, src in enumerate(folders):
        K = json.load(open(os.path.join(src, 'kit.json'))); K['src'] = src; d = os.path.join(ROOT, 'forge', 'art', key, str(look)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out, lk = {}, dict(LOOKS[scene][look]); P = lambda n: os.path.join(src, n + '.png'); files = {f[:-4] for f in os.listdir(src) if f.endswith('.png')}; H = {}
        put = lambda name, im, x, y, q=88: save(im, d, name, q, out, x, y); full = lambda name, im, q=88: put(name, im, -240, -240, q); pic = lambda n: H.setdefault(n, half(P(n)))
        base = [flat(pic(f'base{n}')) for n in (0, 1, 2) if f'base{n}' in files]; [full(f'base{n}', im, QUAL.get(scene, (88, 80, 86))[1 if n else 0]) for n, im in enumerate(base)]
        for part, (x0, y0, x1, y1) in K['boxes'].items():
            if scene in ('lock', 'caravan'): continue                                              # its plate is cut from the dial
            at = (x0, -y1); lights = sorted((f for f in files if f.startswith(part + '-') and f.split('-')[1].isdigit()), key=lambda f: int(f.split('-')[1]))
            if part + '-under' in files:
                if scene == 'radio': continue
                if scene == 'tesla': continue
                im, a, b = trim(feather(shine(pic(part), pic(part + '-under')) if scene == 'prism' else own(change(pic(part), pic(part + '-under'), .035)), 8), *at); put(part, im, a, b, 90); continue
            if part == 'second' and lights: first = half(*map(P, lights)); im, a, b = trim(first, *at); put(part, im, a, b, 90)
            elif lights:
                ims = [half(P(n)) for n in lights]; first = ims[0]; _, a, b = trim(first, *at); c = first.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox()
                for n, im in enumerate(ims): put(f'{part}{n}', im.crop(c), a, b, 88)
                if part in ('hour', 'minute'): im, a, b = trim(outline(first, lk['ink'], 1.2), *at); put(part + 'night', im, a, b, 90)
            else: first = pic(part); im, a, b = trim(first, *at); put(part, im, a, b, 92)
            if part not in ('mins', 'hours', 'cap', 'knot'): im, a, b = trim(first, *at); q = shadow(im, a, b, *dict(hour=(3.4, .55), minute=(4.2, .50), second=(3.0, .42), riders=(3.0, .55)).get(part, (3.2, .55))); put(part + 'shade', q[0], q[1], q[2], 60)
        if scene in MORE: MORE[scene](K, lk, base, pic, put, full, files, look)
        if scene == 'inlay' and look > 1: twins(d, out, look)
        json.dump(dict(name=scene, looks=lk, wells=[], spots=K['spots'], art=out), open(os.path.join(d, 'art.json'), 'w')); print(key, look, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', len(out), 'pictures', flush=True)


def twins(d, out, look):
    """Palace: looks 0 and 2 have the same onyx hands, 1 and 3 the same pearl hands. One set of files"""
    import shutil; e = os.path.join(os.path.dirname(d), str(look - 2)); twin = json.load(open(os.path.join(e, 'art.json')))['art']
    for q in [q for q in out if q.startswith(('hour', 'minute', 'second', 'cap'))]: os.remove(os.path.join(d, f'{q}.{out[q][4]}')); out[q] = twin[q]; shutil.copy(os.path.join(e, f'{q}.{twin[q][4]}'), d)


def inlay(K, lk, base, pic, put, full, files, look):
    raw = lambda q: Image.open(os.path.join(K['src'], q)).convert('L'); g = np.asarray(raw('inlay-gold.png').resize((480, 480), Image.LANCZOS), np.float32) / 255; m = np.asarray(raw('inlay-map.png'), np.int32) // 20; part = lambda *q: np.asarray(Image.fromarray((np.isin(np.asarray(m), q) * 255).astype(np.uint8)).resize((480, 480), Image.LANCZOS), np.float32) / 255
    y, x = np.mgrid[0:480, 0:480] - 239.5; r = np.hypot(x, y); w = np.zeros((480, 480, 4), np.uint8); w[..., :3] = 255; w[..., 3] = np.clip(g * 1.3 - .06, 0, 1) * np.clip(214 - r, 0, 1) * 255; full('gold', Image.fromarray(w, 'RGBA'), 70)      # only the gold: the light of the wrist runs on it
    N = m.shape[0]; k = 480 / N; v, u = np.mgrid[0:N, 0:N]; far = np.hypot((u + .5) * k - 240, (v + .5) * k - 240); kind = np.array([0, 3, 1, 2, 3, 1, 0, 1, 2])[np.clip(m, 0, 8)]; kind[(far > 204) | ((far < 62) & (kind == 1))] = 0; e = np.zeros((N, N), bool); e[1:] |= kind[1:] != kind[:-1]; e[:, 1:] |= kind[:, 1:] != kind[:, :-1]      # at rest: one thin line round each flower, leaf and petal, and the hearts of the flowers
    thin = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.9)).resize((480, 480), Image.LANCZOS), np.float32) / 255; w = np.zeros((480, 480, 4), np.uint8); w[..., :3] = 255; w[..., 3] = np.clip(thin * 2.9 - .28, 0, 1) * 255; full('lines', Image.fromarray(w, 'RGBA'), 70)
    a = np.asarray(base[0], np.float32) / 255; full('night', Image.fromarray((np.clip(a * (part(5) * (r > 100) * np.clip(1 - g * 1.6, 0, 1) * .66)[..., None], 0, 1) * 255).astype(np.uint8)), 78)


def lens(K, lk, base, pic, put, full, files, look):
    y, x = np.mgrid[0:480, 0:480] - 239.5; r = np.hypot(x, y); a = np.asarray(base[0], np.float32) / 255; v = a.max(2)
    g = np.dstack([a * 255, np.clip(94.2 - r + .5, 0, 1) * 255]).astype(np.uint8); im, x0, y0 = trim(Image.fromarray(g, 'RGBA'), -240, -240); put('glass', im, x0, y0, 92)      # the glass turns with the lamp: all in it is round, only the light is not
    for n, im in enumerate(base): b = np.asarray(im, np.uint8).copy(); b[r < 92] = 0; full(f'base{n}', Image.fromarray(b), (90, 84)[n > 0])
    for part in ('mins', 'hours'):                                                    # paint: on silver the lamp made the dark ink grey. At rest all ink is light
        q = pic(part); c = np.asarray(q, np.float32).copy(); t = c[..., :3] / 255; w = np.clip(((t.max(2) - t.min(2)) / np.maximum(t.max(2), .02) - .25) / .25, 0, 1)[..., None] * (t.max(2) > .25)[..., None]; at = K['boxes'][part]
        paint = lambda ink, red: Image.fromarray(np.dstack([rgb(ink) * (1 - w) + rgb(red) * w, c[..., 3]]).astype(np.uint8), 'RGBA')
        if look == 1: im, x0, y0 = trim(paint('#121317', '#d4141f'), at[0], -at[3]); put(part, im, x0, y0, 92)
        im, x0, y0 = trim(paint('#e8eaf0', '#ff4a50') if look == 1 else q, at[0], -at[3]); put(part + 'night', im, x0, y0, 92)
    s = (v - a.min(2)) / np.maximum(v, 1e-3); eye = (r < 93) * np.clip((v - .14) / .22, 0, 1) * np.maximum(np.clip((s - .12) / .25, 0, 1), np.clip((v - .45) * 5, 0, 1)) * .58; mark = (np.abs(x) < 10) & (y < -196) & (y > -218) & (s > .35); full('night', Image.fromarray((np.clip(a * np.maximum(eye, mark * np.clip((v - .3) * 4, 0, 1))[..., None], 0, 1) * 255).astype(np.uint8)), 80)


def radio(K, lk, base, pic, put, full, files, look):
    core, glow = NEON['radio'][look]
    for part, box, lines in (('hour', [-24, 40, 24, 172], [(0, 71, 148, 5.2)]), ('minute', [-22, 40, 22, 240], [(0, 71, 228, 3.4)]), ('second', [-13, 206, 13, 232], [(0, 216.2, 222.8, 6.6)])):
        q = neon('#fff6e4' if part == 'second' else core, lk['ink'] if part == 'second' else glow, lines, box, 2.4 if part == 'second' else 5.); im, a, b = trim(q, box[0], -box[3]); put(part, im, a, b, 92)
        if part != 'second': put(part + 'night', Image.fromarray((np.asarray(im, np.float32) * (1, 1, 1, .8)).astype(np.uint8), 'RGBA'), a, b, 88)
    full('night', crush(base[0], .42, .62), 80)


def knot(K, lk, base, pic, put, full, files, look):
    t = np.linspace(0, 4 * np.pi, 5200, endpoint=False); q = 3.5 * t; r = 166 + 45 * np.cos(q) + 4 * np.cos(2 * q); P = np.stack([r * np.sin(t), -r * np.cos(t)], 1); up = np.sin(q) > 0; n = 960; v, u = np.mgrid[0:n, 0:n]; X = np.stack([(u.ravel() + .5) / 2 - 240, (v.ravel() + .5) / 2 - 240], 1); D = []
    for m in (up, ~up):                                                            # how far each point is from the line that lies on top, and from the one below
        p, d, i = P[m], np.full((n, n), 99., np.float32), np.zeros((n, n), np.int32)
        for j, (a, b) in enumerate(p): x1, y1 = int((a + 240) * 2) - 24, int((b + 240) * 2) - 24; w = np.s_[y1:y1 + 49, x1:x1 + 49]; e = np.hypot((u[w] + .5) / 2 - 240 - a, (v[w] + .5) / 2 - 240 - b); k = e < d[w]; d[w][k] = e[k]; i[w][k] = j
        D.append((d, np.sin(q[m])[i], i, p, np.gradient(P, axis=0)[m]))
    small = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((480, 480), Image.LANCZOS), np.float32) / 255
    top = small(np.clip(10.2 - D[0][0], 0, 1) * np.clip((D[0][1] - .62) / .2, 0, 1)); x0, y0 = K['boxes']['knot'][0], -K['boxes']['knot'][3]
    for k in range(3):                                                            # the pieces of the line that lie over the other one: a ball that comes below goes under them
        im = half(os.path.join(K['src'], f'knot-{k}.png')); c = np.asarray(im, np.float32).copy(); c[..., 3] *= top[240 + y0:240 + y0 + im.height, 240 + x0:240 + x0 + im.width]; full(f'over{k}', (lambda w: (w.paste(Image.fromarray(c.astype(np.uint8), 'RGBA'), (240 + x0, 240 + y0)), w)[1])(Image.new('RGBA', (480, 480))), 88)
    out = np.zeros((n, n), np.float32)
    for d, _, i, p, g in (D[1], D[0]):                                             # at rest: a tube of dark glass, only its two edges shine
        g = g / np.linalg.norm(g, axis=1, keepdims=True); on = np.abs(((X.reshape(n, n, 2) - p[i]) * g[i]).sum(2)) < .7; ok = (d < 9.) & on; lit = np.clip((X.reshape(n, n, 2) - p[i]) @ np.array([-.6, -.8]) / 8.6, -1, 1); e = np.clip((d / 8.6 - .42) / .50, 0, 1) ** 1.6; out = np.where(ok, e * (.50 + .5 * np.clip(lit * 1.3, 0, 1)), np.where((d < 11.) & on, 0, out))
    full('night', Image.fromarray(((small(out)[..., None] * rgb(('#f0c978', '#dfe6f2', '#f5bfa4', '#f0c978')[look]) * .85)).astype(np.uint8)), 84)


def shell(K, lk, base, pic, put, full, files, look):
    for h in range(1, 13):                                                            # only the lit room and its glow: the small dots of the drawing stay out
        im = change(flat(pic(f'room{h}')), base[0], .05); q = np.asarray(im, np.float32).copy(); near = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; q[..., 3] *= np.clip((near - .10) / .12, 0, 1) * .94; im, a, b = trim(Image.fromarray(q.astype(np.uint8), 'RGBA'), -240, -240); put(f'room{h}', im, a, b, 82)
    full('night', crush(base[0], .55, .5), 80)


def velo(K, lk, base, pic, put, full, files, look):
    """at rest: the two lines of the track in their own colour, and the marks of the minutes, all drawn new and even (the lamp leaves half of a line dark)"""
    y, x = np.mgrid[0:480, 0:480] - 239.5; r = np.hypot(x, y); a = np.asarray(base[0], np.float32) / 255; out = np.zeros_like(a); line = lambda q, w: np.clip(w / 2 + .5 - np.abs(r - q), 0, 1)[..., None]
    for q, w in ((162, 1.8), (189, 1.3)):
        c = a[np.abs(r - q) < .8]; c = np.median(c[np.argsort(c.max(1) - c.min(1) + c.max(1) * .5)[-len(c) // 3:]], 0); out = np.maximum(out, line(q, w) * c / c.max() * .58)
    t = np.degrees(np.arctan2(x, -y)) % 6; off = np.radians(np.minimum(t, 6 - t)) * r; hour = (np.degrees(np.arctan2(x, -y)) + 3) % 30 < 6
    mark = np.clip(np.where(hour, 1.1, .6) + .5 - off, 0, 1) * np.clip(r - 130, 0, 1) * np.clip(np.where(hour, 139.5, 135.5) - r, 0, 1); out = np.maximum(out, mark[..., None] * np.array([.62, .61, .57])); out = np.maximum(out, line(126.5, 1) * .3)
    full('night', Image.fromarray((out * 255).astype(np.uint8)), 84)


def feather(im, m=14):
    """light has no edge: it goes to nothing at the border of its picture"""
    a = np.asarray(im, np.float32).copy(); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; k = np.clip(np.minimum.reduce([x, y, w - 1 - x, h - 1 - y]) / m, 0, 1); a[..., 3] *= k * k * (3 - 2 * k); return Image.fromarray(a.astype(np.uint8), 'RGBA')


def shine(top, under, floor=0., gain=1.):
    """what gives light: only the light that came on top (change() also asks for darker spots, and on a black ground these are only dust)"""
    P, S = (np.asarray(q.convert('RGB'), np.float32) / 255 for q in (top, under)); al = np.clip(((P - S) / np.maximum(1 - S, .02)).max(2), 0, 1); c = np.clip((P - (1 - al[..., None]) * S) / np.maximum(al[..., None], .02), 0, 1); al = np.clip((al - floor) / (1 - floor) * gain, 0, 1)
    return Image.fromarray((np.dstack([c, al]) * 255 + .5).astype(np.uint8), 'RGBA')


def prism(K, lk, base, pic, put, full, files, look): full('night', colours(base[0], .62, .30, 240), 80)


def tesla(K, lk, base, pic, put, full, files, look):
    for part, (x0, y0, x1, y1) in K['boxes'].items():
        P, S = pic(part), pic(part + '-under');
        def away(k):                                                                  # the light of the bolt on the two rings: not for the night
            h, w = k.shape[:2]; yy, xx = np.mgrid[0:h, 0:w] + .5; X, Y = x0 + xx * (x1 - x0) / w, y1 - yy * (y1 - y0) / h; r = np.hypot(X, Y); off = np.abs(X); return np.where((((r > 113) & (r < 130)) & (off > (13 if part[0] == 'h' else 20))) | ((r > 193) & (off > 12)), 0, 1)
        im = shine(P, S); al = np.asarray(im.getchannel('A'), np.float32) / 255; edge = float(np.percentile(np.concatenate([al[:, :3].ravel(), al[:, -3:].ravel()]), 90))
        q, x, y = trim(feather(shine(P, S, max(edge, .30))), x0, -y1); put(part, q, x, y, 88)
        if part[-1] == '0':                                                           # the light round the bolt: it stays, while the bolts take turns
            a = np.asarray(im, np.float32).copy(); g = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(9)), np.float32); a[..., 3] = np.clip(g - edge * 255 - 6, 0, 255) * .62; w = a[..., 3:] / 255; tone = (np.asarray(P.convert('RGB'), np.float32) * w).sum((0, 1)) / w.sum(); a[..., :3] = np.clip(tone * (255 / tone.max()), 0, 255); q, x, y = trim(feather(Image.fromarray(a.astype(np.uint8), 'RGBA'), 24), x0, -y1); put(part[:-1] + 'glow', q, x, y, 82)
        if part in ('hour0', 'minute2'):                                              # at rest: only the bright thread of the bolt
            a = np.asarray(P.convert('RGB'), np.float32) / 255; k = np.clip((a.min(2) - .62) / .30, 0, 1); k[-40:] = 0; k *= away(k); q, x, y = trim(Image.fromarray((np.dstack([a, k]) * 255).astype(np.uint8), 'RGBA'), x0, -y1); put(part + 'night', q, x, y, 88)
    w = np.asarray(pic('minute2').convert('RGB'), np.float32); w = w[(w.max(2) - w.min(2)) > 60]; hue = np.median(w, 0); hue = hue / hue.max() * 255      # the small sparks round the tower: thin threads of the same light, 28 .. 86 from the middle
    for q in range(3):
        g = np.random.default_rng(31 + q); W, k = 72, 8; thread, wide = Image.new('L', (W * k, 72 * k)), Image.new('L', (W * k, 72 * k)); d, d2 = ImageDraw.Draw(thread), ImageDraw.Draw(wide)
        def run(x, y, a, n, w, deep=0):
            for i in range(n):
                b = a + g.normal(0, .40); u, v = x + 4.6 * math.sin(b), y - 4.6 * math.cos(b); t = w * (1 - .75 * i / n); d.line([x * k, y * k, u * k, v * k], fill=255, width=max(int(t * k), 3)); d2.line([x * k, y * k, u * k, v * k], fill=255, width=int(3.2 * t * k)); x, y = u, v
                if deep < 2 and i > 1 and g.random() < .42: run(x, y, a + g.choice([-1, 1]) * g.uniform(.35, .65), max(n - i - 3, 2), t * .62, deep + 1)
        run(W / 2, 68, 0, 12, 1.5); size = lambda im, r: np.asarray(im.filter(ImageFilter.GaussianBlur(r * k)).resize((W, 72), Image.LANCZOS), np.float32) / 255; core, near, far = size(thread, .12), size(wide, 1.), size(wide, 3.4)
        al = np.clip(core * 1.2 + near * .55 + far * .45, 0, 1); white = np.clip(core * 1.3, 0, 1)[..., None]; im, x, y = trim(feather(Image.fromarray(np.dstack([hue * (1 - white) + 255 * white, al * 255]).astype(np.uint8), "RGBA"), 4), -W / 2, -96); put(f'leap{q}', im, x, y, 88)
    y, x = np.mgrid[0:480, 0:480] - 239.5; r = np.hypot(x, y); t = np.arctan2(x, -y); c = np.array(rgb(lk['soft']), np.float32) / 255      # at rest: the two rings as thin even lines, twelve small balls, the edge of the tower
    k = np.maximum.reduce([np.clip(1.1 - np.abs(r - 202), 0, 1) * .34, np.clip(1.1 - np.abs(r - 120.5), 0, 1) * .34, np.clip(1.2 - np.abs(r - 28), 0, 1) * .5, np.clip(1. - np.abs(r - 17), 0, 1) * .25] + [np.clip(4.2 - np.hypot(x - 202 * math.sin(math.radians(q)), y + 202 * math.cos(math.radians(q))), 0, 1) * (.95 if q % 90 == 0 else .62) for q in range(0, 360, 30)])
    full('night', Image.fromarray((np.clip(k[..., None] * c, 0, 1) * 255).astype(np.uint8)), 86)


def lock(K, lk, base, pic, put, full, files, look):
    for n, im in enumerate(base):                                                     # the edge of the plate above and below the window: the figures go away behind it
        for name, y0, y1 in (('up', 98, 146), ('down', 98, 146)):
            b = im.crop((70, 240 - y1 if name == 'up' else 240 + y0, 410, 240 - y0 if name == 'up' else 240 + y1)).convert('RGBA'); a = np.full((y1 - y0, 340), 255, np.uint8); f = np.clip((np.arange(y1 - y0) - 5) * 90, 0, 255).astype(np.uint8); a[:] = (f[::-1] if name == 'up' else f)[:, None]; b.putalpha(Image.fromarray(a)); put(f'{name}{n}', b, -170, -y1 if name == 'up' else y0, 88)
    from PIL import ImageFont; from wow_prep import fontf; k = 4; f = fontf('outfit_600', 92 * k)
    for d in range(10):                                                               # the figures: black lacquer, with a thin light at their lower edge
        m = Image.new('L', (72 * k, 84 * k)); ImageDraw.Draw(m).text((36 * k, 42 * k), str(d), font=f, fill=255, anchor='mm'); m2 = Image.new('L', m.size); m2.paste(m, (0, int(1.3 * k))); A, B_ = (np.asarray(q, np.float32) / 255 for q in (m, m2)); y = np.linspace(0, 1, m.height)[:, None]; g = 12 + 26 * np.exp(-((y - .28) / .10) ** 2)
        al = np.maximum(A * .95, B_ * .55); c = np.where(A[..., None] > .5, (g * np.ones_like(A))[..., None] * np.array([1, .95, .88]), np.array([255, 236, 190.])); im = Image.fromarray(np.dstack([c, al * 255]).astype(np.uint8), 'RGBA').resize((72, 84), Image.LANCZOS); put(f'figure{d}', im, -36, -42, 90)
    y, x = np.mgrid[0:480, 0:480] - 239.5; q = (np.abs(x) < 178) & (np.abs(y) < 102); a = np.asarray(base[0], np.float32); a[q] = 0; full('night', crush(Image.fromarray(a.astype(np.uint8)), .30, .8), 80)


# faces with figures: where the two figures of each sheet stand (x, y, and how much higher), how large their letters are, and what stays of them at rest
CELL = dict(pins=(61.1, 81.4, 0, 188, 'self'), caravan=(62, 84, 0, 176, 'line'), beach=(62, 71, 29, 158, 'line'), ferro=(66, 84, 0, 178, 'line'), party=(58, 90, 0, 190, 'self'), quill=(67, 80, 0, 190, 'self'), melt=(72, 84, 0, 200, 'self'))


def line(d, size, ink, W=180):
    """a figure of the night: a thin bright line, with a soft light on its inner side"""
    from wow_prep import words; from scipy import ndimage as nd; k = 4; m = words([(str(d), 0, 0)], W * k, 'outfit_600', size, 0, W / 2) > .5; e = nd.distance_transform_edt(m) / k; al = m * np.clip(np.clip(2.3 - e, 0, 1) + .30 * np.exp(-e / 5.), 0, 1); c = Image.new('RGBA', (W * k,) * 2, ink); c.putalpha(Image.fromarray((al * 255).astype(np.uint8))); return c.resize((W, W), Image.LANCZOS)


QUAL = dict(inlay=(78, 60, 80), pins=(48, 32, 38), caravan=(78, 66, 80), beach=(80, 66, 80))          # base, its two side lights, figures: a field of small things needs less


def own(im, lo=.05):
    """only the thing and its shadow: the small dots of the drawing round it go"""
    a = np.asarray(im, np.float32).copy(); near = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(4)), np.float32) / 255; a[..., 3] *= np.clip((near - lo) / .07, 0, 1); return Image.fromarray(a.astype(np.uint8), 'RGBA')


def figs(scene, lk, base, pic, put):
    from scipy import ndimage as nd; X, Y, up, size, rest = CELL[scene]; yy, xx = np.mgrid[0:480, 0:480] + .5; w, h, soft = (106, 112, 22) if scene in ('melt', 'party') else (66, 80, 4) if scene == 'quill' else (84, 92, 6)
    even = 1.                                                                         # the lamp is on the left: the figures of the right place are darker. All ten must be the same
    if scene in ('pins', 'party'):
        t = [[], []]
        for q in range(5):
            p = np.asarray(flat(pic(f'fig{q}')), np.float32); far = np.abs(p - np.asarray(base[0], np.float32)).max(2) > 70
            for i in (0, 1): t[i].append(p[far & ((xx > 240) == bool(i)) & ((yy > 240) == bool(i))].max(1))
        even = float(np.percentile(np.concatenate(t[0]), 80) / np.percentile(np.concatenate(t[1]), 80)); print('light of the right figures x', round(even, 2))
    for q in range(5):
        P = flat(pic(f'fig{q}')); S = base[0]
        if even != 1.: g = np.asarray(P, np.float32); far = nd.gaussian_filter((np.abs(g - np.asarray(S, np.float32)).max(2) > 70).astype(np.float32), 1.) * ((xx > 240) & (yy > 240)); P = Image.fromarray(np.clip(g * (1 + (even - 1) * far[..., None]), 0, 255).astype(np.uint8))
        whole = change(P, S, .035); A = np.asarray(whole, np.float32); near = np.asarray(whole.getchannel('A').filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
        for i in (0, 1):
            cx, cy = 240 + (i * 2 - 1) * X, 240 - (1 - i * 2) * Y - up; mine = np.hypot((xx - cx) / X, (yy - cy) / Y); other = np.hypot((xx - (480 - cx)) / X, (yy - (480 - 2 * up - cy)) / Y); k = np.clip((other - mine) * 9 + .5, 0, 1) * np.clip((near - .05) / .07, 0, 1) * np.clip(np.minimum(np.where(xx < cx, min(w, 76), w) - np.abs(xx - cx), np.where(yy < cy, min(h, 88), h) - np.abs(yy - cy)) / np.where((xx < cx) | (yy < cy), 6, soft), 0, 1)
            a = A.copy(); a[..., 3] *= k; x0, y0 = int(cx - w), int(cy - h); im = Image.fromarray(a.astype(np.uint8), 'RGBA').crop((x0, y0, x0 + 2 * w, y0 + 2 * h)); im, x, y = trim(im, x0 - cx, y0 - cy); d = 2 * q + i; put(f'digit{d}', im, round(x, 2), round(y, 2), QUAL.get(scene, (0, 0, 86))[2])
            if rest == 'line': n, x, y = trim(line(d, size, lk.get('line', lk['ink'])), -90, -90); put(f'digit{d}night', n, x, y, 86); continue
            p, b = (np.asarray(v, np.float32) / 255 for v in (P, S)); t = p / np.maximum(b, .03); hue = lambda v: v / np.maximum(v.sum(2, keepdims=True), .05); shade = (t.max(2) < 1.03) & (np.abs(hue(p) - hue(b)).sum(2) < (.16 if scene == 'party' else .07)); g = p * (k * nd.gaussian_filter((~shade).astype(np.float32), .9) * np.clip((np.abs(p - b).max(2) - .06) / .10, 0, 1))[..., None]; v = g.max(2, keepdims=True); g = g * np.clip((v - .22) / .20, 0, 1) * .85
            n = Image.fromarray((np.dstack([g, np.clip(g.max(2) * 6, 0, 1)]) * 255).astype(np.uint8), 'RGBA').crop((x0, y0, x0 + 2 * w, y0 + 2 * h)); n, x, y = trim(n, x0 - cx, y0 - cy); scene == 'pins' or put(f'digit{d}night', n, round(x, 2), round(y, 2), 86)


def pins(K, lk, base, pic, put, full, files, look):
    """at rest the city is dark, and only the pins on the edge of each figure shine: one grey set for all looks (from the look with the lightest pins), and the face gives it a colour"""
    figs('pins', lk, base, pic, put); full('night', Image.new('RGB', (480, 480)), 60)
    if look == 3: [full(f'base{n}', im, 34 if n == 0 else 22) for n, im in enumerate(base)]      # white pins: the light one is the largest file
    if look != 1: return
    from scipy import ndimage as nd; X, Y = CELL['pins'][:2]
    for d in range(10):
        q, i = divmod(d, 2); v = np.asarray(pic(f'fig{q}').convert('RGB'), np.float32).min(2) / 255; v = v * (1.41 if i else 1); cx, cy = 240 + (i * 2 - 1) * X, 240 - (1 - i * 2) * Y; x0, y0 = int(cx - 72), int(cy - 84); v = v[y0:y0 + 168, x0:x0 + 144]
        body = nd.binary_opening(nd.gaussian_filter(v, 1.6) > .30, iterations=2); near = nd.distance_transform_edt(body); k = body * np.clip((6.4 - near) / 1.6, 0, 1); g = np.clip(v / np.percentile(v[body], 85), 0, 1) ** 1.3
        im = Image.fromarray((np.dstack([np.ones(v.shape + (3,)), k * g]) * 255).astype(np.uint8), 'RGBA'); im, x, y = trim(im, x0 - cx, y0 - cy); put(f'edge{d}', im, round(x, 2), round(y, 2), 60)


def ferro(K, lk, base, pic, put, full, files, look): figs('ferro', lk, base, pic, put)
def melt(K, lk, base, pic, put, full, files, look): figs('melt', lk, base, pic, put)
def party(K, lk, base, pic, put, full, files, look): figs('party', lk, base, pic, put)
def beach(K, lk, base, pic, put, full, files, look):
    figs('beach', lk, base, pic, put)
    a = np.asarray(change(flat(pic('sea')), base[0], .03), np.float32); P = np.asarray(flat(pic('sea')), np.float32); al = np.clip((a[..., 3] / 255 - .22) / .30, 0, 1); from scipy import ndimage as nd; yy, xx = np.mgrid[0:480, 0:480]
    top = np.argmax(al > .5, 0); deep = yy - top[None]; al = np.where(deep > 6, 1, np.where(deep < -5, 0, al)); put('sea', Image.fromarray(np.dstack([P, al * 255]).astype(np.uint8), 'RGBA'), -240, -240, 78)      # behind its front the sea hides all

def caravan(K, lk, base, pic, put, full, files, look):
    figs('caravan', lk, base, pic, put); x0, y0, x1, y1 = K['boxes']['camels']; ims = [own(change(pic(f'camels-{k}'), pic(f'camels-{k}-under'), .035)) for k in range(16)]; al = np.max([np.asarray(im.getchannel('A')) for im in ims], 0); ys, xs = np.where(al > 6); b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    for k, im in enumerate(ims): put(f'camels{k}', im.crop(b), x0 + int(b[0]), -y1 + int(b[1]), 84)


def aloft(K, lk, base, pic, put, full, files, look):
    import wow_prep, wow_prep4; land = flat(pic('land')); m = (land.width - 480) // 2; put('land', land, -240 - m, -240 - m, 88)      # wider than the dial: it moves below the balloons
    n = 480; f = wow_prep.fbm(n, 2.2, 71, 5) * .8 + wow_prep.fbm(n, 7, 72, 4) * .25; y, x = np.mgrid[0:n, 0:n] / n - .5; al = np.clip((f - .15) / 1.1, 0, 1) ** 1.2 * np.clip((.5 - np.hypot(x, y * 1.35)) / .22, 0, 1) * .62; c = np.zeros((n, n, 4), np.uint8); c[..., :3] = rgb(wow_prep4.SEASON[look]['haze']) * .4 + 153; c[..., 3] = al * 255; put('cloud', Image.fromarray(c, 'RGBA').resize((240, 240), Image.LANCZOS), -120, -120, 70)
    for q in range(6):                                                                # the night: each balloon is a lantern, bright at its edge, black where the words stand
        x0, y0, x1, y1 = K['boxes'][f'b{q}']; im = pic(f'b{q}'); a = np.asarray(im, np.float32) / 255; ys, xs = np.where(a[..., 3] > .5); cx, cy, r = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, (xs.max() - xs.min() + ys.max() - ys.min()) / 4; yy, xx = np.mgrid[0:im.height, 0:im.width]; d = np.hypot(xx - cx, yy - cy) / r
        v = a[..., :3].max(2, keepdims=True); tone = a[..., :3] / np.maximum(v, .05) * np.clip(v / np.percentile(v[a[..., 3] > .9], 80), 0, 1.1) ** 1.6; k = (.70 * np.clip((d - .87) / .12, 0, 1) ** 1.6) if q == 0 else (.66 * np.clip((d - .73) / .25, 0, 1) ** 1.6)      # thin rims: about one pixel in seven is lit
        g = np.dstack([np.clip(tone * k[..., None], 0, 1), a[..., 3]]); g, gx, gy = trim(Image.fromarray((g * 255).astype(np.uint8), 'RGBA'), x0, -y1); put(f'b{q}night', g, gx, gy, 84); sh = shadow(im, x0, -y1, 7., .42); put(f'b{q}shade', *sh, 50)
    g = np.random.default_rng(12); L = Image.new('RGB', (1920, 1920)); d = ImageDraw.Draw(L)      # the land at night: only the lamps of the farms
    for a_, b_, w in [(-176, 96, 9), (-164, 88, 6), (-186, 84, 5), (150, -168, 8), (163, -160, 5), (60, 206, 6), (-70, -205, 7), (214, 96, 4), (-60, 150, 3), (190, -40, 4), (-200, -110, 5), (120, 170, 3), (-120, 205, 3)]:
        for _ in range(w): u, v_ = a_ + g.normal(0, 7), b_ + g.normal(0, 6); r = g.choice([.55, .7, 1.0], p=[.5, .35, .15]); q = ((240 + u) * 4, (240 - v_) * 4); d.ellipse((q[0] - r * 4, q[1] - r * 4, q[0] + r * 4, q[1] + r * 4), fill=[(255, 196, 110), (255, 220, 160), (255, 170, 84)][g.integers(0, 3)])
    a = np.asarray(L.resize((480, 480), Image.LANCZOS), np.float32) + 1.6 * np.asarray(L.filter(ImageFilter.GaussianBlur(9)).resize((480, 480), Image.LANCZOS), np.float32); full('night', Image.fromarray(np.clip(a * .8, 0, 255).astype(np.uint8)), 84)


def pond(K, lk, base, pic, put, full, files, look):
    im = change(flat(pic('duck')), base[0], .02); a = np.asarray(im, np.float32).copy(); yy, xx = np.mgrid[0:480, 0:480] - 239.5; a[..., 3] *= np.clip((192 - np.hypot(xx, yy)) / 14, 0, 1) * np.clip((a[..., 3] - 5) / 9, 0, 1); im, x, y = trim(Image.fromarray(a.astype(np.uint8), 'RGBA'), -240, -240); put('duck', im, x, y, 84)      # the duck, her four little ones and their waves: they go round together
    from koi import koi; from PIL import ImageEnhance; W, P1, P2 = [((7, 68, 61), (240, 84, 30), (28, 26, 32)), ((10, 24, 56), (255, 176, 40), (20, 30, 70)), ((26, 15, 36), (255, 120, 40), (240, 60, 90)), ((11, 58, 74), (238, 70, 60), (24, 26, 34))][look]
    for i, (A, seed) in enumerate(((20, 4), (200, 21))):                               # two koi below the water: they swim round one another
        q = Image.fromarray(koi(bend=1.5, seed=seed, patch=P1, spot=P2)).convert('RGBA'); h = 148; q = q.resize((int(h * q.width / q.height), h), Image.LANCZOS).rotate(-(A + 90), Image.BICUBIC, expand=True); a = np.asarray(q, np.float32).copy(); a[..., :3] = a[..., :3] * .80 + np.array(W) * .20; a[..., 3] *= .97; q = Image.fromarray(a.astype(np.uint8), 'RGBA'); cx, cy = 47 * math.sin(math.radians(A)), -47 * math.cos(math.radians(A)); q, x, y = trim(q, cx - q.width / 2, cy - q.height / 2); put(f'koi{i}', q, round(x, 1), round(y, 1), 86); s = shadow(q, x, y, 4., .45); put(f'koi{i}shade', s[0], round(s[1], 1), round(s[2], 1), 60)
    full('night', crush(base[0], .30, .5), 76)


def astro(K, lk, base, pic, put, full, files, look):
    c = base[0].convert('RGBA'); yy, xx = np.mgrid[0:480, 0:480] - 239.5; c.putalpha(Image.fromarray((np.clip(28. - np.hypot(xx, yy), 0, 1) * 255).astype(np.uint8))); im, x, y = trim(c, -240, -240); put('cap', im, x, y, 90)      # the sun stands over the arms
    for part in ('hour', 'minute'):                                                   # at rest the planets stay what they are, only quieter
        x0, y0, x1, y1 = K['boxes'][part]; q = half(*[os.path.join(K['src'], f'{part}-{k}.png') for k in (0,)]); a = np.asarray(q, np.float32).copy(); a[..., :3] *= .72; q, x, y = trim(Image.fromarray(a.astype(np.uint8), 'RGBA'), x0, -y1); put(part + 'night', q, x, y, 86)
    full('night', crush(base[0], .26, .62), 80)


def quill(K, lk, base, pic, put, full, files, look): figs('quill', lk, base, pic, put); full('night', colours(base[0], .5, .45, 236), 80)


MORE = {n: globals()[n] for n in ('inlay', 'lens', 'radio', 'knot', 'shell', 'velo', 'prism', 'tesla', 'lock', 'pins', 'ferro', 'melt', 'party', 'beach', 'caravan', 'quill', 'aloft', 'pond', 'astro')}
if __name__ == '__main__': take(sys.argv[1], sys.argv[2:])
