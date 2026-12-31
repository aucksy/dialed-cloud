#!/usr/bin/env python3
"""How smooth is a part that follows the hand? Tilts the test watch like a wrist (with the small shake of a hand) and films it.
  tilt.py <shard> <shards>
Small scenes first (a box that follows the tilt in different ways), then real faces, as they are and with each tilt move carried by an Animation.
"""
import math, os, random, re, shutil, socket, subprocess, sys, threading, time
shard, shards = int(sys.argv[1]), int(sys.argv[2])
src = open('lab/shoot.py', encoding='utf-8').read().split('\nrows = []')[0].replace('tour, shard, shards = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])', '')
exec(src)
V = '225 + clamp([ACCELEROMETER_ANGLE_X] / 45, -1, 1) * 190'


def box(row, inner):
    return f'<Group name="r{row}" x="0" y="0" width="480" height="480">{inner}<PartDraw x="0" y="{[90, 220, 350][row]}" width="30" height="40"><Rectangle x="0" y="0" width="30" height="40"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group>'


raw = lambda r=0: box(r, f'<Transform target="x" value="{V}"/>')
gyro = lambda r=0: box(r, f'<Gyro x="{V}"/>')
an = lambda d, k, f=None, r=0: box(r, f'<Transform target="x" value="{V}"><Animation duration="{d}" interpolation="{k}"' + (f' fps="{f}"' if f else '') + '/></Transform>')
hand = '<AnalogClock x="0" y="0" width="480" height="480"><SecondHand resource="wand" x="235" y="270" width="10" height="200" pivotX="0.5" pivotY="-0.15"><Sweep frequency="SYNC_TO_DEVICE"/></SecondHand></AnalogClock>'
MS = ' + [SECOND_MILLISECOND] * 0.0001'          # changes nothing you see, but the value now changes all the time
A = '225 + clamp([ACCELEROMETER_X] / 6.9, -1, 1) * 190'
to = lambda v, d=None, k='LINEAR', r=0, t='Transform': box(r, f'<Transform target="x" value="{v}"' + (f'><Animation duration="{d}" interpolation="{k}"/></Transform>' if d else '/>'))
part = lambda n: f'<PartAnimatedImage x="60" y="400" width="360" height="40"><AnimationController play="ON_VISIBLE" repeat="TRUE" loopCount="0"/><AnimatedImage resource="mv{n}" format="WEBP"/></PartAnimatedImage>'
tick = '<Group name="d" x="0" y="0" width="480" height="480"><Transform target="angle" value="[SECOND] * 6"><Animation duration="1" interpolation="LINEAR" angleDirection="CLOCKWISE"/></Transform><PartDraw x="235" y="300" width="10" height="150"><Rectangle x="0" y="0" width="10" height="150"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group>'
run = '<Group name="d" x="0" y="0" width="480" height="480"><Transform target="angle" value="[SECOND_MILLISECOND] * 6"/><PartDraw x="235" y="300" width="10" height="150"><Rectangle x="0" y="0" width="10" height="150"><Fill color="#ffffffff"/></Rectangle></PartDraw></Group>'
T45 = 'clamp([ACCELEROMETER_ANGLE_X] / 45, -1, 1)'
dot = '<PartDraw x="230" y="230" width="4" height="4"><Rectangle x="0" y="0" width="4" height="4"><Fill color="#ff333333"/></Rectangle></PartDraw>'
lead = lambda name, v, d: f'<Group name="{name}" x="0" y="0" width="480" height="480"><Transform target="angle" value="{v}"><Animation duration="{d}" interpolation="LINEAR"/></Transform><Reference name="{name}" source="angle" defaultValue="0"/>{dot}</Group>'
follow = lambda name: box(0, f'<Transform target="x" value="225 + [REFERENCE.{name}] * 4.2222"/>')
REF = lambda d, extra='': lead('hx', T45 + ' * 45' + extra, d) + follow('hx')
two = lambda d1, d2: lead('ha', T45 + ' * 45', d1) + lead('hb', '[REFERENCE.ha]', d2) + follow('hb')
glead = f'<Group name="ga" x="0" y="0" width="480" height="480"><Gyro angle="{T45} * 45"/><Reference name="ga" source="angle" defaultValue="0"/>{dot}</Group>'
S = {
    'raw-hand': hand + to(V), 'gyro': gyro(), 'lin30': to(V, .3), 'ref20': REF(.2), 'two15': two(.15, .15), 'two20': two(.2, .2),
    'ref15-lin15': lead('hx', T45 + ' * 45', .15) + box(0, '<Transform target="x" value="225 + [REFERENCE.hx] * 4.2222"><Animation duration="0.15" interpolation="LINEAR"/></Transform>'),
    'gref': glead + follow('ga'), 'gref-lin15': glead + lead('hb', '[REFERENCE.ga]', .15) + follow('hb'),
}
jobs = [(f, f'Lucent-{f}', b) for f in ('Canyon', 'Soleil', 'Eclipse', 'Poise', 'Flurry', 'Iris', 'Selene', 'Tourbillon', 'Harbor', 'Overprint', 'Marble', 'Bubble') for b in ('hard', '')]
jobs = [(k + ('' if b else '~soft'), f, b) for k, f, b in jobs]      # hard: as it was before 29 Dec 2026, the bare hand on each part
random.Random(11).shuffle(jobs); jobs = [(f'{k}@{shard}{n}', f, b) for n, (k, f, b) in enumerate(jobs[shard::shards])]; shards, shard = 1, 0


def keep(us):
    """The test watch lets its hand sensor sleep (one reading a second or so) until a program asks for it often. A real watch does not."""
    global keeper, heard
    heard = []
    keeper = subprocess.Popen(['adb', 'shell', f'CLASSPATH=/data/local/tmp/keep.jar app_process / Keep {us}'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    threading.Thread(target=lambda: [heard.append(x.strip()) for x in keeper.stdout], daemon=True).start()


def make_keeper():
    sdk = os.environ['ANDROID_HOME']; k = lambda p: [int(n) for n in re.findall(r'\d+', p)]
    import glob
    jar = sorted(glob.glob(sdk + '/platforms/android-3[0-9]/android.jar'), key=k)[-1]; d8 = sorted(glob.glob(sdk + '/build-tools/3*/d8'), key=k)[-1]
    os.makedirs('kp', exist_ok=True)
    for c in (['javac', '-source', '11', '-target', '11', '-cp', jar, '-d', 'kp', 'lab/Keep.java'], [d8, '--lib', jar, '--output', 'keep.jar', *['kp/Keep.class', 'kp/Keep$1.class']]):
        r = subprocess.run(c, capture_output=True, text=True); print(c[0][-5:], r.returncode, r.stderr[-300:])
    adb('push', 'keep.jar', '/data/local/tmp/keep.jar')


class Hand(threading.Thread):
    """The wrist: 60 small tilts a second into the test watch. 5 seconds of turning, then still, with a hand's shake all the time."""
    def run(self):
        s = socket.create_connection(('127.0.0.1', 5554)); time.sleep(.3); s.recv(9999)
        s.sendall(('auth ' + open(os.path.expanduser('~/.emulator_console_auth_token')).read().strip() + '\n').encode()); time.sleep(.3); s.recv(9999)
        r, t0, n = random.Random(4), time.time(), 0
        while time.time() - t0 < self.long:
            t = time.time() - t0
            a = math.radians(32 * math.sin(2 * math.pi * t / 2.5)) if t < 5 else 0
            x, y, z = 9.81 * math.sin(a) + r.gauss(0, .12), 1.5 + r.gauss(0, .12), 9.81 * math.cos(a) + r.gauss(0, .12)
            s.sendall(f'sensor set acceleration {x:.3f}:{y:.3f}:{z:.3f}\n'.encode()); n += 1
            time.sleep(max(0, t0 + n / 60 - time.time()))
        s.setblocking(False)
        try: self.said = s.recv(9999)[-60:]
        except OSError: self.said = b''
        self.rate = n / (time.time() - t0); s.close()


setup(); first = True; make_keeper(); keep(20000)
from PIL import Image
for i, (name, face, body) in list(enumerate(jobs))[shard::shards]:
    shutil.rmtree('tmpface', ignore_errors=True); shutil.copytree(face, 'tmpface'); res = 'tmpface/app/src/main/res'
    Image.new('RGB', (10, 200), 'white').save(f'{res}/drawable-nodpi/wand.png')
    for n in (30, 60):
        fr = [Image.new('RGB', (360, 40)) for _ in range(n)]
        for q, im in enumerate(fr): im.paste('white', (int(330 * q / n), 0, int(330 * q / n) + 30, 40))
        fr[0].save(f'{res}/drawable-nodpi/mv{n}.webp', save_all=True, append_images=fr[1:], duration=round(1000 / n), loop=0, lossless=True)
    wf = f'{res}/raw/watchface.xml'; x = open(wf, encoding='utf-8').read()
    if face == 'Zz-Probe': x = re.sub(r'(<Scene[^>]*>).*(</Scene>)', lambda m: m[1] + body + m[2], x, flags=re.S)
    elif body == 'hard': x = re.sub(r'<Group name="hand[XY]".*?</Group>', '', re.sub(r'\[REFERENCE\.hand([XY])\]', r'[ACCELEROMETER_ANGLE_\1]', x), flags=re.S)
    open(wf, 'w', encoding='utf-8').write(x)
    pkg = f'lab.t{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', 'tmpface', 'f.apk', pkg], capture_output=True, text=True)
    if r.returncode: print(f'{name}: pack failed {r.stderr[-600:]}'); continue
    adb('install', '-r', '--no-incremental', 'f.apk', t=60); clock('2026-06-17', '10:08:06')
    ok = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if first:
        first = False
        for k in ('SLEEP', 'WAKEUP'): sh(f'input keyevent KEYCODE_{k}'); time.sleep(2)
    time.sleep(6); sh('input keyevent KEYCODE_WAKEUP'); home(); time.sleep(1)
    h = Hand(); h.long = 9; h.start(); time.sleep(.6)
    cpu = lambda: [int(v) for v in sh('head -1 /proc/stat').split()[1:8]]
    c0 = cpu(); sh('dumpsys SurfaceFlinger --timestats -clear -enable'); t0 = time.time()
    adb('shell', 'screenrecord', '--time-limit', '7', '--bit-rate', '16000000', '/sdcard/w.mp4', t=20); dt = time.time() - t0
    n = max([int(v) for v in re.findall(r'totalFrames = (\d+)', sh('dumpsys SurfaceFlinger --timestats -dump'))], default=0)
    c1 = cpu(); work = [b - a for a, b in zip(c0, c1)]
    h.join(); adb('pull', '/sdcard/w.mp4', f'shots/{name}.mp4')
    print(f'TILT {name:16} {"ok" if "result=1" in ok else "NOT SET"} pictures a second {n / dt:5.1f} processor {100 - 100 * work[3] / sum(work):.0f}%', flush=True)
    print('SENS', name, 'readings each second (all, new):', heard[-9:], flush=True)
