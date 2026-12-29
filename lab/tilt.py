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
S = {
    'ms': to(V + MS), 'ms-lin10': to(V + MS, .1), 'ms-lin20': to(V + MS, .2), 'ms-out20': to(V + MS, .2, 'EASE_OUT'), 'ms-out40': to(V + MS, .4, 'EASE_OUT'), 'ms-lin40': to(V + MS, .4),
    'ms-lin20-hand': to(V + MS, .2) + hand, 'ms-hand': to(V + MS) + hand, 'raw+tick': to(V) + tick, 'raw+run': to(V) + run, 'lin20+run': to(V, .2) + run,
    'raw+webp30': to(V) + part(30), 'raw+webp60': to(V) + part(60), 'gyro-ms': box(0, f'<Gyro x="{V + MS}"/>'), 'gyro-hand': gyro() + hand,
    'acc-hand': to(A) + hand, 'acc-ms': to(A + MS), 'ms-lin20+webp60': to(V + MS, .2) + part(60),
}
jobs = [(k, 'Zz-Probe', v) for k, v in S.items()]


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


setup(); first = True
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
    elif body == 'soft':
        x, n = re.subn(r'<Transform ([^>]*ACCELEROMETER[^>]*)/>', r'<Transform \1><Animation duration="0.3" interpolation="EASE_OUT" fps="30"/></Transform>', x); print(name, n, 'moves made soft')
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
    sh('dumpsys SurfaceFlinger --timestats -clear -enable'); t0 = time.time()
    adb('shell', 'screenrecord', '--time-limit', '7', '--bit-rate', '16000000', '/sdcard/w.mp4', t=20); dt = time.time() - t0
    n = max([int(v) for v in re.findall(r'totalFrames = (\d+)', sh('dumpsys SurfaceFlinger --timestats -dump'))], default=0)
    h.join(); adb('pull', '/sdcard/w.mp4', f'shots/{name}.mp4')
    print(f'TILT {name:16} {"ok" if "result=1" in ok else "NOT SET"} pictures a second {n / dt:5.1f} (hand {h.rate:.0f} a second, {h.said})', flush=True)
