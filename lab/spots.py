"""The place of each number of the faces in lab/edit.txt, for lab/editor.py (the code that finds them stays at home):   python lab/spots.py"""
import json, math, sys
sys.path.insert(0, 'forge'); from touch import places
out = {}
for l in open('lab/edit.txt'):
    n, d = [q.strip() for q in l.split('|')[:2]]
    out[n] = {i: [round(v) for v in at[0]] for i, b, at in places(f'{d}/app/src/main/res/raw/watchface.xml') if at and math.hypot(at[0][0] - 240, at[0][1] - 240) > 3}
json.dump(out, open('lab/spots.json', 'w')); print(out)
