"""ads.beatjobs: shares the work of "Sound on" between the machines (ads/job.json).
  beatjobs.py               -> the machines for the workflow       beatjobs.py <i>  -> draws the share of machine i (dials to out/dials, watches to out/plates)"""
import json, os, subprocess, sys
import beat
J = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'job.json')))
COST = dict(still=8, tempo=9, breeze=9, typist=3, pinball=4, passport=3, paper=4, desk=3, veranda=9)
WOW = dict(tempo='metronome', breeze='deskfan', veranda='sector')


def large(k, name, seen={}):
    """is this picture seen while the watch is large? (then many pixels; in the small windows few are enough)"""
    if k not in seen:
        F = beat.FACES + [beat.CALM]; i = [q['k'] for q in F].index(k); a = F[i]['a'] - F[i].get('lead', 0); e = beat.END if k == 'veranda' else F[i + 1]['a'] + .15 if i < 7 else beat.STOP + .4
        seen[k] = {beat.moment(k, f / beat.FPS)[0] for f in range(int(a * beat.FPS), int(e * beat.FPS))}
    return name in seen[k]


def cost(k, name): D = J['dials']; f = lambda px, spp: (px / 360) ** 2 * (spp / 8) * COST[k] * .5 + 2; return f(D['px'], D['spp']) if not D.get('small') or large(k, name) else f(*D['small'])


def work():
    D = J['dials']; W = []
    for q in beat.FACES + [beat.CALM]:
        if D.get('faces') and q['k'] not in D['faces']: continue
        P = beat.pictures(q['k'], thin=D.get('thin', 1)); P = P[::max(1, len(P) // D['probe'])][:D['probe']] if D.get('probe') else P
        if J.get('look'): P = list({(m := beat.moment(q['k'], float(T)))[0]: (m[0], m[1], m[2]) for k, T in J['look'] if k == q['k']}.values())
        W += [(q['k'], p) for p in P]
    t = sum(cost(k, p[0]) for k, p in W); n = D['machines']; out = [[] for _ in range(n)]; c = 0
    for k, p in W: out[min(n - 1, int(c * n / t))].append((k, p)); c += cost(k, p[0])
    return out


def sh(c, **env): print('$', c[:160], flush=True); r = subprocess.run(['bash', '-c', c], env={**os.environ, **env}); return r.returncode


BL = '~/blender/blender -b --factory-startup -P'; SEE = "2>&1 | grep -E '##|Error|error|Traceback|File |line' || true"


def dials(share, px, spp):
    share = [(k, p) for k, p in share if not os.path.exists(f'out/dials/{k}-{p[0]}.png')]                # what is there already is not drawn again
    os.makedirs('out/dials', exist_ok=True)
    for k in dict.fromkeys(k for k, _ in share):
        P = [p for q, p in share if q == k]
        if k in WOW:
            w = WOW[k]; sh(f'python scene/wow_prep.py {w} 0 prep-{w}')
            for n, t, v in P: sh(f'{BL} scene/wow.py -- {w} 0 prep-{w} out/dials/{k}-{n}.png {px} {spp} {SEE}', **({'SEC': str(t * 6)} if k == 'veranda' else {'FILM': str(t), 'MIN': v or '08'}))
            continue
        for v in dict.fromkeys(p[2] for p in P):
            L = [p for p in P if p[2] == v]; json.dump(L, open('list.json', 'w')); sh('rm -rf prep; mkdir -p prep'); os.path.exists(f'scene/info_{k}_prep.py') and sh(f'python scene/info_{k}_prep.py 0 prep {v or "-"} list.json')
            sh(f'{BL} scene/beatdraw.py -- {k} 0 {px} {spp} out/dials list.json {SEE}')
    miss = [f'{k}-{p[0]}' for k, p in share if not os.path.exists(f'out/dials/{k}-{p[0]}.png')]; print('## missing', len(miss), miss[:8]); return len(miss)


def all_(share):
    D = J['dials']; S = D.get('small'); bad = 0
    for big in (1, 0): L = [(k, p) for k, p in share if not S or large(k, p[0]) == bool(big)]; bad += dials(L, *((D['px'], D['spp']) if big else S)) if L and (big or S) else 0
    return bad


def check(d, w):
    """before the cut: is each picture there? (the cut takes the nearest one without a word)"""
    miss = [f'{k}-{p[0]}' for L in work() for k, p in L if not os.path.exists(f'{d}/{k}-{p[0]}.png')] + [n for n in [f'sono-{i:04d}' for i in range(9)] + ['sonot-0000', 'sonot-0008'] if not os.path.exists(f'{w}/{n}.png')]
    print('missing', len(miss), miss[:40]); return bool(miss)


if __name__ == '__main__':
    if sys.argv[1:2] == ['check']: sys.exit(check(*sys.argv[2:4]))
    if len(sys.argv) > 2: J['dials']['probe'] = int(sys.argv[2])                    # first only a few of each face
    if len(sys.argv) < 2: print('shards=' + json.dumps(J['dials'].get('part', list(range(J['dials']['machines']))) if 'dials' in J else [])); print('plates=' + str(J.get('plates', {}).get('spp', ''))); print('side=' + str(J.get('side', 5))); print('film=' + ('' if J.get('nofilm') else '1')); print('again=' + str(J.get('again', ''))); print('one=' + str(J.get('one', ''))); print('look=' + ('1' if J.get('look') else ''))
    else: sys.exit(1 if all_(work()[int(sys.argv[1])]) else 0)
