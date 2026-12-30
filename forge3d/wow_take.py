"""wow_take.py <scene> <kit folder of look 0> [look 1 ...]: the parts that wow_kit.py drew become the art of a face: forge/art/<key>/<look>/ + art.json (y goes DOWN here, 0,0 = the middle).
Each part: hands and riders with their lights (name-0, name-1 ...), glowing things as the difference with and without them (name, name-under), the rest as one picture."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from hero_take import change
from take import ROOT, crush as _crush, flat, half, outline, save, shadow, trim

KEY = dict(inlay='palace', lens='aperture', shell='pearlshell', tesla='lightning', lock='cipher', astro='orrery', pins='skyline', ferro='thorn', melt='mercury', quill='papergarden', velo='velodrome')
# the looks: name, ink (words, and the edge of the hands at night), soft (small words), and what a face needs of its own
L = lambda *rows, **same: [dict(zip(('n', 'ink', 'soft'), r), **same) for r in rows]
LOOKS = dict(
    inlay=L(('Taj', '#f0c978'), ('Night garden', '#f0c978'), ('Rose garden', '#f3c9a8'), ('Green palace', '#f0c978')),
    lens=L(('Black', '#f7f4ec', '#ff7a1a'), ('Silver', '#101114', '#e0242c'), ('Green', '#f7f4ec', '#ffc21a'), ('Graphite', '#f7f4ec', '#39c6ff')),
    radio=L(('Amber', '#ffdf9c'), ('Green', '#d5ffd9'), ('Red', '#ffd2c4'), ('Blue hour', '#cfe6ff')),
    knot=L(('Green', '#f4e6c4', '#cdb98a'), ('White', '#1b1b20', '#6b6a70'), ('Plum', '#ffe3d8', '#cfa7a0'), ('Wine', '#ffe9c4', '#d9b98a')),
    shell=L(('Sunset', '#ffd9a8'), ('Rose', '#ffc6d8'), ('Blue lagoon', '#bfe9ff'), ('Gold', '#ffdf9c')),
    velo=L(('Wood', '#f4efe2', '#9fd0c4'), ('Night race', '#f4efe2', '#9fb4d8'), ('Burgundy', '#f4efe2', '#f0c0b0'), ('Black', '#f4efe2', '#b9b9c4')),
    prism=L(('Black', '#ffffff'), ('Plum', '#ffffff'), ('Midnight', '#ffffff'), ('Forest', '#ffffff')),
    tesla=L(('Violet', '#e6dcff'), ('Blue', '#d6ecff'), ('Green', '#d8ffe4'), ('Fire', '#ffe2c4')),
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
    key = KEY.get(scene, scene)
    for look, src in enumerate(folders):
        K = json.load(open(os.path.join(src, 'kit.json'))); d = os.path.join(ROOT, 'forge', 'art', key, str(look)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out, lk = {}, dict(LOOKS[scene][look]); P = lambda n: os.path.join(src, n + '.png'); files = {f[:-4] for f in os.listdir(src) if f.endswith('.png')}; H = {}
        put = lambda name, im, x, y, q=88: save(im, d, name, q, out, x, y); full = lambda name, im, q=88: put(name, im, -240, -240, q); pic = lambda n: H.setdefault(n, half(P(n)))
        base = [flat(pic(f'base{n}')) for n in (0, 1, 2)]; [full(f'base{n}', im, 80 if n else 88) for n, im in enumerate(base)]
        for part, (x0, y0, x1, y1) in K['boxes'].items():
            if scene == 'lock': continue                                              # its plate is cut from the dial
            at = (x0, -y1); lights = sorted((f for f in files if f.startswith(part + '-') and f.split('-')[1].isdigit()), key=lambda f: int(f.split('-')[1]))
            if part + '-under' in files:
                if scene == 'radio': continue
                im, a, b = trim(feather(change(pic(part), pic(part + '-under'))), *at); put(part, im, a, b, 90); continue
            if part == 'second' and lights: first = half(*map(P, lights)); im, a, b = trim(first, *at); put(part, im, a, b, 90)
            elif lights:
                ims = [half(P(n)) for n in lights]; first = ims[0]; _, a, b = trim(first, *at); c = first.getchannel('A').point(lambda v: 255 if v > 2 else 0).getbbox()
                for n, im in enumerate(ims): put(f'{part}{n}', im.crop(c), a, b, 88)
                if part in ('hour', 'minute'): im, a, b = trim(outline(first, lk['ink'], 1.2), *at); put(part + 'night', im, a, b, 90)
            else: first = pic(part); im, a, b = trim(first, *at); put(part, im, a, b, 92)
            if part not in ('mins', 'hours', 'cap'): im, a, b = trim(first, *at); q = shadow(im, a, b, *dict(hour=(3.4, .55), minute=(4.2, .50), second=(3.0, .42), riders=(3.0, .55)).get(part, (3.2, .55))); put(part + 'shade', q[0], q[1], q[2], 60)
        if scene in MORE: MORE[scene](K, lk, base, pic, put, full, files, look)
        json.dump(dict(name=scene, looks=lk, wells=[], spots=K['spots'], art=out), open(os.path.join(d, 'art.json'), 'w')); print(key, look, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', len(out), 'pictures', flush=True)


def inlay(K, lk, base, pic, put, full, files, look): full('night', colours(base[0], .50), 80)


def lens(K, lk, base, pic, put, full, files, look):
    y, x = np.mgrid[0:480, 0:480] - 239.5; r = np.hypot(x, y); a = np.asarray(base[0], np.float32) / 255; v = a.max(2); eye = (r < 108) * np.clip((v - .12) / .2, 0, 1) * .55; mark = (np.abs(x) < 10) & (y < -196) & (y > -218); full('night', Image.fromarray((np.clip(a * np.maximum(eye, mark * np.clip((v - .3) * 4, 0, 1))[..., None], 0, 1) * 255).astype(np.uint8)), 80)


def radio(K, lk, base, pic, put, full, files, look):
    core, glow = NEON['radio'][look]
    for part, box, lines in (('hour', [-24, 40, 24, 172], [(0, 71, 148, 5.2)]), ('minute', [-22, 40, 22, 240], [(0, 71, 228, 3.4)]), ('second', [-13, 206, 13, 232], [(0, 216.2, 222.8, 6.6)])):
        q = neon('#fff6e4' if part == 'second' else core, lk['ink'] if part == 'second' else glow, lines, box, 2.4 if part == 'second' else 5.); im, a, b = trim(q, box[0], -box[3]); put(part, im, a, b, 92)
        if part != 'second': put(part + 'night', Image.fromarray((np.asarray(im, np.float32) * (1, 1, 1, .8)).astype(np.uint8), 'RGBA'), a, b, 88)
    full('night', crush(base[0], .42, .62), 80)


def knot(K, lk, base, pic, put, full, files, look): full('night', crush(base[0], .46, .8) if look != 1 else colours(base[0], .7, .22, 214), 80)


def shell(K, lk, base, pic, put, full, files, look):
    for h in range(1, 13):                                                            # only the lit room and its glow: the small dots of the drawing stay out
        im = change(flat(pic(f'room{h}')), base[0], .05); q = np.asarray(im, np.float32).copy(); near = np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(5)), np.float32) / 255; q[..., 3] *= np.clip((near - .10) / .12, 0, 1) * .94; im, a, b = trim(Image.fromarray(q.astype(np.uint8), 'RGBA'), -240, -240); put(f'room{h}', im, a, b, 82)
    full('night', crush(base[0], .55, .5), 80)


def velo(K, lk, base, pic, put, full, files, look):
    y, x = np.mgrid[0:480, 0:480] - 239.5; r = np.hypot(x, y); a = np.asarray(base[0], np.float32) / 255; v, s = a.max(2), a.max(2) - a.min(2); k = ((np.abs(r - 189) < 3) | (np.abs(r - 162) < 3)) * np.clip((s - .40) / .15, 0, 1) * .8 + ((r < 143) & (r > 126)) * np.clip((a.min(2) - .60) / .2, 0, 1) * .75; full('night', Image.fromarray((np.clip(a * np.clip(k, 0, 1)[..., None], 0, 1) * 255).astype(np.uint8)), 80)


def feather(im, m=14):
    """light has no edge: it goes to nothing at the border of its picture"""
    a = np.asarray(im, np.float32).copy(); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; k = np.clip(np.minimum.reduce([x, y, w - 1 - x, h - 1 - y]) / m, 0, 1); a[..., 3] *= k * k * (3 - 2 * k); return Image.fromarray(a.astype(np.uint8), 'RGBA')


def prism(K, lk, base, pic, put, full, files, look): full('night', colours(base[0], .62, .30, 240), 80)


def tesla(K, lk, base, pic, put, full, files, look):
    for part, (x0, y0, x1, y1) in K['boxes'].items():                                 # at rest: only the bright thread of the bolt
        a = np.asarray(change(pic(part), pic(part + '-under')), np.float32) / 255; k = np.clip((a[..., 3] - .62) / .30, 0, 1); im, x, y = trim(Image.fromarray((np.dstack([a[..., :3], k]) * 255).astype(np.uint8), 'RGBA'), x0, -y1); put(part + 'night', im, x, y, 88)
    full('night', crush(base[0], .16, .75), 80)


def lock(K, lk, base, pic, put, full, files, look):
    for n, im in enumerate(base):                                                     # the edge of the plate above and below the window: the figures go away behind it
        for name, y0, y1 in (('up', 98, 146), ('down', 98, 146)):
            b = im.crop((70, 240 - y1 if name == 'up' else 240 + y0, 410, 240 - y0 if name == 'up' else 240 + y1)).convert('RGBA'); a = np.full((y1 - y0, 340), 255, np.uint8); f = np.clip((np.arange(y1 - y0) - 5) * 90, 0, 255).astype(np.uint8); a[:] = (f[::-1] if name == 'up' else f)[:, None]; b.putalpha(Image.fromarray(a)); put(f'{name}{n}', b, -170, -y1 if name == 'up' else y0, 88)
    from PIL import ImageFont; from wow_prep import fontf; k = 4; f = fontf('outfit_600', 92 * k)
    for d in range(10):                                                               # the figures: black lacquer, with a thin light at their lower edge
        m = Image.new('L', (72 * k, 84 * k)); ImageDraw.Draw(m).text((36 * k, 42 * k), str(d), font=f, fill=255, anchor='mm'); m2 = Image.new('L', m.size); m2.paste(m, (0, int(1.3 * k))); A, B_ = (np.asarray(q, np.float32) / 255 for q in (m, m2)); y = np.linspace(0, 1, m.height)[:, None]; g = 12 + 26 * np.exp(-((y - .28) / .10) ** 2)
        al = np.maximum(A * .95, B_ * .55); c = np.where(A[..., None] > .5, (g * np.ones_like(A))[..., None] * np.array([1, .95, .88]), np.array([255, 236, 190.])); im = Image.fromarray(np.dstack([c, al * 255]).astype(np.uint8), 'RGBA').resize((72, 84), Image.LANCZOS); put(f'figure{d}', im, -36, -42, 90)
    y, x = np.mgrid[0:480, 0:480] - 239.5; q = (np.abs(x) < 178) & (np.abs(y) < 102); a = np.asarray(base[0], np.float32); a[q] = 0; full('night', crush(Image.fromarray(a.astype(np.uint8)), .30, .8), 80)


MORE = {n: globals()[n] for n in ('inlay', 'lens', 'radio', 'knot', 'shell', 'velo', 'prism', 'tesla', 'lock')}
if __name__ == '__main__': take(sys.argv[1], sys.argv[2:])
