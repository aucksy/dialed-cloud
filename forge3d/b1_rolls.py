"""b1_rolls.py <folder>: MORNING PAPER: the pictures of info_parts.py become the ground of each look and the rolls of paper, each roll with its shadow in ONE picture (t0-9 = the page that turns, half as fine because each is seen for a tenth of a second; r0-4, l0-4 = the corners).
Run it before b1_print.py (this one makes the art.json new). Looks 0 to 2 share the rolls of look 0, look 3 (dark paper) has its own."""
import glob, json, os, re, sys
import numpy as np
from info_take import load, plain, pic, back, trim, ROOT
for j in sorted(glob.glob(os.path.join(sys.argv[1], '**', 'parts*.json'), recursive=True), key=lambda j: json.load(open(j))['px']):
    J = json.load(open(j)); n, src, px = J['look'], os.path.dirname(j), J['px']; d = os.path.join(ROOT, 'forge', 'art', 'morningpaper', str(n)); os.makedirs(d, exist_ok=True); f = d + '/art.json'; A = dict(name='morningpaper', look=n, wells=[], looks={}, at=None, art={}); size = 0
    get = lambda f: load((os.path.join(src, f + '.png'), px))
    def put(name, im, x, y, k=1, q=88):
        global size
        im.save(f'{d}/{name}.webp', quality=q, method=6, alpha_quality=85); A['art'][name] = [int(x), int(y), im.width * k, im.height * k, 'webp']; size += os.path.getsize(f'{d}/{name}.webp')
    base = get('base0'); shown = back(base[..., :3])
    if n == 3: ys, xs = np.mgrid[:480, :480] - 239.5; rim = np.clip(np.hypot(xs, ys) - 235, 0, 1)[..., None]; shown = shown * (1 - rim) + np.minimum(shown, np.median(shown[330:350, 165:235].reshape(-1, 3), 0) * 1.05) * rim      # the cut edge of dark paper catches the lamp: a white hair round the dial
    put('base0', pic(shown), -240, -240, q=84 if n == 3 else 90); g = back(base[..., :3]).mean(-1); yy, xx = np.mgrid[:480, :480] - 239.5; round_ = np.clip(241 - np.hypot(xx, yy), 0, 1)
    p = back(base[..., :3]); A['paper'] = np.median(p[330:350, 165:235].reshape(-1, 3), 0).tolist(); A['ink'] = np.percentile(p[45:85, 110:370].reshape(-1, 3), 2 if n < 3 else 98, 0).tolist()
    for name in J['pics']:
        if name == 'base0' or name.endswith('.on'): continue
        b = J['pics'][name]['box']; a = plain(get(name)); o = back(get(name + '.on')[..., :3]).mean(-1); al = np.clip(1 - o / np.maximum(g, .02) - .02, 0, 1) * round_; F = np.zeros((480, 480, 4), np.float32); F[..., 3] = al; x, y = round(b[0]) + 240, 240 - round(b[3]); h, w = a.shape[:2]; P = F[y:y + h, x:x + w]; v = a[..., 3:]; out = v + P[..., 3:] * (1 - v); P[..., :3] = a[..., :3] * v / np.maximum(out, 1e-4); P[..., 3:] = out; F[..., 3] *= round_
        if name[0] == 't': pm = np.dstack([F[..., :3] * F[..., 3:], F[..., 3]]).reshape(240, 2, 240, 2, 4).mean((1, 3)); im, x, y = trim(pic(np.dstack([pm[..., :3] / np.maximum(pm[..., 3:], 1e-3), pm[..., 3]])), -120, -120); put(name, im, x * 2, y * 2, 2, 70)
        else: put(name, *trim(pic(F), -240, -240), q=80)
    json.dump(A, open(f, 'w')); print(n, size // 1024, 'KB', len(A['art']), [round(v * 255) for v in A['paper'] + A['ink']])
