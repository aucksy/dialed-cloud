import sys, numpy as np
sys.path.insert(0, 'mus')
from sound import *
y = load(sys.argv[1]); L = float(sys.argv[3]) if len(sys.argv) > 3 else 16; a, b = int(L * SR), int(2 * L * SR); z = y[a:b].copy(); n = 240; u = np.linspace(0, 1, n)[:, None]
z[-n:] = z[-n:] * (1 - u) + y[a - n:a] * u                    # the last 5 ms are the ones before the start
z *= db(-14.5 - lufs(np.vstack([z, z]))); g = limit(np.vstack([z, z, z]), db(-1.6), .15)[len(z):2 * len(z)]; z = z * g[:, None]
save(sys.argv[2], z); print('loop', len(z) / SR, 's', round(float(lufs(z)), 1), 'LUFS, peak', round(float(peak(z)), 1), 'step at the seam', float(np.abs(z[0] - z[-1]).max()))
