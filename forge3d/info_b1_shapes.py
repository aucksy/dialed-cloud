"""Batch 1: outlines that are cut out of a round block with soft corners (needs shapely, run on the laptop once) -> info_data/b1_shapes.json"""
import json, os
from shapely.geometry import Point, box
H = os.path.dirname(os.path.abspath(__file__)); out = {}
def soft(G, r): return G.buffer(-r, 8).buffer(r, 8)
def P(G): return [[round(x, 2), round(y, 2)] for x, y in list(G.simplify(.02).exterior.coords)[:-1]]
# monobloc: the bar of the time and the nine fields round it
D = Point(0, 0).buffer(204.5, 90); g = 1.4; T, B = 80, -64
out['mono_bar'] = P(soft(D & box(-300, B + g, 300, T - g), 7))
for i, (a, b) in enumerate(((-300, -56), (-56, 56), (56, 300))): out[f'mono_t{i}'] = P(soft(D & box(a + g, T + g, b - g, 300), 5))
for i, (a, b) in enumerate(((-300, -72), (-72, 0), (0, 72), (72, 300))): out[f'mono_b{i}'] = P(soft(D & box(a + g, -146 + g, b - g, B - g), 5))
out['mono_date'] = P(soft(D & box(-300, -300, 300, -146 - g), 5))
# top plate: the upper and the lower piece of chrome
D = Point(0, 0).buffer(236, 90); out['plate_up'] = P(soft(D & box(-300, 66, 300, 300), 6)); out['plate_low'] = P(soft(D & box(-300, -300, 300, -66), 6))
# one line: the glass bar
out['rule_bar'] = P(soft(Point(0, 0).buffer(233, 90) & box(-300, -66, 300, 66), 4))
# paddock: the carbon plate between the two grips
import math
from shapely.geometry import Polygon
def ring(a0, a1, r0, r1): q = [a0 + (a1 - a0) * i / 60 for i in range(61)]; w = lambda a, r: (r * math.sin(math.radians(a)), r * math.cos(math.radians(a))); return Polygon([w(a, r1) for a in q] + [w(a, r0) for a in q[::-1]])
D = Point(0, 0).buffer(233, 90); G = D - ring(57.5, 122.5, 199, 260) - ring(237.5, 302.5, 199, 260); out['pad_plate'] = P(soft(G, 6)); out['pad_gripr'] = P(soft(ring(60, 120, 204, 235), 9)); out['pad_gripl'] = [[-x, y] for x, y in out['pad_gripr']][::-1]
json.dump(out, open(os.path.join(H, 'info_data', 'b1_shapes.json'), 'w'), separators=(',', ':')); print({k: len(v) for k, v in out.items()})
