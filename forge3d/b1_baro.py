"""b1_baro.py: BAROGRAPH for the watch: run it after info_take.py barograph <folder> rest=no. It cuts the ring and the bar out of each ground (they lie over the moving paper), keeps the milled rings inside the window,
and prints what turns with the drum, white: two hours of paper lines (grid), a stroke of the pen (stroke), a dot, and the lines of the always-on view (rest).   python forge3d/b1_baro.py"""
from info_b5_draw import *
ART = os.path.join(HERE, '..', 'forge', 'art', 'barograph'); yy, xx = np.mgrid[:480 * 4, :480 * 4]; X, Y = (xx + .5) / 4 - 240, 240 - (yy + .5) / 4; mean = lambda a, k: a.reshape(a.shape[0] // k, k, a.shape[1] // k, k).mean((1, 3))
hole = mean(((np.hypot(X, Y) < 229.6) & (Y > 48.8)).astype(np.float32), 4); round_ = mean((np.hypot(X, Y) < 230.5).astype(np.float32), 4)
for n in range(4):
    d = f'{ART}/{n}'
    if not os.path.exists(d + '/art.json'): continue
    J = json.load(open(d + '/art.json')); A = J['art']
    def put(name, a, x, y, q=88): a[..., 3] *= 1.; al = a[..., 3]; ys, xs = np.where(al > .01); b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1); im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).crop(b); im.save(f'{d}/{name}.webp', quality=q, method=6, alpha_quality=90, exact=False); A[name] = [int(x + b[0]), int(y + b[1]), im.width, im.height, 'webp']
    if n == 1:                                                                          # navy: the lamp stands as a bright triangle in the enamel; the other side of the plate has none. And the copper needles are too dark on it
        b = np.asarray(Image.open(d + '/base0.webp').convert('RGB'), np.float32); yy_, xx_ = np.mgrid[:480, :480]; m = np.clip((xx_ - 10) / 6, 0, 1) * np.clip((150 - xx_) / 40, 0, 1) * np.clip((yy_ - 199) / 2, 0, 1) * np.clip((262 - yy_) / 20, 0, 1); m = (m * (np.hypot(xx_ - 239.5, yy_ - 239.5) < 226))[..., None]; Image.fromarray((b * (1 - m) + b[:, ::-1] * m).round().astype(np.uint8)).save(d + '/base0.webp', quality=88, method=6)
        for q in ('steps', 'battery'): v = np.asarray(Image.open(f'{d}/{q}.webp').convert('RGBA'), np.float32).copy(); v[..., :3] = np.clip(v[..., :3] * 1.9 + 12, 0, 255); Image.fromarray(v.astype(np.uint8)).save(f'{d}/{q}.webp', quality=90, method=6)
    base = np.asarray(Image.open(d + '/base0.webp').convert('RGB'), np.float32) / 255; a = np.dstack([base, 1 - hole]); a[202:, :, 3] = 0; put('front', a[:202], -240, -240)
    for name in [k for k in A if k.endswith('shade')]:                                  # a shadow only near the thing that throws it (the dark bar gives stripes)
        x, y, w, h = A[name][:4]; a = np.asarray(Image.open(f'{d}/{name}.webp').convert('RGBA'), np.float32).copy() / 255; xx_, yy_ = np.meshgrid(np.arange(w) + x + .5, -(np.arange(h) + y + .5)); s = name[:-5]
        x0, x1, y0, y1 = (-215, -50, 60, 215) if s == 'arm' else (-228, -60, 57, 135) if s == 'tag' else (-22, 22, -55, 40) if s == 'colon' else (-175, -90, -65, 40) if s[:6] == 'figure' else (-135, -100, -92, -62) if s == 'heart' else (-18, 18, -143, -113) if s == 'steps' else (99, 135, -92, -62); a[..., 3] *= (xx_ > x0) & (xx_ < x1) & (yy_ > y0) & (yy_ < y1); put(name, a, x, y)
    if n: json.dump(J, open(d + '/art.json', 'w')); continue
    for name in [f'{p}{k}' for p in ('head', 'teeth') for k in range(4)]:
        x, y, w, h = A[name][:4]; a = np.asarray(Image.open(f'{d}/{name}.webp').convert('RGBA'), np.float32).copy() / 255; m = np.pad(round_, 4)[y + 244:y + 244 + h, x + 244:x + 244 + w]; a[..., 3] *= m
        if name[0] == 'h': c_ = np.arange(x, x + w) + .5; low = 199.3 / (1 + 238 * (1 - np.sqrt(1 - (c_ / 238) ** 2)) / 2400); a[..., 3] *= np.clip(-(np.arange(h)[:, None] + y + .5) - low + .5, 0, 1)      # without the paper one sees the far side of the ring below it
        put(name, a, x, y)
    white = lambda m, x, y, name: put(name, np.dstack([np.ones(m.shape + (3,)), m]), x, y, 60)
    Q, H, HOUR = 4, 144, 238 * math.radians(10); bow = lambda y: 6.2 * (y / 60) ** 2; I = Ink(Q, 100, H)
    for t in (-1, -.5, 0, .5): I.line([(t * HOUR + bow(y), y) for y in np.linspace(-H / 2 + 23, H / 2 - 5, 14)], 1.6 if t == 0 else .75)
    white(mean(bite(I.out(), 3, .1, 4), Q) * .84, -50, -H / 2, 'grid')
    I = Ink(8, 60, 10); R = np.random.default_rng(2); q = np.linspace(-24, 24, 200); I.line(list(zip(q, .35 * blur(R.standard_normal(200), 6) * 4)), 3.2); white(mean(bite(I.out(), 5, .1, 6), 8), -30, -5, 'stroke')
    I = Ink(8, 48, 8); [I.oval(q * HOUR / 3, 0, 2.25) for q in (-1, 0, 1)]; white(mean(I.out(), 8), -24, -4, 'dots')      # an hour that is gone: three dots
    I = Ink(8, 40, 80); [I.oval(0, q, 8.2) for q in (27, -27)]; white(mean(I.out(), 8), -20, 9 - 40, 'colondots')
    for k in (1, 2):                                                                    # the lamps from the side on the ring and the bar alone: they lie over the paper, its print does not get pale
        v = np.asarray(Image.open(f'{d}/side{k}.webp').convert('RGBA'), np.float32).copy() / 255; m = mean(np.asarray(Image.open(f'{d}/front.webp').convert('RGBA').getchannel('A'), np.float32)[:200] / 255, 2); v = v[:100]; x_, y_ = A['front'][0] + 240, A['front'][1] + 240; assert (x_, y_) == (0, 0); v[..., 3] *= m; im = Image.fromarray((np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f'{d}/sidef{k}.webp', quality=85, method=6, alpha_quality=80, exact=False); A[f'sidef{k}'] = [-240, -240, 240, 100, 'webp']
    q = np.linspace(0, 1, 9) ** 1.6 * .62; put('clipshade', np.dstack([np.zeros((141, 9, 3)) + .06, np.tile(q, (141, 1))]), 180, -193, 60)      # the dark edge where the strip lies on the paper
    # always-on: thin lines where the metal is
    I = Ink(Q); I.ring(0, 0, 233, 1.6); I.line([(-228, 46.5), (228, 46.5)], 1.6)
    for x, y in ((-117, -113), (0, -164.5), (117, -113)): I.ring(x, y, 50, 1.2)
    white(mean(I.out(), Q), -240, -240, 'rest'); json.dump(J, open(d + '/art.json', 'w'))
print({k: os.path.getsize(f'{ART}/0/{k}.webp') for k in ('front', 'grid', 'stroke', 'dots', 'rest', 'head0')})
