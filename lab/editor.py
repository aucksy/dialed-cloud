"""The watch's own editor: hold the dial, press the pencil, go to the number fields, and touch each one.   editor.py <list> <shard> <shards>
list: name | Face      pictures shots/<name>-<step>.png, the words on the screen shots/<name>-<step>.xml"""
import json, math, os, re, shutil, subprocess, sys, time
import xml.etree.ElementTree as ET
src, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs('shots', exist_ok=True)


def adb(*a, t=40, out=False):
    try: r = subprocess.run(['adb', *a], timeout=t, capture_output=True); return r.stdout if out else r.stdout.decode(errors='replace').strip()
    except subprocess.TimeoutExpired: print('timeout', a); return b'' if out else ''
sh = lambda c, **k: adb('shell', c, **k)
top = lambda: sh('dumpsys activity activities | grep -m1 topResumedActivity')[-110:]


def see(name):
    open(f'shots/{name}.png', 'wb').write(adb('exec-out', 'screencap', '-p', out=True))
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml'); x = sh('cat /sdcard/u.xml'); open(f'shots/{name}.xml', 'w', encoding='utf-8').write(x)
    n = [(re.findall(r' (?:text|content-desc)="([^"]+)"', k), [int(v) for v in re.search(r'bounds="\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]"', k).groups()]) for k in re.findall(r'<node[^>]*>', x)]
    n = [(' / '.join(w), b) for w, b in n if w]; print('  ', name, top(), '|', n[:14]); return n


def arc(b):
    """the box round the middle of a bow: a finger goes there"""
    g = lambda k: float(b.get(k)); r, a = g('width') / 2 - g('thickness') / 2, math.radians((g('startAngle') + g('endAngle')) / 2); x, y = g('centerX') + r * math.sin(a), g('centerY') - r * math.cos(a); return x, y, x, y


def leave():
    """out of the editor, back to the dial: HOME on the dial opens the list of apps, so look first"""
    sh('am force-stop com.google.android.wearable.sysui.watchface.editor'); sh('input keyevent KEYCODE_SLEEP'); time.sleep(2); sh('input keyevent KEYCODE_WAKEUP'); time.sleep(2)
    for _ in range(5):
        t = top(); print('   leave:', t)
        if re.search('launcher|watchface', t, re.I) and not re.search('edit|picker|chooser|provider', t, re.I): return
        sh('input keyevent KEYCODE_BACK'); time.sleep(1.5)


def home():
    for _ in range(10):
        t = top()
        if t and not re.search('charging|setup|oobe|hello|welcome|provision|retail|editor|picker|customiz', t, re.I): return
        sh('input keyevent KEYCODE_HOME'); time.sleep(1.5)


for c in ('settings put global device_provisioned 1', 'settings put secure user_setup_complete 1', 'dumpsys battery unplug', 'dumpsys battery set status 3', 'dumpsys battery set level 78', 'settings put global auto_time 0', 'cmd alarm set-timezone UTC', 'settings put system screen_off_timeout 1800000', 'settings put global heads_up_notifications_enabled 0'): sh(c)
time.sleep(4); home(); W = int(re.findall(r'(\d+)x(\d+)', sh('wm size'))[-1][0]); Z = W / 480; M = W // 2
for k in ('SLEEP', 'WAKEUP'): sh(f'input keyevent KEYCODE_{k}'); time.sleep(2)
SPOT = json.load(open('lab/spots.json')) if os.path.exists('lab/spots.json') else {}      # where the numbers stand: python lab/spots.py
rows = [[p.strip() for p in (l + '||').split('|')[:3]] for l in open(src) if l.strip()][shard::shards]
for i, (name, face, tg) in enumerate(rows):
    d = 'x_' + name; shutil.copytree(face, d); wf = f'{d}/app/src/main/res/raw/watchface.xml'; x = open(wf, encoding='utf-8').read()
    pkg = f'lab.e{shard}n{i}'; r = subprocess.run([sys.executable, 'lab/pack.py', d, 'f.apk', pkg], capture_output=True, text=True)
    if r.returncode: print('::error::pack', name, r.stdout, r.stderr[-900:]); continue
    print('==', name, face, adb('install', '-r', '--no-incremental', 'f.apk', t=90).splitlines()[-1:])
    print(sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')[-70:]); time.sleep(7); home(); see(f'{name}-0')
    def hold():
        sh(f'input swipe {M} {M} {M} {M} 1800'); time.sleep(3.5); return see(f'{name}-1hold')
    n = hold()
    go = [b for w, b in n if re.search('edit|customi|pencil', w, re.I)]; x0, y0 = ((go[0][0] + go[0][2]) // 2, (go[0][1] + go[0][3]) // 2) if go else (M, int(W * .9))
    print('   pencil', go, x0, y0); sh(f'input tap {x0} {y0}'); time.sleep(5); n = see(f'{name}-2edit0'); last = None
    for p in range(1, 5):
        sh(f'input swipe {int(W * .8)} {M} {int(W * .2)} {M} 250'); time.sleep(2.2); n = see(f'{name}-2edit{p}')
        if any(re.search('complication|^Battery|^Step count|^Day |^Date|Unread|World clock|Heart', w, re.I) and b[2] - b[0] < W * .95 for w, b in n): break      # the page with the number fields
        now = open(f'shots/{name}-2edit{p}.png', 'rb').read()
        if now == last: break
        last = now
    print('   ', sh('logcat -d | grep -iE "ComplicationSlot|editor" | tail -5')[:900])
    for m in re.finditer(r'<ComplicationSlot\b.*?</ComplicationSlot>', x, re.S):  # a finger on the middle of each field
        s = ET.fromstring(m.group(0)); b = next(c for c in s if c.tag.startswith('Bounding')); ox, oy = float(s.get('x')), float(s.get('y'))
        if b.tag == 'BoundingArc': a, q, c_, e = arc(b)
        else: a, q = float(b.get('x')), float(b.get('y')); c_, e = a + float(b.get('width')), q + float(b.get('height'))
        k = s.get('slotId'); w_ = [v for v in SPOT.get(name, {}).get(k, [])]; cx, cy = (int(w_[0] * Z), int(w_[1] * Z)) if w_ else (int((ox + (a + c_) / 2) * Z), int((oy + (q + e) / 2) * Z));      # a finger goes to the number, not to the middle of the field print(f'   field {k}: finger at {cx},{cy}'); sh(f'input tap {cx} {cy}'); time.sleep(4)
        for _ in range(4):      # the list of apps comes: choose Alarm, and the picture after it shows which field changed
            n = see(f'{name}-3list{k}'); a_ = [b for w, b in n if w.startswith('Alarm')]
            if a_: break
            time.sleep(2)
        if a_: sh(f'input tap {(a_[0][0] + a_[0][2]) // 2} {(a_[0][1] + a_[0][3]) // 2}')
        else: print(f'::error::{name} field {k}: no list'); sh('input keyevent KEYCODE_BACK')
        for _ in range(5):
            time.sleep(2)
            if 'FaceEditor' in top(): break
        else: sh('input keyevent KEYCODE_BACK'); time.sleep(2)
        see(f'{name}-4set{k}')
    leave()
