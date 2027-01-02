"""the glass pieces of the rainbow face: (start, end, how strong its rainbow is)"""
import math
import os
def bars(): D = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a))); H, M = (0, 0) if os.environ.get('KIT') == '1' else (304, 48); return [(D(k * 30, 192), D(k * 30, 226), .55) for k in range(12)] + [(D(H, -22), D(H, 122), 1.), (D(M, -26), D(M, 178), .9)]
