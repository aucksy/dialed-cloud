"""logo_sheet.py <folder with the 1024 pictures (1 Name.png ...)> <out.jpg> <folder for the svg files>: the six logo ideas on one sheet, and the flat marks as SVG"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import marks
from logo_flat import draw

SIX = [('1', 'Moon Window', 'The moon comes up in a fine watch', 'moon'), ('2', 'Ginkgo', 'A golden leaf, open like a dial', 'ginkgo'), ('3', 'Noon', 'Hour, minute and second meet at twelve', 'noon'),
       ('4', 'Twelve Petals', 'Twelve hours; the gold one is now', 'twelve'), ('5', 'One Line', 'One golden line, with no start and no end', 'line'), ('6', 'The Spring', 'The blue spring that makes a watch alive', 'spring')]
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts'); font = lambda n, s: ImageFont.truetype(os.path.join(F, n + '.ttf'), s)


def svg(M, ink='#111111'):
    n = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'); O = []
    for on, k, d in M:
        c = '#fff' if on else '#000'; pts = lambda P: ' '.join(f'{n(240 + x)},{n(240 - y)}' for x, y in P)
        if k == 'disc': O.append(f'<circle cx="{n(240 + d[0])}" cy="{n(240 - d[1])}" r="{n(d[2])}" fill="{c}"/>')
        elif k == 'ring': O.append(f'<circle cx="{n(240 + d[0])}" cy="{n(240 - d[1])}" r="{n((d[2] + d[3]) / 2)}" fill="none" stroke="{c}" stroke-width="{n(d[3] - d[2])}"/>')
        elif k == 'poly': O.append(f'<polygon points="{pts(d)}" fill="{c}"/>')
        elif k == 'line': O.append(f'<polyline points="{pts(d[0])}" fill="none" stroke="{c}" stroke-width="{n(d[1])}" stroke-linecap="round" stroke-linejoin="round"/>')
        else:                                                      # a stroke that grows: its two sides and two round ends
            P = np.array(d[0], float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); w = np.linspace(d[1], d[2], len(P))[:, None] / 2; q = np.column_stack([-t[:, 1], t[:, 0]]); O.append(f'<polygon points="{pts(np.r_[P + q * w, (P - q * w)[::-1]])}" fill="{c}"/>'); O += [f'<circle cx="{n(240 + P[i][0])}" cy="{n(240 - P[i][1])}" r="{n(float(w[i][0]))}" fill="{c}"/>' for i in (0, -1)]
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 480">\n<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="480" height="480">\n' + '\n'.join(O) + f'\n</mask>\n<rect width="480" height="480" fill="{ink}" mask="url(#m)"/>\n</svg>\n'


def shape(w, h, r, k=4):
    m = Image.new('L', (w * k, h * k)); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * k - 1, h * k - 1], r * k, fill=255); return m.resize((w, h), Image.LANCZOS)


def put(S, im, x, y, r, sh=26):
    m = shape(*im.size, r); b = Image.new('L', (im.width + 160, im.height + 160)); b.paste(m, (80, 80 + sh // 2)); b = b.filter(ImageFilter.GaussianBlur(sh)).point(lambda v: v * .75); S.paste('#000', (x - 80, y - 80), b); S.paste(im, (x, y), m)


def main(src, out, vec):
    CW, CH = 1240, 900; S = Image.new('RGB', (CW * 3 + 80, CH * 2 + 60), '#131315'); g = ImageDraw.Draw(S)
    for i, (no, name, words, key) in enumerate(SIX):
        x, y = 40 + i % 3 * CW + 40, 70 + i // 3 * CH; f = os.path.join(src, f'{no} {name}.png'); im = Image.open(f).convert('RGB'); M = marks.ALL[key]; open(os.path.join(vec, f'{no} {name}.svg'), 'w').write(svg(M)); B = 640; put(S, im.resize((B, B), Image.LANCZOS), x, y, 148)
        g.text((x + 4, y + B + 44), no, font=font('outfit_300', 60), fill='#b9a27a'); g.text((x + 66, y + B + 44), name, font=font('outfit_600', 60), fill='#f6f2ea'); g.text((x + 6, y + B + 130), words, font=font('outfit_300', 34), fill='#b8b4ac')
        X = x + B + 50; w = 440; p = Image.new('RGB', (w, 250)); a = np.linspace(0, 1, 250)[:, None, None]; p = Image.fromarray((np.array([[[70, 92, 140]]]) * (1 - a) + np.array([[[28, 34, 74]]]) * a).repeat(w, 1).astype(np.uint8)); h = ImageDraw.Draw(p)
        for j, (t, c) in enumerate((('Mail', '#4285f4'), ('Dialed', 0), ('Maps', '#34a853'), ('Photos', '#f4a03a'))):
            u = 16 + j * 105; q = im.resize((92, 92), Image.LANCZOS) if not c else Image.new('RGB', (92, 92), '#f2f3f6'); c and ImageDraw.Draw(q).rounded_rectangle([28, 28, 63, 63], 10, fill=c); p.paste(q, (u, 58), shape(92, 92, 46)); h.text((u + 46, 178), t, font=font('outfit_300', 22), fill='#fff', anchor='mm')
        put(S, p, X, y, 40, 14); g.ellipse([X + 20, y + 290, X + 190, y + 460], fill='#000', outline='#3a3a3e', width=3); q = im.resize((112, 112), Image.LANCZOS); S.paste(q, (X + 49, y + 319), shape(112, 112, 56)); q = im.resize((48, 48), Image.LANCZOS); S.paste(q, (X + 250, y + 351), shape(48, 48, 24)); q = im.resize((28, 28), Image.LANCZOS); S.paste(q, (X + 340, y + 361), shape(28, 28, 14))
        ink = '#efe3cb'; S.paste(ink, (X - 14, y + 498), draw(M, 150)); g.text((X + 138, y + 573), '\u2009'.join('DIALED'), font=font('bodonimoda_400', 72), fill=ink, anchor='lm')
    S.save(out, quality=94)


if __name__ == '__main__': main(*sys.argv[1:])
