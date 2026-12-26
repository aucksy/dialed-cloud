"""frames.py <name>: reads `dumpsys gfxinfo <app> framestats` and prints the middle time of the parts of a frame, in ms."""
import statistics
import sys

rows, head = [], None
for line in sys.stdin:
    c = line.strip().rstrip(',').split(',')
    if c[0] == 'Flags':
        head = c
    elif head and len(c) == len(head) and c[0] == '0':
        rows.append({k: int(v) for k, v in zip(head, c)})


def mid(a, b):
    v = [(r[b] - r[a]) / 1e6 for r in rows if 0 < r[a] <= r[b] < 1 << 62]
    return f'{statistics.median(v):6.1f}' if v else '     ?'


if not rows:
    print(f'{sys.argv[1]:<22} no frames')
else:
    print(f'{sys.argv[1]:<22} {len(rows):>4} frames | app {mid("HandleInputStart", "SyncQueued")} | hand-over {mid("SyncStart", "SwapBuffers")} | all {mid("IntendedVsync", "FrameCompleted")}')
