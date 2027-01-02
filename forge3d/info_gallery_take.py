"""info_gallery_take.py <folder> [place [fine=base0,big,oil,...]]: info_take.py for the key `collector`, and then each painted figure alone (oil0 .. oil9, oild) with a thin ragged border of the ground round it.
rest = thin outlines of the frames for the always-on view, brush0 .. brush3 = where the brush has been after each quarter of the new figure."""
import glob, json, os, sys
from math import cos, sin
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
import info_take as T

K = 8; F = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'barlowsemicondensed_700.ttf'), 119 * K)
white = lambda m: Image.merge('RGBA', [Image.new('L', m.size, 255)] * 3 + [m])


def soft(shape, near, far):
    """1 inside the shape and `near` dots round it, 0 from `far` on, with a ragged edge"""
    d = nd.distance_transform_edt(~shape) / K; r = nd.gaussian_filter(np.random.default_rng(4).normal(size=d.shape), 1.1 * K); r /= r.std(); q = np.clip((far - d + r * .45) / (far - near), 0, 1); return np.asarray(Image.fromarray((q * 255).astype(np.uint8)).resize((480, 480), Image.BOX), float) / 255


def main(root, place='.640', *more):
    T.main('collector', root, 'rest=no', 'q=88', 'side=shared', *more); X = (float(place) - .5) * 232
    for d in sorted(glob.glob(os.path.join(T.ROOT, 'forge', 'art', 'collector', '[0-9]'))):
        A = json.load(open(os.path.join(d, 'art.json'))); art = A['art']; size = 0

        def put(name, im, x, y, q=88):
            im.save(os.path.join(d, name + '.webp'), quality=q, method=6, alpha_quality=85); art[name] = [int(x), int(y), im.width, im.height, 'webp']; return os.path.getsize(os.path.join(d, name + '.webp'))
        for t in '0123456789d':
            n = 'oil' + t
            if n not in art: continue
            x, y, w, h, _ = art[n]; im = Image.open(os.path.join(d, n + '.webp')).convert('RGBA'); full = Image.new('RGBA', (480, 480)); full.paste(im, (x + 240, y + 240)); m = Image.new('L', (480 * K,) * 2); g = ImageDraw.Draw(m)
            if t == 'd': [g.ellipse([(240 - 3.94) * K, (v - 3.94) * K, (240 + 3.94) * K, (v + 3.94) * K], fill=255) for v in (234 - .14 * 108, 234 + .14 * 108)]
            else: g.text(((240 + X) * K, 234 * K), t, font=F, fill=255, anchor='mm')
            a = np.asarray(full).copy(); a[..., 3] = (a[..., 3] * soft(np.asarray(m) > 127, 1.1, 3.)).round(); size += put(n, *T.trim(Image.fromarray(a), -240, -240))
        print('figures', d[-1], size // 1024, 'KB')
        if d[-1] == '0':
            m = Image.new('L', (1920, 1920)); g = ImageDraw.Draw(m); P = [(-92, 150), (0, 150), (92, 150), (-180, 19), (180, 19), (-92, -124), (0, -124), (92, -124)]
            for x, y, w, h in [(0, 6, 260, 136)] + [(x, y, 78, 68) for x, y in P]: g.rectangle([(240 + x - w / 2) * 4, (240 - y - h / 2) * 4, (240 + x + w / 2) * 4, (240 - y + h / 2) * 4], outline=255, width=5)
            for x, y in P: g.line([((240 + x + q) * 4, (240 - y - v) * 4) for q, v in ((-17, 34), (0, 44), (17, 34))], fill=255, width=4)
            g.rectangle([(240 - 66) * 4, (240 + 56) * 4, (240 + 66) * 4, (240 + 80) * 4], fill=0)      # the date stands here
            put('rest', *T.trim(white(m.resize((480, 480), Image.LANCZOS)), -240, -240))
            r = np.random.default_rng(8); W, H = 64, 100; hit = np.full((H * 4, W * 4), 9.)      # the brush: short strokes from above to below
            for i in range(46): q = i / 46; m = Image.new('L', (W * 4, H * 4)); x, y, a, L = r.uniform(6, W - 6), 4 + (H - 8) * q + r.normal(0, 9), r.normal(.5, .5), r.uniform(14, 24); ImageDraw.Draw(m).line([((x - L * cos(a)) * 4, (y - L * sin(a)) * 4), ((x + L * cos(a)) * 4, (y + L * sin(a)) * 4)], fill=255, width=int(r.uniform(9, 14) * 4)); hit = np.where((np.asarray(m) > 0) & (hit > 5), q * 4, hit)
            for k in range(4): put(f'brush{k}', white(Image.fromarray(np.where(hit < (k + 1 if k < 3 else 99), 255, 0).astype(np.uint8)).resize((W, H), Image.LANCZOS)), 0, 0)
        json.dump(A, open(os.path.join(d, 'art.json'), 'w'))


if __name__ == '__main__': main(*sys.argv[1:])
