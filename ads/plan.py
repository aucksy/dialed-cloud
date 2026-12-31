"""ads.plan: shares the work of job.json between the machines."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import shots
J = json.load(open(os.path.join(H, 'job.json')))
work = []
for r in J.get('reels', []):
    work += [['reel', r['name'], f] for f in (getattr(shots.pop, r['set']) if 'set' in r else r['frames'] if 'frames' in r else range(r.get('from', 0), r.get('to', shots.REELS[r['name']][1]), r.get('step', 1)))]
for j in J.get('stories', []): work += shots.story.work(j)
work += [['still', s, 0] for s in (shots.STILLS if J.get('stills') == 'all' else J.get('stills', []) + [s for s in shots.STILLS for k in J.get('kits', []) if s.startswith(f'kit-{k}-') or s == 'kit-' + k])]
if J.get('cut'): work = []                # the pictures are there already (again = their run): only words and sound are new
if J.get("part"): k, n = J["part"]; work = sum([work[q::n] for q in (k if isinstance(k, list) else [k])], [])      # only the share of the machines k of n
N = min(J.get('machines', 4), len(work))
a = sys.argv[1] if len(sys.argv) > 1 else None
if a is None:
    print('shards=' + json.dumps(list(range(N))))
    print('film=' + ('0' if J.get('nofilm') else '1' if J.get('names') or J.get('stories') or (J.get('reels') and not any('frames' in r for r in J['reels'])) else '0'))
    print('again=' + str(J.get('again', '')))
    print('takes=' + str(J.get('takes', '')))
elif a == 'names': print(' '.join(J['names'] if J.get('names') else [r['name'] for r in J.get('reels', [])] + [j['name'] + ('.wide' if j.get('wide') else '') for j in J.get('stories', [])]))
elif a == 'quality': print(J.get('samples', 64), J.get('percent', 100))
else: print(json.dumps(work[int(a)::N]))
