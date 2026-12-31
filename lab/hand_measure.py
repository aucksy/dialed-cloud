"""How much of the dial changes when the wrist turns (Y) and when the arm moves (X): both by 25, in front of the eyes. All against Soleil."""
import sys, os; sys.path.insert(0, 'forge')
from concurrent.futures import ProcessPoolExecutor
def one(face):
    import numpy as np
    from look import look
    def pic(x, y, b=0): return np.asarray(look(face, size=227, tilt=f'{x},{y}', BEHIND=b).convert('RGB'), np.float32)
    try:
        r = pic(0, 55); out = []
        for lst in ([(0, 55 + d, d * .85) for d in (9, 17, 25)], [(d, 55, 0) for d in (9, 17, 25)]):
            ps = [r] + [pic(*q) for q in lst]
            out += [sum(np.abs(a - b).mean() for a, b in zip(ps, ps[1:]))]
        return face, out
    except Exception as e: return face, repr(e)[:200]
if __name__ == '__main__':
    with ProcessPoolExecutor(3) as ex:
        for f, o in ex.map(one, sys.argv[1:]): print(f'{f[7:]:14}', o if isinstance(o, str) else ' '.join(f'{v:6.2f}' for v in o), flush=True)
