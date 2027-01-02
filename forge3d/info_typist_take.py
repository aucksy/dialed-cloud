"""info_typist_take.py <folder>: info_take.py for the ground, and then each pressed key alone.
key_<name> = what must lie OVER the resting dial (also over its words) so that this key is down and lit: exact, with as little cover as possible. pulse = the light of all keys together, a quarter as large. rest = the thin outlines of the keys for the always-on view."""
import glob, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'forge'))
from face import sideways
from PIL import Image
import info_take as T

G = dict(look=0, math=math, np=np); exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'info_typist.py'), encoding='utf8').read(), G)
CELL = {p: G['cell'](b, 0, 10) for p, *b, k in G['CELLS']}
yy, xx = np.mgrid[:480, :480]; X, Y = xx - 239.5, 239.5 - yy


def away(P):
    """how far each dot is outside of a convex outline (inside: below 0)"""
    d = np.full((480, 480), -999.)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        L = math.hypot(bx - ax, by - ay)
        if L > 1e-3: d = np.maximum(d, ((X - ax) * (by - ay) - (Y - ay) * (bx - ax)) / L)
    return d


FAR = {p: away(P) for p, P in CELL.items()}


def main(root):
    T.main('typist', root, 'rest=no', 'q=90'); looks = {}
    for j in sorted(glob.glob(os.path.join(root, '**', 'parts*.json'), recursive=True), key=lambda j: json.load(open(j))['px']):
        J = json.load(open(j)); looks.setdefault(J['look'], {}).update({n: (os.path.join(os.path.dirname(j), n + '.png'), J['px']) for n in J['pics']})
    for n, P in looks.items():
        d = os.path.join(T.ROOT, 'forge', 'art', 'typist', str(n)); A = json.load(open(os.path.join(d, 'art.json'))); art = A['art']; see = lambda f: T.back(T.load(P[f])[..., :3]); B = see('base0'); total = np.zeros((480, 480, 3)); size = 0

        def put(name, im, x, y, q=84):
            o = os.path.join(d, name + '.webp'); im.save(o, quality=q, method=6, alpha_quality=80)
            for v in (90, 70, 100, 60, 95, 85):
                if sideways(o): im.save(o, quality=q, method=6, alpha_quality=v)      # else the watch would get a PNG, four times as large
            art[name] = [int(x), int(y), im.width, im.height, 'webp']; return os.path.getsize(os.path.join(d, name + '.webp'))
        for k, names in enumerate(G['SETS']):
            os.remove(os.path.join(d, f'press{k}.webp')); art.pop(f'press{k}'); D = see(f'press{k}') - B
            for p in names:
                q = np.clip((24 - FAR[p]) / 14, 0, 1); q = q * q * (3 - 2 * q); E = D * q[..., None]; total += E
                need = np.where(E > 0, E / np.maximum(1 - B, 1e-3), -E / np.maximum(B, 1e-3)).max(-1); al = np.clip(np.maximum(need * 1.12, np.abs(E).max(-1) * 1.3), 0, 1); al[np.abs(E).max(-1) < .012] = 0; C = np.clip(B + E / np.maximum(al, 1e-3)[..., None], 0, 1)
                size += put('key_' + p, *T.trim(T.pic(np.dstack([C, al])), -240, -240))
        E = np.clip(total, 0, 1); al = np.clip(E.max(-1), 0, 1); C = E / np.maximum(al, 1e-3)[..., None]; h = np.dstack([C * al[..., None], al]).reshape(120, 4, 120, 4, 4).mean((1, 3)); size += put('pulse', T.pic(np.dstack([h[..., :3] / np.maximum(h[..., 3:], 1e-3), h[..., 3]])), -240, -240, 75)
        if n == 0: e = np.max([np.clip(1.25 - np.abs(FAR[p] + 4), 0, 1) for p in FAR], 0); size += put('rest', *T.trim(T.pic(np.dstack([np.ones((480, 480, 3)), e])), -240, -240))
        json.dump(A, open(os.path.join(d, 'art.json'), 'w')); print('keys', n, size // 1024, 'KB')


if __name__ == '__main__': main(sys.argv[1])
