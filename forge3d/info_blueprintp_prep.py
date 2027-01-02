"""Blueprint: the paper in four colours, and the drawing in pieces: out/line_<piece>.png = how much ink (grey, 1920 wide, the whole dial). The wheels stand alone so that they can turn.   python info_blueprintp_prep.py <look> <folder>"""
import os, sys
_h = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _h); _s = open(os.path.join(_h, 'info_blueprint2_prep.py'), encoding='utf8').read(); a = 'np.array([.32, .50, .72])'; assert _s.count(a) == 1
b = 'soft_ * .10'; assert _s.count(b) == 1; _s = _s.replace(b, 'soft_ * 0.')      # no trace of the drawing on the bare paper: the wheels turn, it would be a second line
exec(compile(_s.replace(a, 'np.array([(.32, .50, .72), (.99, .97, .92), (.80, .42, .46), (.42, .68, .60)][look])'), 'info_blueprint2_prep.py', 'exec'))
if look == 0:
    os.makedirs('out', exist_ok=True); quiet_ = lambda I: np.asarray(Image.fromarray((np.clip(I.out(), 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255 * .80 * wear
    keep = lambda n, a: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'out/line_{n}.png', compress_level=6); BARS = ('bridge1', 'bridge2', 'cock')
    A = Ink(Q)
    for n in ('barrel', 'third', 'escape', 'centre', 'fourth'):
        p = PARTS[n]; x, y = p['x'], p['y']; r = G[n][3] * KW; M = Ink(Q); [M.line(o, .8, close=True) for o in p['o']]; M.ring(x, y, r * .90, .5); M.ring(x, y, G[n][6] * 1.45, .6); keep(n, quiet_(M)); axis(A, (x - r - 6, y), (x + r + 6, y)); axis(A, (x, y - r - 6), (x, y + r + 6))
    keep('axis', quiet_(A)); M = Ink(Q); [M.line(o, .8, close=True) for o in PARTS['balance']['o']]; [M.line(PARTS[f'screw{i}']['o'][0], .6, close=True) for i in range(12)]; keep('balance', quiet_(M))
    M = Ink(Q); a = np.linspace(0, 6 * 2 * np.pi, 500); r = 7 + 18 * a / a[-1]; M.line(np.stack([bx * KW + r * np.sin(a), by * KW + r * np.cos(a)], -1), .55); keep('spring', quiet_(M))
    M, F = Ink(Q), Ink(Q)
    for n in BARS:
        p = PARTS[n]; F.poly(p['o'][0]); M.poly(p['o'][0], 0); [M.line(o, .8, close=True) for o in p['o']]; c = np.array(p['o'][0]); lo, hi = c.min(0), c.max(0); im = Image.new('1', M.im.size); ImageDraw.Draw(im).polygon(M.P(p['o'][0]), fill=1); H = Ink(Q); [H.line([(u, lo[1]), (u + hi[1] - lo[1], hi[1])], .45) for u in np.arange(lo[0] - (hi[1] - lo[1]), hi[0], 3.4)]; M.im.paste(255, mask=Image.fromarray(np.minimum(np.asarray(H.im), np.asarray(im) * 255).astype(np.uint8)))
    for x, y in JEW: F.oval(x, y, 4.6); M.oval(x, y, 4.6, v=0); M.ring(x, y, 4.6, .8); M.ring(x, y, 2., .7)
    keep('top', quiet_(M)); keep('topfill', F.out())
    K = Ink(Q); [K.ring(0, 0, q * KW, .9) for q in (146, 140)]; [K.line([(138 * S(a + 1.1), 138 * C(a + 1.1)), (132.3 * S(a - 1.1), 132.3 * C(a - 1.1))], .5) for a in np.arange(0, 360, 2.)]; [K.ring(0, 0, q * KW, .8) for q in (138.5, 113)]
    for i in range(60): a = i * 6; K.line([(128 * S(a), 128 * C(a)), (122.5 * S(a), 122.5 * C(a))], .9 if i % 5 else 1.2)
    keep('ring', bite(K.out(), 5, .10, 4) * .97 * wear); K = Ink(Q); [K.poly(c) for c in DIM]; keep('chain', bite(K.out(), 5, .10, 4) * .97 * wear)
