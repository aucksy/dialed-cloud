"""hero_take.py <key> <kit folder of look 0> <look 1> ...: take.py for the four hero watches, and what only they need:
the soft shadow of a ball and of the fox; figures and paw prints that are pressed in snow, as see-through pictures; the views for the night."""
import json, os, sys
import numpy as np
from PIL import Image
import hero_make
from hero_make import O3, SHEET, prints
from take import METALS, ROOT, back, half, lin, outline, save, shadow, take, trim

px = lambda im: np.asarray(im.convert('RGB') if im.mode != 'RGBA' else flat_(im), np.float32) / 255
def flat_(im): o = Image.new('RGB', im.size); o.paste(im, mask=im.getchannel('A')); return o


def change(top, under, cut=.025, gain=1.):
    """What was laid on `under` to make `top`: the thinnest see-through picture that does it. The watch mixes the colours as they are written, so do we."""
    P, S = px(top), px(under); up = (P - S) / np.maximum(1 - S, .02); dn = (S - P) / np.maximum(S, .02); al = np.where(P > S, up, dn).max(2); al = np.clip((al - cut) / (1 - cut) * gain, 0, 1)[..., None]
    c = np.clip((P - (1 - al) * S) / np.maximum(al, 1e-3), 0, 1); return Image.fromarray((np.dstack([c, al]) * 255 + .5).astype(np.uint8), 'RGBA')


def only(im, keep):
    a = np.asarray(im).copy(); a[..., 3] = (a[..., 3] * keep).astype(np.uint8); return Image.fromarray(a, 'RGBA')


def ink_of(im, color, k=1.):
    c = Image.new('RGBA', im.size, color + 'ff'); a = np.asarray(im.getchannel('A'), np.float32) * k; c.putalpha(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); return c


def letter(ch, size=100, fat=1.7, k=8):
    """a figure for the night, drawn with the font of the sheet, in the same place"""
    from PIL import ImageDraw, ImageFont
    from suit_make import HERE
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', O3 + '.ttf'), size * k); m = Image.new('L', (76 * k, 104 * k), 0); g = ImageDraw.Draw(m); b = g.textbbox((0, 0), '0', font=f)
    g.text((38 * k - f.getlength(ch) / 2, 52 * k - (b[1] + b[3]) / 2), ch, font=f, fill=255, stroke_width=round(fat * k), stroke_fill=255); o = Image.new('RGBA', m.size); o.putalpha(m); return o.resize((76, 104), Image.LANCZOS)


def paws(color):
    """the paw prints of the night: flat, in one ink"""
    x, y = np.meshgrid((np.arange(1440) + .5) / 3 - 240, 240 - (np.arange(1440) + .5) / 3); d = prints(x, y, 60, 189.); a = np.clip((d / d.max() - .35) * 3, 0, 1); im = Image.fromarray((a * 255).astype(np.uint8)).resize((480, 480), Image.LANCZOS); o = Image.new('RGBA', im.size, color + 'ff'); o.putalpha(im); return o


def more(key, folders):
    yy, xx = np.mgrid[0:480, 0:480] + .5; R = np.hypot(xx - 240, yy - 240); soft = lambda lo, hi, w=3.: np.clip((R - lo) / w, 0, 1) * np.clip((hi - R) / w, 0, 1)
    for look, src in enumerate(folders):
        d = os.path.join(ROOT, 'forge', 'art', key, str(look)); K = json.load(open(os.path.join(d, 'art.json'))); out, L = K['art'], K['looks']; P = lambda n: os.path.join(src, n + '.png'); has = lambda n: os.path.exists(P(n)); put = lambda name, im, x, y, q=88: save(im, d, name, q, out, x, y); ink = L.get('ink', '#ece6d8')
        for part, b in K['boxes'].items():
            if part.startswith(('ball', 'dot')): sh = shadow(half(P(part)), b[0], -b[3], *((3.2, .62) if part[0] == 'b' else (1.4, .6))); put(part + 'shade', sh[0], sh[1], sh[2], 60)
        if 'dot0' in K['boxes']:                                                         # the small gold ball is too small to show a room in it: more gold, less dark
            b = K['boxes']['dot0']; m = np.asarray(half(P('dot0')), np.float32).copy(); m[..., :3] = np.clip(m[..., :3] * .62 + np.array([226, 178, 92]) * .42, 0, 255); im, x, y = trim(Image.fromarray(m.astype(np.uint8), 'RGBA'), b[0], -b[3]); put('dot0', im, x, y, 90)
        if key == 'pleat':                                                               # a thin hand of gold: the two lights in which it shines most
            b = K['boxes']['second']; rank = sorted((f'second-{n}' for n in range(4)), key=lambda n: -np.asarray(half(P(n)), np.float32)[..., :3].mean()); m = np.asarray(half(*map(P, rank[:2])), np.float32).copy(); c = [int(METALS[L['metal']][i:i + 2], 16) for i in (1, 3, 5)]; m[..., :3] = np.clip(m[..., :3] * .42 + np.array(c) * .68, 0, 255); m[..., 3] = np.clip(m[..., 3] * 1.5, 0, 255); im, x, y = trim(Image.fromarray(m.astype(np.uint8), 'RGBA'), b[0], -b[3]); put('second', im, x, y, 90)
        if has('sheet'):                                                                 # First Snow
            base, bare, sheet, trail = (half(P(n)) for n in ('base0', 'bare', 'sheet', 'prints')); fig = change(sheet, bare)
            for ch, (x, y) in zip('0123456789c', SHEET):
                c = fig.crop((round(240 + x - 38), round(240 - y - 52), round(240 + x + 38), round(240 - y + 52))); im, a, b = trim(c, -38, -52); put('digit' + ch, im, a, b, 92)
                o, a, b = trim(outline(letter(':' if ch == 'c' else ch), ink, 1.6), -38, -52); put(f'digit{ch}night', o, a, b, 88)
            tr = only(change(trail, base, .035, 1.05), soft(172, 210)); put('prints', tr, -240, -240, 88); put('printsnight', paws(ink), -240, -240, 80)
            b = K['boxes']['fox']; whole = half(P('fox')); sh = shadow(whole, b[0], -b[3], 4.2, .55); put('foxshade', sh[0], sh[1], sh[2], 60); a = np.asarray(whole, np.float32).copy(); a[..., :3] *= .44; im, x, y = trim(Image.fromarray(a.astype(np.uint8), 'RGBA'), b[0], -b[3]); put('foxnight', im, x, y, 84)
        json.dump(K, open(os.path.join(d, 'art.json'), 'w')); print(key, look, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', len(out), 'pictures in all', flush=True)


if __name__ == '__main__': hero_make.KIT = True; take(sys.argv[1], sys.argv[2:], q=94 if sys.argv[1] == 'firstsnow' else 90, side=88); more(sys.argv[1], sys.argv[2:])
