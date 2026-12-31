"""rows.py <size> <out> <face> ...: one row a face: the hand at 0, then in front of the eyes, a turn half way, a full turn, arm to the left"""
import sys, os; sys.path.insert(0, 'forge')
from concurrent.futures import ProcessPoolExecutor
POSE = [(0, 0, 0), (0, 55, 0), (0, 85, 25), (-35, 55, 0)][int(os.environ.get('FROM', 0)):]
def one(q):
    from look import look
    f, size, (x, y, b) = q
    return look(f, size=size, tilt=f'{x},{y}', BEHIND=b).convert('RGB')
if __name__ == '__main__':
    from PIL import Image
    size, out, *F = sys.argv[1:]; size = int(size)
    with ProcessPoolExecutor(3) as ex: ims = list(ex.map(one, [('Lucent-' + f, size, p) for f in F for p in POSE]))
    n = len(POSE); per = int(os.environ.get('PER', 1)); W = Image.new('RGB', (n * per * size, -(-len(F) // per) * size))
    for i, im in enumerate(ims): W.paste(im, ((i // n % per * n + i % n) * size, i // n // per * size))
    W.save(out)
