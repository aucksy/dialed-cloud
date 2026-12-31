"""b1_seams.py <folder of info_kintsugi_prep.py 0 <folder> kit>: after info_take.py goldenseam. The light in the gold of Golden Seam = the plate alight (`lit`) minus the plate, cut along its way from the place of the blow into soft rows (forge/art/goldenseam/seam/row<k>.webp + art.json).
rest<look>.webp = always-on: the gold seams alone. ROWS rows, each a hill of the way w: 1 at k / (ROWS - 1), 0 at its neighbours."""
import json, os, sys
import numpy as np
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'forge', 'art', 'goldenseam'); P = sys.argv[1]; ROWS = 14
O = os.path.join(ROOT, 'seam'); os.makedirs(O, exist_ok=True); art = {}
get = lambda n, f: np.asarray(Image.open(os.path.join(ROOT, str(n), f)).convert('RGBA'), np.float32) / 255
way = np.asarray(Image.open(os.path.join(P, 'way.png')), np.float32) / 65535; way = np.asarray(Image.fromarray(way).resize((480, 480), Image.BILINEAR)); gold = np.asarray(Image.open(os.path.join(P, 'gold.png')).resize((480, 480), Image.LANCZOS), np.float32) / 255
J = json.load(open(os.path.join(ROOT, '0', 'art.json')))['art']; x, y, w, h, _ = J['lit']; lit = np.zeros((480, 480, 4), np.float32); lit[y + 240:y + 240 + h, x + 240:x + 240 + w] = get(0, 'lit.webp'); base = get(0, 'base0.webp'); L, B = lit[..., :3], base[..., :3]
up = np.clip(L - B, 0, 1); al = np.clip((up / np.maximum(1 - B, .06)).max(-1), 0, 1); al = np.where(up.max(-1) < .012, 0, al); al = np.maximum(al, np.clip(np.abs(L - B).max(-1) * 2.2, 0, 1) * (gold > .3)); col = np.clip(B + (L - B) / np.maximum(al, .02)[..., None], 0, 1)
yy, xx = np.mgrid[:480, :480] - 239.5; al *= np.hypot(xx, yy) < 236
for k in range(ROWS):
    v = np.clip(1 - np.abs(way * (ROWS - 1) - k), 0, 1); a = al * v; b = Image.fromarray((a > .015).astype(np.uint8) * 255).getbbox()
    if not b: continue
    b = [q // 2 * 2 for q in b[:2]] + [-(-q // 2) * 2 for q in b[2:]]; rgb = Image.fromarray((np.dstack([col, a]) * 255).astype(np.uint8), 'RGBA').crop(b); rgb.save(os.path.join(O, f'row{k}.webp'), quality=80, alpha_quality=85, method=6); art[f'row{k}'] = [b[0] - 240, b[1] - 240, b[2] - b[0], b[3] - b[1], 'webp']
for n in range(4):
    if not os.path.exists(os.path.join(ROOT, str(n), 'base0.webp')): continue
    b = get(n, 'base0.webp')[..., :3]; r = np.hypot(xx, yy); g = np.clip(gold * 1.15, 0, 1) * (r < 233); Image.fromarray((np.dstack([np.clip(b * 1.05, 0, 1), g]) * 255).astype(np.uint8), 'RGBA').save(os.path.join(O, f'rest{n}.webp'), quality=80, alpha_quality=80, method=6); art[f'rest{n}'] = [-240, -240, 480, 480, 'webp']
json.dump(dict(name='goldenseam', look='seam', art=art), open(os.path.join(O, 'art.json'), 'w')); print({k: os.path.getsize(os.path.join(O, k + '.webp')) // 1024 for k in art}, 'light max', round(float(al.max()), 2))
