"""ads.sounds: the orchestra of the ads. Two free libraries (both CC0: free for everybody, also for ads), taken from their public store with git:
   vsco = VSCO 2 Community Edition, vcsl = Versilian Community Sample Library. Only the few recordings that a score needs are fetched.
   python ads/sounds.py check cello wine ...   -> are the names of the notes right, and how far out of tune is each recording?"""
import json, os, re, subprocess, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound import SR, load, to_db

STORE = os.path.abspath(os.environ.get('DIALED_SOUNDS') or os.path.join(tempfile.gettempdir(), 'dialed-sounds'))
REPO = {'vsco': 'https://github.com/sgossner/VSCO-2-CE.git', 'vcsl': 'https://github.com/sgossner/VCSL.git'}
N = r'(?P<n>[A-G]#?-?\d)'
# name: library, folder, form of the file name (n = note, v = how strong), half steps to add to the name, soft..strong, kind (long = bowed or blown, struck = rings out)
INST = {
    'cello':    ('vsco', 'Strings/Cello Section/susvib', rf'susvib_{N}_(?P<v>v\d)_1\.wav', 12, ('v1', 'v3'), 'long'),
    'violas':   ('vsco', 'Strings/Viola Section/susvib', rf'ViolaEns_susvib_{N}_(?P<v>v\d)_1\.wav', 12, ('v1', 'v2'), 'long'),
    'violins':  ('vsco', 'Strings/Violin Section/susVib', rf'VlnEns_susVib_{N}_(?P<v>v\d)\.wav', 12, ('v1', 'v2'), 'long'),
    'trem':     ('vsco', 'Strings/Cello Section/trem', rf'.*?{N}_(?P<v>v\d).*\.wav', 12, ('v1', 'v3'), 'long'),
    'violin':   ('vsco', 'Strings/Solo Violin/Arco Vib', rf'LLVln_ArcoVib_{N}_(?P<v>[pf])\.wav', 0, ('p', 'f'), 'long'),
    'bass':     ('vsco', 'Strings/Solo Contrabass/SusVib', rf'BKCtbss_SusVib_{N}_(?P<v>v\d)_rr1\.wav', 12, ('v1', 'v3'), 'long'),
    'solo':     ('vsco', 'Strings/Solo Contrabass/SusVib', rf'BKCtbss_SusVib_{N}_(?P<v>v\d)_rr1\.wav', 12, ('v1', 'v3'), 'long'),     # one player, singing high: with LEAN it sounds like a solo cello
    'bassflat': ('vsco', 'Strings/Solo Contrabass/SusNV', rf'BKCtbss_SusNV_{N}_(?P<v>v\d)_rr1\.wav', 12, ('v1', 'v3'), 'long'),
    'pizz':     ('vsco', 'Strings/Solo Contrabass/Pizz', rf'BKCtbss_Pizz_{N}_(?P<v>v\d)_rr1\.wav', 12, ('v1', 'v3'), 'struck'),
    'pizzhigh': ('vsco', 'Strings/Violin Section/Pizz', rf'VlnEns_Pizz_{N}_(?P<v>v\d)_rr1\.wav', 12, ('v1', 'v2'), 'struck'),
    'pizzmid':  ('vsco', 'Strings/Viola Section/pizz', rf'ViolaEns_pizz_{N}_(?P<v>v\d)_rr1\.wav', 12, ('v1', 'v2'), 'struck'),
    'horn':     ('vsco', 'Brass/F Horn/sus', rf'MOHorn_sus_{N}_(?P<v>v\d)_1\.wav', 12, ('v1', 'v2'), 'long'),
    'tuba':     ('vsco', 'Brass/Tuba/sus', rf'Tuba3_sus_{N}_(?P<v>v\d)_rr1_Mid\.wav', 12, ('v1', 'v2'), 'long'),
    'clarinet': ('vsco', 'Woodwinds/Clarinet/susLong', rf'DCClar_susLong_{N}_(?P<v>v\d)_rr1_sum\.wav', 12, ('v1', 'v2'), 'long'),
    'harp':     ('vsco', 'Strings/Harp', rf'KSHarp_{N}_(?P<v>mp|mf|f)\.wav', 0, ('mf',), 'struck'),
    'upright':  ('vsco', 'Keys/Upright Nr1', rf'UR1_{N}_(?P<v>pp|mf|f)_RR1\.wav', 0, ('pp', 'mf'), 'struck'),
    'glock':    ('vsco', 'Percussion/Glock', rf'.*?_{N}.*\.wav', 12, ('',), 'struck'),
    'piano':    ('vcsl', 'Chordophones/Zithers/Grand Piano, Kawai/Sustains', rf'GPiano_sus_{N}_(?P<v>v\d)_rr1_Player\.wav', 12, ('v1', 'v2', 'v3'), 'struck'),
    'vibes':    ('vcsl', 'Idiophones/Struck Idiophones/Vibraphone/Soft Mallets', rf'Vibes_soft_{N}_(?P<v>v\d)_rr\d_Main\.wav', 12, ('v1', 'v2'), 'struck'),
    'bowed':    ('vcsl', 'Idiophones/Struck Idiophones/Vibraphone/Bowed', rf'Vibes_bowed_{N}_rr1_Main\.wav', 12, ('',), 'long'),
    'chimes':   ('vcsl', 'Idiophones/Struck Idiophones/Hand Chimes', rf'sus_{N}_r01_main\.wav', 12, ('',), 'struck'),
    'bells':    ('vcsl', 'Idiophones/Struck Idiophones/Tubular Glockenspiel', rf'{N}_(?P<v>quiet|medium)1\.wav', 48, ('quiet', 'medium'), 'struck'),
    'wine':     ('vcsl', 'Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow', rf'glass\d_{N}_Slow_\d_Main\.wav', 12, ('',), 'long'),
    'marimba':  ('vcsl', 'Idiophones/Struck Idiophones/Marimba', rf'Marimba_hit_Outrigger_{N}_(?P<v>soft|med|loud)_01\.wav', 12, ('soft', 'med', 'loud'), 'struck'),
    'kalimba':  ('vcsl', 'Idiophones/Plucked Idiophones/Kalimba, Kenya', rf'Mbira6_Normal_MainSpirit_{N}_k(?:1|2|8|12|13|14|15|7|6|5|4)_vl3_rr2\.wav', 12, ('',), 'struck'),
    'sax':      ('vcsl', 'Aerophones/Reed Aerophones/Tenor Saxophone/Vibrato', rf'BrettTenor_Vib_Main_{N}_var\d\.wav', 0, ('',), 'long'),
}
LEAN = {'solo': -5}      # take a recording this many half steps lower and play it faster: the body of the bass becomes the body of a cello
# single recordings without a note
ONE = {
    'drum':     ('vcsl', 'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_pp1.wav'),
    'drum2':    ('vcsl', 'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_hit_mp1.wav'),
    'drumroll': ('vcsl', 'Membranophones/Struck Membranophones/Bass Drum 2/bassdrum_cresc_med.wav'),
    'frame':    ('vcsl', 'Membranophones/Struck Membranophones/Frame Drum/HDrumL_HitMuted_v2_rr1_Sum.wav'),
    'cymbal':   ('vcsl', 'Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_hit_pp1.wav'),
    'cymbalup': ('vcsl', 'Idiophones/Struck Idiophones/Suspended Cymbal 1/susCymb1_cresc_4s.wav'),
    'gong':     ('vcsl', 'Idiophones/Struck Idiophones/Gong 1/gong_p.wav'),
    'click':    ('vcsl', 'Membranophones/Struck Membranophones/Legacy Snares/drum1/snare1_click2.wav'),      # a real small metal lever
    'clack':    ('vcsl', 'Membranophones/Struck Membranophones/Legacy Snares/drum2/sfx_click.wav'),            # the same, with the body around it
    'pedal':    ('vcsl', 'Chordophones/Zithers/Upright Piano, Knight/Pedal/Off/Player_PedOff_000.wav'),
    'ocean':    ('vcsl', 'Membranophones/Other Membranophones/Ocean Drum/OceanDrum_Sus_1_Mid.wav'),
}
STEP = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
NAMES = 'C Db D Eb E F Gb G Ab A Bb B'.split()


def midi(s):
    m = re.fullmatch(r'([A-G])([#b]?)(-?\d)', s)
    return STEP[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)


hz = lambda m: 440 * 2 ** ((m - 69) / 12)
name = lambda m: NAMES[int(m) % 12] + str(int(m) // 12 - 1)


def _git(lib, *a, **k):
    return subprocess.run(['git', '-C', os.path.join(STORE, lib), *a], check=True, capture_output=True, **k).stdout


def _open(lib):
    """The list of all files of a library: path -> number of the file in git. Nothing heavy is fetched for it."""
    d, f = os.path.join(STORE, lib), os.path.join(STORE, lib + '.list')
    if not os.path.isdir(d + '/.git'):
        os.makedirs(STORE, exist_ok=True)
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--no-checkout', REPO[lib], d], check=True)
    if not os.path.exists(f):
        t = _git(lib, '-c', 'core.quotepath=off', 'ls-tree', '-r', 'HEAD').decode('utf-8')
        with open(f, 'w', encoding='utf-8', newline='\n') as o: o.write('\n'.join(q.split(' ', 2)[2] for q in t.split('\n') if q))
    return {p: i for i, p in (q.split('\t') for q in open(f, encoding='utf-8').read().split('\n'))}


def fetch(want):
    """want = set of (library, path): all missing ones in one go."""
    for lib in REPO:
        miss = sorted(p for l, p in want if l == lib and not os.path.exists(os.path.join(STORE, lib, p)))
        if not miss: continue
        t = _open(lib); print(f'fetching {len(miss)} recordings from {lib}', flush=True)
        _git(lib, '-c', 'fetch.negotiationAlgorithm=noop', 'fetch', '-q', 'origin', '--no-tags', '--no-write-fetch-head', '--filter=blob:none', '--stdin', input='\n'.join(t[p] for p in miss).encode() + b'\n')
        for i in range(0, len(miss), 40): _git(lib, '--literal-pathspecs', '-c', 'core.longpaths=true', 'checkout', 'HEAD', '--', *miss[i:i + 40])


class Shelf:
    """Finds the best recording for a note and keeps it, clean, in tune and with an even level."""
    def __init__(self):
        self.lists, self.have = {}, {}
        self.facts = os.path.join(STORE, 'facts.json'); self.f = json.load(open(self.facts)) if os.path.exists(self.facts) else {}

    def all(self, inst):
        if inst not in self.lists:
            lib, folder, form, add, soft, kind = INST[inst]; out = []
            for p in _open(lib):
                if os.path.dirname(p) == folder and (m := re.fullmatch(form, os.path.basename(p))):
                    v = m.groupdict().get('v') or ''
                    if v in soft: out.append((midi(m['n']) + add, soft.index(v), (lib, p)))
            assert out, inst; self.lists[inst] = out
        return self.lists[inst]

    def pick(self, inst, m, vel):
        if inst in ONE: return None, ONE[inst]
        s = self.all(inst); top = max(q[1] for q in s); want = min(top, int(vel * (top + 1)))
        m += LEAN.get(inst, 0)
        n, _, p = min(s, key=lambda q: (abs(q[0] - m) * 2 + abs(q[1] - want) * 3 + (q[0] < m) * .5))
        return n, p

    def get(self, inst, n, p):
        """-> the sound from its first moment, level 0 dB = the loudness of its strongest 0.4 s, and its error in cents."""
        if p not in self.have:
            x = load(os.path.join(STORE, *p)); x = x - x.mean(0)
            e = np.abs(x).max(1); a = max(0, int(np.argmax(e > (.02 if inst in ONE or INST[inst][5] == 'struck' else .05) * e.max())) - 240); x = x[a:]
            x[:120] *= np.linspace(0, 1, 120)[:, None]
            r = moving(x, .4)
            x = x / r.max(); c = 0.
            if n is not None:
                key = '/'.join(p)
                if key not in self.f:
                    self.f[key] = tune(x, n)[0]; json.dump(self.f, open(self.facts, 'w'))
                c = self.f[key]
            self.have[p] = (x.astype(np.float32), c)
        return self.have[p]


def moving(x, w, hop=.01):
    """The level (RMS) in windows of w seconds."""
    w = min(int(w * SR), len(x)); c = np.concatenate([[0], np.cumsum((x ** 2).mean(1))]); a = np.arange(0, len(x) - w + 1, int(hop * SR))
    return np.sqrt(np.maximum(c[a + w] - c[a], 0) / w)


def tune(x, n, wide=75):
    """Cents away from note n, and how much of the sound lies on the overtones of n."""
    y = x[int(.12 * SR):int(2.6 * SR)].mean(1); m = 1 << 19; S = np.abs(np.fft.rfft(y * np.hanning(len(y)), m)); f = np.arange(len(S)) * (SR / m)
    S = S / np.sqrt((S ** 2).sum()); c = np.arange(-wide, wide + .1, 1.); q = hz(n) * 2 ** (c / 1200)
    sc = sum(np.interp(q * k, f, S) / k ** .5 for k in range(1, 7))
    return float(c[np.argmax(sc)]), float(sc.max())


if __name__ == '__main__' and sys.argv[1:2] == ['check']:
    H = Shelf()
    for i in sys.argv[2:]:
        s = H.all(i); lo = [q for q in s if q[1] == 0]; pick = lo[::max(1, len(lo) // 4)][:5]; fetch({q[2] for q in pick})
        for n, v, p in pick:
            x, _ = H.get(i, n, p); r = {o: tune(x, n + o) for o in (-24, -12, 0, 12, 24)}; b = max(r, key=lambda o: r[o][1] * (1 if o == 0 else .9))
            L = to_db(moving(x, .1, .05)); on = np.where(L > -12)[0]
            print(f'{i:9s} {os.path.basename(p[1]):42s} is {name(n):4s} best octave {b:+3d} cents {r[0][0]:+4.0f} sure {r[0][1]:.2f} ({r[b][1]:.2f}) | {len(x) / SR:4.1f} s, strong {on[0] * .05:.2f}-{on[-1] * .05:.2f}', flush=True)
