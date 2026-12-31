#!/usr/bin/env python3
"""What does each number do on a watch that has given no permission? Does it live, what does a tap do?"""
import os, re, subprocess, sys, time
sys.argv = ['shoot.py', 'lab/tour.txt', '0', '1']
exec(open('lab/shoot.py', encoding='utf-8').read().split('\nrows = []')[0])
RT = 'com.google.wear.watchface.runtime'
P = {'DATA': ['com.google.android.wearable.permission.RECEIVE_COMPLICATION_DATA', 'com.google.android.wearable.permission.RECEIVE_COMPLICATION_DATA_PRIVILEGED'],
     'HEART': ['android.permission.BODY_SENSORS', 'android.permission.health.READ_HEART_RATE'], 'STEPS': ['android.permission.ACTIVITY_RECOGNITION']}
n = 0


def wear(face, *conf):
    global n
    n += 1
    pkg = f'lab.why{n}'
    r = subprocess.run([sys.executable, 'lab/pack.py', face, 'f.apk', pkg, *conf], capture_output=True, text=True)
    if r.returncode:
        print('pack failed', r.stdout, r.stderr[-1500:])
    print(face, adb('install', '-r', '--no-incremental', 'f.apk', t=60).splitlines()[-1:])
    adb('logcat', '-c')
    print('  set:', sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')[-60:])
    time.sleep(7)
    sh('input keyevent KEYCODE_WAKEUP')
    home()


def top():
    return sh('dumpsys activity activities | grep -m1 topResumedActivity')[-110:]


def tap(what, x, y):
    before = top()
    adb('logcat', '-c')
    sh(f'input tap {x} {y}')
    time.sleep(2.5)
    after = top()
    say = [ln[31:200] for ln in sh("logcat -d | grep -iE 'START u0|omplication.*tap|tap.*omplication|DWF'").splitlines()][:3]
    print(f'  TAP {what}:', 'NOTHING' if after == before else 'OPENS ' + after, say)
    if after != before:
        cap(f'tap-{n}-{what}')
    sh('input keyevent KEYCODE_HOME')
    time.sleep(1)
    home()


def news(k):
    for i in range(k):
        print('  note:', sh(f"cmd notification post -S bigtext -t 'Hello {n}{i}' tag{n}{i} 'words {i}'")[-80:])


def slots():
    for ln in sh("logcat -d | grep -iE 'omplication'").splitlines()[:45]:
        print('     ', ln[19:260])


setup()
print(sh('dumpsys -l | grep -iE "compl|watchface|wear|health"'))
print(sh(f'dumpsys package {RT} | grep -E "versionName|permission"'))
print('providers:', sh("dumpsys package | grep -iE 'omplication.*(Provider|DataSource)' | sort -u")[:3500])
size = int(re.findall(r'(\d+)x', sh('wm size'))[-1]) / 480
at = lambda x, y: (round(x * size), round(y * size))
def beat():
    print('  heart:', sh("logcat -d | grep -iE 'heartRate|HealthProvider|ermission' | tail -4")[:900])


ASK = os.environ.get('ASK', '4')
LIVE = ['Weave', 'Pebbles', 'Aloft', 'Circuit', 'Columns', 'Elixir', 'Facet', 'Loop', 'Meter', 'Orbit', 'Pace', 'Summit', 'Swirl', 'Turbine', 'Woofer']
MOVED = {'Aloft': {1: (74, 324), 5: (404, 287)}}  # its balloons fly: their place depends on the number


def spots(face):
    """where the words of each number stand (forge/touch.py knows)"""
    sys.path.insert(0, 'forge')
    from touch import places
    return MOVED.get(face) or {int(i): at_[0] for i, _, at_ in places(f'Lucent-{face}/app/src/main/res/raw/watchface.xml') if at_}


def on_face():
    return 'SysUiActivity' in top()


def bare():
    """Nothing over the face: HOME closes a message or a panel; on the bare face it opens the list of apps, and the next HOME closes that."""
    for _ in range(4):
        sh('input keyevent KEYCODE_HOME')
        time.sleep(1.3)
        if on_face():
            return


if ASK == '3':  # the finished faces: does the pulse live, and what does a tap on each number open?
    W = 'com.google.android.wearable.healthservices'
    sh(f'am broadcast -a whs.USE_SYNTHETIC_PROVIDERS {W}')
    for k in P['HEART'] + P['STEPS']:
        sh(f'pm grant {RT} {k}')
    wear('Lucent-Pebbles')
    news(3)
    time.sleep(3)
    bare()
    for i, go in enumerate(['whs.synthetic.user.START_WALKING', 'whs.synthetic.user.START_EXERCISE --ei exercise_options_duration_secs 120 --ei exercise_options_average_heart_rate 122', '', '']):
        if go:
            print('  body:', sh(f'am broadcast -a {go} {W}')[-80:])
        time.sleep(12)
        cap(f'pulse-{i}')
        beat()
    end = time.time() + 600
    for face in LIVE:
        if time.time() > end:
            print('no time for', face); continue
        wear('Lucent-' + face)
        time.sleep(1)
        bare()
        cap(f'live-{face}-1')
        for i, (x, y) in sorted(spots(face).items()):
            if not on_face():  # a tap counts only when the face was really there before it
                bare()
            adb('logcat', '-c')
            sh('input tap %d %d' % at(x, y))
            time.sleep(1.8)
            print(f'  TAP {face} {i} at {x:.0f},{y:.0f}:', [re.sub(r'flg=.*?cmp=', 'cmp=', ln[31:230]) for ln in sh("logcat -d | grep -E 'START u0|DWF:Launch'").splitlines()][:3], 'top:', top()[-60:])
    beat()
    sys.exit()
if ASK == '4':  # what does the runtime do with a beat of the heart?
    import glob
    path = sh(f'pm path {RT}').splitlines()[0].split(':', 1)[1].strip()
    os.makedirs('rt', exist_ok=True)
    print('runtime', path, adb('pull', path, 'rt/rt.apk', t=120)[-80:])
    subprocess.run('cd rt && unzip -qo rt.apk "classes*.dex"', shell=True)
    dump = sorted(glob.glob(os.environ['ANDROID_HOME'] + '/build-tools/*/dexdump'))[-1]
    text = []
    for dex in sorted(glob.glob('rt/classes*.dex')):
        text += subprocess.run([dump, '-d', dex], capture_output=True, text=True, errors='replace').stdout.split('\nClass #')
    print(len(text), 'classes')
    name = lambda c: (re.search(r"Class descriptor  : '([^']+)'", c) or [0, '?'])[1]
    lean = lambda c: '\n'.join(re.sub(r'^[0-9a-f]+: [0-9a-f .]+ *\|', ' ', ln) for ln in c.splitlines() if not re.search(r'positions|locals|0x[0-9a-f]+ line=|reg=|catches|debug|registers|insns size|outs|ins  ', ln))
    home_ = next(name(c) for c in text if 'PassiveMonitoringClient onRegistered already' in c)
    kept = re.findall(r"name +: '(\w+)'\n +type +: 'Ljava/util/Optional;'", next(c for c in text if name(c) == home_))
    print('the store:', home_, 'keeps', kept)
    reads = re.compile(r'iget-object [^\n]*' + re.escape(home_) + r'\.(' + '|'.join(kept) + r'):Ljava/util/Optional;')
    hot = [c for c in text if reads.search(c) or 'HeartRateAccuracy$SensorStatus;.ACC' in c]
    print('who reads it:', [name(c) for c in hot])
    with open('shots/health.txt', 'w') as out:
        for c in hot:
            out.write('\n##### ' + name(c) + '\n' + lean(c)[:60000])
    # and the number itself, with a body made of words and then with the sensor of the emulator
    W = 'com.google.android.wearable.healthservices'
    for k in P['HEART'] + P['STEPS']:
        sh(f'pm grant {RT} {k}')
    subprocess.run([sys.executable, 'lab/probe2.py'], check=True)
    wear('lab/probe')
    print('sensors:', adb('emu', 'sensor', 'status')[:900])
    for bpm in (84, 96, 131):
        print('  sensor', bpm, adb('emu', 'sensor', 'set', 'heart-rate', str(bpm))[-80:])
        time.sleep(14)
        cap(f'sensor-{bpm}')
        beat()
    sh(f'am broadcast -a whs.USE_SYNTHETIC_PROVIDERS {W}')
    sh(f'am broadcast -a whs.synthetic.user.START_EXERCISE --ei exercise_options_duration_secs 120 --ei exercise_options_average_heart_rate 122 {W}')
    for i in range(3):
        time.sleep(12)
        cap(f'made-{i}')
        beat()
    wear('lab/probe')  # worn again while the heart beats
    time.sleep(6)
    cap('made-again')
    beat()
    print(sh(f"logcat -d | grep -iE 'heart|DWF|whs|HealthServ' | tail -60")[:9000])
    sys.exit()
if ASK == '2':  # who gets the tap, and the pulse before its first beat
    subprocess.run([sys.executable, 'lab/probe2.py'], check=True)
    for k in P['HEART']:
        print('  taken', k, sh(f'pm revoke {RT} {k}')[:200] or 'yes')
    wear('lab/probe')
    cap('ask')  # the question of the watch
    beat()
    sh('input keyevent KEYCODE_BACK')
    time.sleep(2)
    home()
    cap('no-answer')
    wear('lab/probe')
    cap('ask-again')
    sh(f'pm grant {RT} android.permission.health.READ_HEART_RATE')
    time.sleep(2)
    home()
    for i in range(3):
        cap(f'allowed-{i}')
        time.sleep(5)
    beat()
    wear('lab/probe')
    cap('worn-again')
    for w, x, y in (('A-picked-battery-above-heart', 145, 122), ('B-empty-above-heart', 145, 172), ('N-date-above-message', 145, 272), ('go-in-slot', 345, 122), ('own-above-steps', 345, 172), ('M-left', 270, 222), ('P-right', 440, 222), ('both', 350, 222)):
        tap(w, *at(x, y))
    cap('end')
    wear('Lucent-Pebbles')
    slots()
    time.sleep(4)
    cap('pebbles')
    sys.exit()
for step, take in (('all', []), ('nodata', ['DATA']), ('noheart', ['HEART', 'STEPS'])):
    print('=====', step)
    for k in take:
        for p in P[k]:
            print('  taken', p, sh(f'pm revoke {RT} {p}')[:200] or 'yes')
    print(sh(f'dumpsys package {RT} | grep -E "granted="'))
    wear('lab/probe')
    slots()
    cap(f'probe-{step}-1')
    news(3)
    time.sleep(6)
    sh('input keyevent KEYCODE_WAKEUP')
    home()
    cap(f'probe-{step}-2')
    for i, w in enumerate(['steps', 'heart', 'note', 'power', 'under-empty']):
        tap('own-' + w, *at(110, 132 + i * 50))
    for i, w in enumerate(['HEART', 'NOTE', 'STEPS', 'BATTERY', 'SUN', 'WORLD', 'DAY']):
        tap('slot-' + w, *at(320, 92 + i * 46))
    wear('Lucent-Pebbles')
    cap(f'pebbles-{step}')
    tap('pebbles-heart', *at(60, 255))
print(sh('dumpsys activity service com.google.android.wearable.app 2>/dev/null | grep -iA3 complication | head -80')[:4000])
