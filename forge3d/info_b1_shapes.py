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
D = Point(0, 0).buffer(233, 90); G = D - Point(-330, 6).buffer(136, 60) - Point(330, 6).buffer(136, 60); out['pad_plate'] = P(soft(G, 9)); G = Point(0, 0).buffer(236, 90) & Point(-330, 6).buffer(131, 60); out['pad_gripl'] = P(soft(G, 8)); out['pad_gripr'] = [[-x, y] for x, y in out['pad_gripl']][::-1]
json.dump(out, open(os.path.join(H, 'info_data', 'b1_shapes.json'), 'w'), separators=(',', ':')); print({k: len(v) for k, v in out.items()})
