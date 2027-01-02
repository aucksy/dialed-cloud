"""logo_sheet3.py <folder with the 1024 pictures (1 Name.png ...)> <out.jpg> <folder for the svg files>: the eight watch signs on one sheet, 4 x 2, and the flat signs as SVG (from marks3.json)"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

EIGHT = [('1', 'Ten Past Ten', 'Two hands, three marks and a crown', 'ten'), ('2', 'Daybreak', 'The two hands open the night to the day', 'case'), ('3', 'Two Faces', 'One watch, a dark face and a light face', 'new'), ('4', 'The Cut', 'The time, cut out of one disc of gold', 'cut'),
         ('5', 'The Strap', 'A watch, dressed in fine striped cloth', 'strap'), ('6', 'Chronograph', 'One crown, two pushers, two small dials', 'chrono'), ('7', 'Many Faces', 'The next faces wait behind this one', 'many'), ('8', 'The Moment', 'The hand points to one light on the ring', 'bezel')]
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'); font = lambda n, s: ImageFont.truetype(os.path.join(F, n + '.ttf'), s)


MARK = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marks3.json')))


def draw(L, px, n=2048):
    im = Image.new('L', (n, n)); g = ImageDraw.Draw(im); k = n / 480
    for p in L:
        for i, r in enumerate(p): g.polygon([(n / 2 + x * k, n / 2 - y * k) for x, y in r], fill=0 if i else 255)
    return im.resize((px, px), Image.LANCZOS)


def svg(L, ink='#111111'):
    n = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'); d = ' '.join('M' + 'L'.join(f'{n(240 + x)} {n(240 - y)}' for x, y in r) + 'Z' for p in L for r in p)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480"><path fill="{ink}" fill-rule="evenodd" d="{d}"/></svg>\n'


def shape(w, h, r, k=4):
    m = Image.new('L', (w * k, h * k)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * k - 1, h * k - 1], r * k, fill=255); return m.resize((w, h), Image.LANCZOS)


def put(S, im, x, y, r, sh=26):
    m = shape(*im.size, r); b = Image.new('L', (im.width + 160, im.height + 160)); b.paste(m, (80, 80 + sh // 2)); b = b.filter(ImageFilter.GaussianBlur(sh)).point(lambda v: v * .75); S.paste('#000', (x - 80, y - 80), b); S.paste(im, (x, y), m)


def main(src, out, vec):
    CW, CH = 1240, 900; S = Image.new('RGB', (CW * 4 + 80, CH * 2 + 60), '#131315'); g = ImageDraw.Draw(S)
    for i, (no, name, words, key) in enumerate(EIGHT):
        x, y = 40 + i % 4 * CW + 40, 70 + i // 4 * CH; f = os.path.join(src, f'{no} {name}.png'); im = Image.open(f).convert('RGB'); M = MARK[key]['flat']; open(os.path.join(vec, f'{no} {name}.svg'), 'w').write(svg(M)); B = 640; put(S, im.resize((B, B), Image.LANCZOS), x, y, 148)
        g.text((x + 4, y + B + 44), no, font=font('outfit_300', 60), fill='#b9a27a'); g.text((x + 66, y + B + 44), name, font=font('outfit_600', 60), fill='#f6f2ea'); g.text((x + 6, y + B + 130), words, font=font('outfit_300', 34), fill='#b8b4ac')
        X = x + B + 50; w = 440; p = Image.new('RGB', (w, 250)); a = np.linspace(0, 1, 250)[:, None, None]; p = Image.fromarray((np.array([[[70, 92, 140]]]) * (1 - a) + np.array([[[28, 34, 74]]]) * a).repeat(w, 1).astype(np.uint8)); h = ImageDraw.Draw(p)
        for j, (t, c) in enumerate((('Mail', '#4285f4'), ('Dialed', 0), ('Maps', '#34a853'), ('Photos', '#f4a03a'))):
            u = 16 + j * 105; q = im.resize((92, 92), Image.LANCZOS) if not c else Image.new('RGB', (92, 92), '#f2f3f6'); c and ImageDraw.Draw(q).rounded_rectangle([28, 28, 63, 63], 10, fill=c); p.paste(q, (u, 58), shape(92, 92, 46)); h.text((u + 46, 178), t, font=font('outfit_300', 22), fill='#fff', anchor='mm')
        put(S, p, X, y, 40, 14); g.ellipse([X + 20, y + 290, X + 190, y + 460], fill='#000', outline='#3a3a3e', width=3); q = im.resize((112, 112), Image.LANCZOS); S.paste(q, (X + 49, y + 319), shape(112, 112, 56)); q = im.resize((48, 48), Image.LANCZOS); S.paste(q, (X + 250, y + 351), shape(48, 48, 24)); q = im.resize((28, 28), Image.LANCZOS); S.paste(q, (X + 340, y + 361), shape(28, 28, 14))
        ink = '#efe3cb'; S.paste(ink, (X - 14, y + 498), draw(M, 150)); g.text((X + 138, y + 573), '\u2009'.join('DIALED'), font=font('bodonimoda_400', 72), fill=ink, anchor='lm')
    S.save(out, quality=94)


if __name__ == '__main__': main(*sys.argv[1:])
