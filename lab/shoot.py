#!/usr/bin/env python3
"""Photograph faces on the running emulator.

  shoot.py <tour file> <shard> <shards>

Each tour line:  name | FaceDir | config overrides | options
  overrides:  theme=2 pureBlack=TRUE
  overrides also: slots=ABC, slot1=STEP_COUNT:SHORT_TEXT (see pack.py)
  options:    log=1 (what the watch says about the slots)  take=STEPS,HEART,DATA (without these permissions)  time=22:14:05  date=2026-06-17  zone=Asia/Kolkata (time and date are those of Greenwich)  tilt=3:2:9  aod=0  batt=34  wait=8  wake=1  dark=4  naps=20  night=15  ticks=0913 (slots=X)  tick=0913 (with naps)  late=8  doze=1  letters=0 (the fonts without their own weights)
Every shot writes shots/<name>.png (awake) and shots/<name>~aod.png (ambient).
wake=1 also films the watch as it wakes: shots/<name>~wake.mp4 (forge/strip.py turns it into a sheet of frames).
"""
import calendar, os, re, subprocess, sys, time

tour, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
os.makedirs('shots', exist_ok=True)


def adb(*a, t=25, out=False):
    try:
        r = subprocess.run(['adb', *a], timeout=t, capture_output=True)
        return r.stdout if out else r.stdout.decode(errors='replace').strip()
    except subprocess.TimeoutExpired:
        print('timeout', a)
        return b'' if out else ''


def sh(c, **k):
    return adb('shell', c, **k)


def cap(name):
    for _ in range(3):
        png = adb('exec-out', 'screencap', '-p', out=True)
        if png[:4] == b'\x89PNG':
            open(f'shots/{name}.png', 'wb').write(png)
            return
        time.sleep(1)
    print('::warning::no picture for', name)


def clock(date, hms):
    y, m, d = map(int, date.split('-'))
    h, mi, s = (list(map(int, hms.split(':'))) + [0])[:3]
    sh(f'cmd alarm set-time {calendar.timegm((y, m, d, h, mi, s)) * 1000}')


def setup():
    for c in ('settings put global device_provisioned 1', 'settings put secure user_setup_complete 1',
              'dumpsys battery unplug', 'dumpsys battery set status 3', 'dumpsys battery set level 78',
              'settings put global auto_time 0', 'cmd alarm set-timezone UTC',
              'settings put global ambient_enabled 1', 'settings put secure doze_always_on 1',
              'settings put system screen_off_timeout 1800000', 'settings put global heads_up_notifications_enabled 0'):
        sh(c)
    time.sleep(4)
    home()


def home():
    """Leave the first-run and charging screens. Returns when the watch face is on top."""
    for _ in range(12):
        top = sh('dumpsys activity activities | grep -m1 topResumedActivity')
        if top and not re.search('charging|setup|oobe|hello|welcome|provision|retail', top, re.I):
            return
        print('   not home yet:', top[-90:])
        sh('input keyevent KEYCODE_HOME')
        time.sleep(1.5)


def hung():
    """After many naps the test watch itself can hang: also awake it is black, for each face that comes after (31 Dec 2026). Then a black photo says nothing about a face."""
    for _ in range(3):
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(1.2)
        if len(adb('exec-out', 'screencap', '-p', out=True)) > 3000:
            return False
        sh('input keyevent KEYCODE_HOME')
    return True


def revive(pkg=None):
    print('   the test watch hangs: it starts again')
    adb('reboot')
    time.sleep(15)
    adb('wait-for-device', t=120)
    for _ in range(60):
        if sh('getprop sys.boot_completed') == '1':
            break
        time.sleep(3)
    time.sleep(12)
    setup()
    if pkg:
        print('  ', sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')[-60:])
        time.sleep(8)


def film(name, key='KEYCODE_WAKEUP', end='wake'):
    p = subprocess.Popen(['adb', 'shell', 'screenrecord', '--time-limit', '4', '--bit-rate', '16000000', '/sdcard/w.mp4'])
    time.sleep(1.0)
    sh('input keyevent ' + key)
    p.wait(timeout=20)
    adb('pull', '/sdcard/w.mp4', f'shots/{name}~{end}.mp4')


rows = []
for ln in open(tour, encoding='utf-8'):
    ln = ln.split('#')[0].strip()
    if ln:
        rows.append([p.strip() for p in (ln + '|||').split('|')[:4]])
rows = rows[shard::shards]
setup()
RUNTIME = 'com.google.wear.watchface.runtime'
if os.path.exists('source.apk'):  # the app with test data for the slots
    print('test data:', adb('install', '-r', '-g', 'source.apk', t=60).splitlines()[-1:])
    for p in ('com.google.android.wearable.permission.RECEIVE_COMPLICATION_DATA', 'com.google.android.wearable.permission.RECEIVE_COMPLICATION_DATA_PRIVILEGED'):
        print('  ', p[-34:], sh(f'pm grant {RUNTIME} {p}')[:160] or 'given')
print(sh(f"dumpsys package {RUNTIME} | grep -E 'versionName|permission.*granted'"))
bad = 0
for i, (name, face, conf, opts) in enumerate(rows):
    o = dict(p.split('=', 1) for p in opts.split())
    pkg = f'lab.s{shard}n{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', face, 'f.apk', pkg, *conf.split()], capture_output=True, text=True, env={**os.environ, 'LETTERS': o.get('letters', '1')})
    if r.returncode:
        print(f'::error::{name}: pack failed\n{r.stdout}\n{r.stderr[-1500:]}')
        bad += 1
        continue
    if i and o.get('naps') and hung():
        revive()
    print(name, adb('install', '-r', '--no-incremental', 'f.apk', t=60).splitlines()[-1:])
    sh(f"cmd alarm set-timezone {o.get('zone', 'UTC')}")                                  # zone=Asia/Kolkata: the watch lives there; time= and date= stay those of Greenwich
    clock(o.get('date', '2026-06-17'), o.get('time', '10:08:36'))
    sh(f"dumpsys battery set level {o.get('batt', 78)}")
    adb('emu', 'sensor', 'set', 'acceleration', o.get('tilt', '0:0:9.81'))
    adb('logcat', '-c')
    for p in o.get('take', '').split(','):  # take=STEPS,HEART: what if the watch does not allow it?
        for full in {'STEPS': ['android.permission.ACTIVITY_RECOGNITION'], 'HEART': ['android.permission.BODY_SENSORS', 'android.permission.health.READ_HEART_RATE'], 'DATA': ['com.google.android.wearable.permission.RECEIVE_COMPLICATION_DATA']}.get(p, []):
            print('   taken:', full, sh(f'pm revoke {RUNTIME} {full}')[:160])
    if o.get('start'):  # start=3: the test app (slots=X) begins with these words
        sh(f"am broadcast -n com.dialed.probe/.Tick -f 32 --ei n {o['start']}")
    res = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if 'result=1' not in res:
        print(f'::error::{name}: not accepted: {res}')
        bad += 1
        continue
    if i == 0:  # a first sleep and wake clears the system's one-time Hello screen
        for k in ('SLEEP', 'WAKEUP'):
            sh(f'input keyevent KEYCODE_{k}')
            time.sleep(2)
    time.sleep(float(o.get('wait', 5)))
    sh('input keyevent KEYCODE_WAKEUP')
    home()
    for _ in range(4 if o.get('take') else 0):  # the watch asks for what we took: press "Don't allow", as a wearer may
        if 'permission' not in sh('dumpsys activity activities | grep -m1 topResumedActivity').lower():
            break
        w, h = map(int, re.findall(r'(\d+)x(\d+)', sh('wm size'))[-1])
        sh(f'input tap {w // 2} {h * 93 // 100}')
        time.sleep(3)
    print('   on top:', sh('dumpsys activity activities | grep -m1 topResumedActivity')[-100:], '|', sh('dumpsys window | grep -m1 mCurrentFocus')[-90:])
    cap(name)
    failed = sorted(set(re.findall(r'DWF:Expression: (.*) failed', sh("logcat -d | grep 'DWF:Expression'"))))
    if failed:  # the watch drops such a part without a word on the screen
        print(f'::error::{name}: the watch does not understand {failed[:4]}')
        bad += 1
    for ln in sh("logcat -d | grep -iE 'DWF|wff' | grep -E ' [EW] ' | grep -vE 'Path is empty|FrameTimer|channel'").splitlines()[:12]:
        print('   ', ln[:220])
    if o.get('log'):
        for ln in sh("logcat -d | grep -E 'WearComplicationProvider|WearHealthProvider|default provider|NO_PERMISSION|ComplicationSlotFactory'").splitlines()[:40]:
            print('     ', ln[31:230])
    if o.get('film'):  # film=10:59:54:8 = eight seconds from that time on, awake (also 2 or 3 of them, with commas between)
        for k, f_ in enumerate(o['film'].split(',')):
            hms, secs = f_.rsplit(':', 1)
            sh('input keyevent KEYCODE_WAKEUP')
            clock(o.get('date', '2026-06-17'), hms)
            time.sleep(1.2)
            adb('shell', 'screenrecord', '--time-limit', secs, '--bit-rate', '16000000', '/sdcard/f.mp4', t=int(secs) + 20)
            adb('pull', '/sdcard/f.mp4', f'shots/{name}~film{k}.mp4')
    for c in o.get('pre', '').split(','):  # pre=settings+put+global+x+1: any command of the watch (^ stands for a pipe), before the photos of going dark
        if c: print('   ', c, sh(c.replace('+', ' ').replace('^', chr(124)))[:3000])
    if o.get('dark'):  # dark=1: a film of the watch going dark, <name>~dark.mp4
        film(name, 'KEYCODE_SLEEP', 'dark')
        for r in range(int(o['dark']) - 1):  # dark=4: also three rows of photos, one after another as fast as the watch can (the film jumps over the fade): <name>~dark<row>-<photo>.png, the times stand in the log
            sh('input keyevent KEYCODE_WAKEUP')
            time.sleep(2.5)
            print('   dark', r, sh('rm -f /sdcard/b*.png; (sleep 0.%d; %s) & for i in 00 01 02 03 04 05 06 07 08 09 10 11 12 13 14; do screencap -p /sdcard/b$i.png; date +%%s.%%N | cut -c8-14; done; wait' % (2 + r % 8, 'true' if o.get('by') == 'time' else 'input keyevent KEYCODE_SLEEP'), t=60).split())
            for k in range(15):
                adb('pull', f'/sdcard/b{k:02d}.png', f'shots/{name}~dark{r}-{k:02d}.png')
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(2)
    for k in range(int(o.get('naps', 0))):  # naps=20: goes to sleep so many times, one photo 3 seconds later. Now and then the test watch stops half way through the fade: only so it can be seen (<name>~nap<k>.png); nap=9: the photo 9 seconds later
        if hung():
            revive(pkg)
            clock(o.get('date', '2026-06-17'), o.get('time', '10:08:36'))
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(1.2 + k % 4 * .5)
        if o.get('tick'):  # tick=0913: new words for the slots (slots=X) just before the watch goes dark
            sh(f"am broadcast -n com.dialed.probe/.Tick -f 32 --ei n {o['tick'][k % len(o['tick'])]}")
            time.sleep(k % 5 * .15)
        sh('input keyevent KEYCODE_SLEEP')
        time.sleep(float(o.get('nap', 3)))
        cap(f'{name}~nap{k:02d}')
        print('   nap', k, sh("dumpsys power | grep -m1 mWakefulness="))  # Dozing with the whole dial still as in the day can be the face (late= tells more; HOWTO, Going dark late)
    if o.get('night'):  # night=15: sleeps on, a photo each 10 seconds, so many: does a new minute come up in the always-on view? (<name>~night<k>.png)
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(2)
        sh('input keyevent KEYCODE_SLEEP')
        for k in range(int(o['night'])):
            time.sleep(10)
            cap(f'{name}~night{k:02d}')
            print('   ', k, sh('date +%H:%M:%S'))
    if o.get('ticks'):  # ticks=0913807 with slots=X: rests, and before each new minute the slots get the next words from the test app (0 = source A, 1 = B ... 9 = no data): the watch draws them with the new minute. Photos <name>~tick<k>-<n>.png, the last one awake
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(2)
        sh('input keyevent KEYCODE_SLEEP')
        time.sleep(4)
        cap(f'{name}~tick00')
        for k, n in enumerate(o['ticks']):
            sh(f'am broadcast -n com.dialed.probe/.Tick -f 32 --ei n {n}')
            time.sleep(3)
            clock(o.get('date', '2026-06-17'), f'10:{20 + k}:57')
            time.sleep(8)
            cap(f'{name}~tick{k + 1:02d}-{n}')
            print('   tick', k + 1, sh('date +%H:%M:%S'))
        for ln in sh('logcat -d | grep LABTICK').splitlines()[-40:]:
            print('     ', ln[6:14], ln[-40:])
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(3)
        cap(f'{name}~tickwake')
    if o.get('late') or o.get('doze'):  # late=8: goes dark so many times, photos 2, 3, 4, 6 and 10 seconds after the key, and beside each what the watch says of itself (<name>~late<k>-<s>.png; the log has the true times). The last nap goes on to 30 seconds. doze=5: only the words, at 2, 3, 6 and 15 seconds, and after the last nap one photo (<name>~rest.png) and all the watch wrote (<name>.txt). The same steps for each face
        many = int(o.get('late') or o['doze'])
        for k in range(many):
            sh('input keyevent KEYCODE_WAKEUP')
            time.sleep(1.2)
            if len(adb('exec-out', 'screencap', '-p', out=True)) < 3000 and 'Control' not in face:  # black also awake: the test watch hangs (a white control is as small a photo)
                revive(pkg)
            sh('input keyevent KEYCODE_WAKEUP')
            time.sleep(1.2 + (k + shard) % 4 * .5)
            sh('logcat -c')
            photos = '2 3 4 6 10' if o.get('late') else ''
            times = photos + (' 15 20 30' if k == many - 1 else '') if photos else '2 3 6 15'
            print(sh("""rm -f /sdcard/l*.png; now() { date +%s%3N; }; input keyevent KEYCODE_SLEEP; T=$(now)
for s in """ + times + """; do
  while [ $(($(now) - T)) -lt $((s * 1000)) ]; do sleep 0.05; done
  A=$(($(now) - T)); W=$(dumpsys power | grep -m1 -o 'mWakefulness=[A-Za-z]*'); D=$(dumpsys display | grep -m1 -o 'mScreenState=[A-Z_]*')
  case " """ + photos + """ " in *" $s "*) screencap -p /sdcard/l$s.png;; esac
  echo "   LATE """ + f'{name} {k}' + """ $s $A $W $D"
  if [ $s = 10 ] || [ $s = 30 ]; then dumpsys power | grep -E '(WAKE_LOCK|DRAW|DOZE)[^=]* .*(ACQ|uid)' | sed 's/^ */      LOCK /' | cut -c1-200; fi
done""", t=90))
            if o.get('doze') and k == many - 1:
                cap(name + '~rest')
                open(f'shots/{name}.txt', 'w', encoding='utf-8').write(sh('logcat -d -v time', t=40))
            for s_ in photos.split():
                adb('pull', f'/sdcard/l{s_}.png', f'shots/{name}~late{k:02d}-{int(s_):02d}.png')
            for ln in sh("logcat -d -v time | grep -iE 'screen state|display state|DOZE|WatchFaceRenderer|AmbientTaskStateMachine|DRAW_WAKE' | grep -vE 'avc|chatty|dreamland'").splitlines()[:40 if k == many - 1 else 12]:
                print('       LOG', ln[6:220])
    if o.get('aod', '1') == '1':
        sh('input keyevent KEYCODE_SLEEP')
        time.sleep(3.2)
        cap(name + '~aod')
        if o.get('wake'):
            film(name)
        sh('input keyevent KEYCODE_WAKEUP')
        time.sleep(0.8)
sys.exit(1 if bad else 0)
