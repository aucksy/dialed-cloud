"""mist_kit.py [look ...]: the window in the rain as a real watch face. Runs on the laptop. It uses the painter of mist.py and writes forge/art/mist/<look>/:
city = the far lights (they move with the wrist, seen only through the wiped glass), fog = the mist with its small drops, wipe0..9 = what a finger wiped (a mask),
edge0..9 = the mist that the finger pushed away and the bead at the end of each run, runner0..2 = drops that run down now."""
import json, math, os, sys
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from take import ROOT, save, trim
SRC = open(os.path.join(HERE, 'mist.py'), encoding='utf-8').read(); HEAD, REST = SRC.split("L = []; [L.extend"); NAMES = [('City rain', '#f1f4ff'), ('Tea house', '#fff2dc'), ('Neon', '#ffe9f4'), ('Grey morning', '#ffffff')]


def tone(c): c = np.clip(c, 0, None); return (np.clip(c / (1 + .16 * c), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)


def path(d, cx, cy, h=66., w=35.):
    """the way of the finger for each figure (y goes down)"""
    arc = lambda x, y, rx, ry, a0, a1, k=40: [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in np.radians(np.linspace(a0, a1, k))]
    bow = lambda p0, p1, p2, k=24: [tuple((1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)) for t in np.linspace(0, 1, k)]
    six = lambda s: [[(cx + s * (x - cx), cy + s * (y - cy)) for x, y in bow((cx + w * .50, cy - h), (cx - w * .85, cy - h * .45), (cx - w * .92, cy + h * .36)) + arc(cx, cy + h * .38, w * .92, h * .62, 182, -178, 60)]]
    return {0: lambda: [arc(cx, cy, w * .92, h, -80, 292, 60)], 1: lambda: [[(cx - 21, cy - h + 25), (cx + 6, cy - h), (cx + 3, cy + h)]],
            2: lambda: [arc(cx, cy - h * .48, w * .90, h * .52, 196, 385) + [(cx + w * .30, cy + h * .22), (cx - w * .92, cy + h), (cx + w * .98, cy + h - 1)]],
            3: lambda: [arc(cx - 3, cy - h * .52, w * .84, h * .48, 208, 442) + arc(cx - 3, cy + h * .46, w * .96, h * .54, -82, 152)],
            4: lambda: [[(cx + w * .30, cy - h), (cx - w * .98, cy + h * .36), (cx + w * 1.02, cy + h * .34)], [(cx + w * .46, cy - h * .12), (cx + w * .43, cy + h)]],
            5: lambda: [[(cx + w * .80, cy - h), (cx - w * .62, cy - h + 1), (cx - w * .78, cy - h * .10)] + arc(cx - w * .06, cy + h * .36, w * .96, h * .64, 222, 508)], 6: lambda: six(1),
            7: lambda: [[(cx - w * .90, cy - h + 1), (cx + w * .90, cy - h), (cx - w * .18, cy + h)]],
            8: lambda: [[(cx + w * (.80 if math.cos(q) > 0 else .98) * math.sin(2 * q), cy - h * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 90)]], 9: lambda: six(-1),
            ':': lambda: [[(cx, cy - 24), (cx + .5, cy - 23)], [(cx - 1, cy + 24), (cx, cy + 25)]]}[d]()


RUN = {0: [(6, 66, 78, 5.)], 1: [(3, 66, 60, 4.6)], 2: [(-30, 68, 44, 4.2), (20, 66, 84, 5.)], 3: [(2, 66, 72, 4.8)], 4: [(15, 66, 58, 4.6), (-26, 26, 40, 3.6)], 5: [(-4, 66, 88, 5.)], 6: [(4, 66, 64, 4.8), (-32, 40, 36, 3.6)], 7: [(-6, 66, 80, 5.)], 8: [(1, 66, 96, 5.2)], 9: [(-10, 64, 62, 4.8)], ':': [(0, 26, 50, 4.)]}      # the water that runs from the end of a stroke


def bead(G, x, yy, r):
    """one drop on the glass, drawn as in mist.py: the city stands on its head in it. RGBA, with its middle"""
    s, S, mist, smooth, nd = G['s'], G['Sb'], G['mist'], G['smooth'], G['nd']; k = 4; R = r * k; m = int(R * 2.4); V, U = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32); U, V = U / R, V / (R * 1.18); U = U * (1 + .28 * np.clip(-V, 0, 1) ** 2); rr = np.hypot(U, V); a = 1 - smooth(1 - 1.2 / R, 1 + .5 / R, rr); nz = np.sqrt(np.clip(1 - rr ** 2, 0, 1)); n = G['n']
    sx, sy = np.clip(x * s - U * (1.2 - .6 * nz) * 120 * s, 0, n - 1), np.clip(yy * s - V * (1.2 - .6 * nz) * 150 * s, 0, n - 1); D = np.stack([nd.map_coordinates(S[..., c], [sy, sx], order=1) for c in range(3)], -1) * 1.15 + mist * .05
    D *= (.30 + .70 * smooth(1.02, .62, rr))[..., None]; D += (.55 * smooth(.35, .95, V * .8 + .5 * nz) * smooth(1, .7, rr))[..., None] * mist; D += (1.1 * np.exp(-(((U + .34) / .20) ** 2 + ((V + .42) / .16) ** 2)))[..., None]; sh = .30 * np.exp(-np.clip(np.hypot(U, V - .16) - .9, 0, 9) ** 2 / .06) * (1 - a)
    al = a + sh; c = tone(D) * (a / np.maximum(al, 1e-3))[..., None]; im = Image.fromarray(np.dstack([c, np.clip(al, 0, 1) * 255]).astype(np.uint8), 'RGBA'); z = round((2 * m + 1) / k); return im.resize((z, z), Image.LANCZOS)


def make(look):
    d = os.path.join(ROOT, 'forge', 'art', 'mist', str(look)); os.makedirs(d, exist_ok=True); [os.remove(os.path.join(d, f)) for f in os.listdir(d)]; out = {}; put = lambda name, im, x, y, q=86: save(im, d, name, q, out, x, y)
    sys.argv = ['mist.py', os.path.join(d, 'x.png'), str(look), '960']; G = {'__name__': 'mist'}; exec(compile(HEAD, 'mist.py', 'exec'), G); s, n, B, fbm, smooth, mist, LOOK = G['s'], G['n'], G['B'], G['fbm'], G['smooth'], G['lin'](G['rgb'](G['LOOK']['mist'])), G['LOOK']; G['mist'] = mist
    fine = fbm(n, 230, 9, 2, .7); glass = B * 1.35 + .035 * mist; blur = lambda a, r: cv2.GaussianBlur(a, (0, 0), r * s); G['Sb'] = blur(G['S'], 1.2); down = lambda a, z=480: Image.fromarray(tone(a)).resize((z, z), Image.LANCZOS)
    put('city', down(glass, 540), -270, -270, 80)                                      # a little larger than the glass: it moves
    # the mist, without the time
    rest = REST.split('W = 21;')[0]; code = 'm = np.zeros((n, n), np.float32); drops = []\n' + '\n'.join(l for l in REST.split('\n') if l.startswith('for x, y0, y1, w in') or l.startswith('clear =')) + '\n' + REST[REST.index('# ---------- the mist'):]; code = code.replace('cv2.imwrite(out,', 'DONE = (').replace("C[np.hypot(u - n / 2 + .5, v - n / 2 + .5) > n / 2] = 0", ''); exec(compile("a, b = fbm(n, 14, 1, 3), fbm(n, 14, 2, 3)\n" + code, 'mist.py', 'exec'), G)
    put('fog', Image.fromarray(G['DONE'][..., ::-1]).resize((480, 480), Image.LANCZOS), -240, -240, 84)
    # the figures: a mask, and what the finger left at the edge
    Z = 200; k = 4; vv, uu = np.mgrid[0:Z * k, 0:Z * k].astype(np.float32)
    for c in list(range(10)) + [':']:
        seed = 11 + (c if c != ':' else 10); a, b = fbm(Z * k, 6, seed, 3), fbm(Z * k, 6, seed + 40, 3); m = np.zeros((Z * k,) * 2, np.uint8); mx, my = Z / 2, 80.
        for p in path(c, mx, my): cv2.polylines(m, [np.round(np.array(p) * k * 16).astype(np.int32).reshape(-1, 1, 2)], False, 255, 21 * k, cv2.LINE_AA, 4)
        m = G['look_up'](m.astype(np.float32) / 255, uu + 4.4 * a, vv + 4.4 * b); m = cv2.GaussianBlur(m, (0, 0), .9 * k); E = Image.new('RGBA', (Z, Z)); beads = []
        for x, y, l, w in RUN[c]:
            q = np.linspace(0, 1, 150)
            for t in q: X, Y, r = (mx + x + 2.6 * math.sin(t * 5 + x) * t) * k, (my + y + l * t) * k, w * (1.5 - .65 * t ** .7) * k / 2; x0, x1, y0, y1 = int(X - r - 2), int(X + r + 3), int(Y - r - 2), int(Y + r + 3); m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], np.clip(r + .5 - np.hypot(uu[y0:y1, x0:x1] - X, vv[y0:y1, x0:x1] - Y), 0, 1))
            beads.append((mx + x + 2.6 * math.sin(5 + x), my + y + l + 1, w * .98))
        g = smooth(.35, .75, m); im = Image.fromarray((g * 255).astype(np.uint8)).resize((Z, Z), Image.LANCZOS); w_ = Image.new('RGBA', (Z, Z), '#ffffff'); w_.putalpha(im); nm = 'C' if c == ':' else str(c); r_, x, y = trim(w_, -Z / 2, -80); put('wipe' + nm, r_, x, y, 90)
        dd = G['sdf'](np.clip(m, 0, 1)) / k; dark = .26 * np.exp(-((dd + 3.4) / 2.6) ** 2) * (dd < 1); lit = .42 * np.exp(-((dd + 1.3) / 1.1) ** 2) * (.6 + .4 * np.clip(a, -1, 1)); al = np.clip(dark + lit, 0, 1); col = (np.array(tone(mist * 1.25)[None][0], np.float32) * (lit / np.maximum(al, 1e-3))[..., None]); e = Image.fromarray(np.dstack([np.clip(col, 0, 255), al * 255]).astype(np.uint8), 'RGBA').resize((Z, Z), Image.LANCZOS)
        for x, y, r in beads: q = bead(G, 120 + x, 200 + y, r); e.alpha_composite(q, (int(round(x - q.width / 2)), int(round(y - q.height / 2))))
        r_, x, y = trim(e, -Z / 2, -80); put('edge' + nm, r_, x, y, 88)
    # drops that run now: each pulls a clear way behind it
    for i, (x, l, w) in enumerate(((78, 150, 4.6), (300, 120, 4.0), (408, 170, 5.2))):
        q = bead(G, x, 240, w); H = l + q.height; W = q.width; r = Image.new('RGBA', (W, H)); strip = np.asarray(down(glass).crop((x - W // 2, 200, x - W // 2 + W, 200 + H)).convert('RGB'), np.float32); yy, xx = np.mgrid[0:H, 0:W]; t = np.clip(yy / l, 0, 1); hw = w * (.18 + .62 * t ** .8); al = np.clip(hw - np.abs(xx - W / 2 + .5 - 1.6 * np.sin(yy / 23.)) + .5, 0, 1) * t ** .7 * .9 * (yy < l + q.height * .45); r = Image.fromarray(np.dstack([strip, al * 255]).astype(np.uint8), 'RGBA'); r.alpha_composite(q, (0, l)); put(f'runner{i}', r, -W / 2, -H, 88)
    name, ink = NAMES[look]; json.dump(dict(name='mist', looks=dict(n=name, ink=ink), wells=[], spots={}, art=out), open(os.path.join(d, 'art.json'), 'w')); print('mist', look, sum(os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)) // 1024, 'KB', len(out), 'pictures')


if __name__ == '__main__': [make(int(q)) for q in (sys.argv[1:] or '0123')]
