#!/usr/bin/env python3
"""Does each face feel the wrist? Holds the test watch in front of the eyes (Y at 55), turns the wrist (Y), then moves the arm (X), and films it.
  turn.py <shard> <shards> <Face,Face,...>
Prints how much of the dial changes in each part. The goal: the turn and the arm give about the same, and no face is quiet.
"""
import math, os, random, re, shutil, socket, subprocess, sys, threading, time
src = open('lab/tilt.py', encoding='utf-8').read()
faces = sys.argv[3].split(',')
exec(src.split('\nsetup(); first = True')[0])
shard, shards = int(sys.argv[1]), int(sys.argv[2])
PLAN = ((1.2, 'rest'), (3.6, 'turn'), (1.6, 'rest'), (3.6, 'arm'), (1.5, 'rest'))


class Hand(threading.Thread):
    """60 readings a second. In front of the eyes the watch leans 38 degrees; both moves go 17 degrees to each side, once in 1.8 seconds."""
    def run(self):
        s = socket.create_connection(('127.0.0.1', 5554)); time.sleep(.3); s.recv(9999)
        s.sendall(('auth ' + open(os.path.expanduser('~/.emulator_console_auth_token')).read().strip() + '\n').encode()); time.sleep(.3); s.recv(9999)
        r, n, self.t0 = random.Random(4), 0, time.time()
        while (t := time.time() - self.t0) < sum(d for d, _ in PLAN) + 1:
            at, what = 0, 'rest'
            for d, w in PLAN:
                if t < at + d: what = w; break
                at += d
            go = math.radians(17) * math.sin(2 * math.pi * (t - at) / 1.8)
            b, c = math.radians(38) + (go if what == 'turn' else 0), go if what == 'arm' else 0
            x, y, z = 9.81 * math.sin(c), 9.81 * math.sin(b) * math.cos(c), 9.81 * math.cos(b) * math.cos(c)
            s.sendall(f'sensor set acceleration {x + r.gauss(0, .1):.3f}:{y + r.gauss(0, .1):.3f}:{z + r.gauss(0, .1):.3f}\n'.encode()); n += 1
            time.sleep(max(0, self.t0 + n / 60 - time.time()))
        s.close()


head = lambda: [int(v) for v in sh('head -1 /proc/stat').split()[1:8]]
exec('def cpu' + open('lab/speed.py', encoding='utf-8').read().split('def cpu')[1].split('\n\n')[0])      # ms of each program that draws the face


def threads():
    t = {}
    for ln in sh("for p in $(ps -A -o PID,NAME | grep -iE 'watchface.runtime' | awk '{print $1}'); do cat /proc/$p/task/*/stat; done").splitlines():
        m = re.match(r'\d+ \((.*)\) \S (.*)', ln)
        if m: f = m[2].split(); t[m[1]] = t.get(m[1], 0) + (int(f[10]) + int(f[11])) * 10
    return t


setup(); first = True; make_keeper(); keep(20000)
import numpy as np
for i, face in list(enumerate(faces))[shard::shards]:
    pkg = f'lab.t{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', f'Lucent-{face}', 'f.apk', pkg], capture_output=True, text=True)
    if r.returncode: print(f'{face}: pack failed {r.stderr[-600:]}'); continue
    adb('emu', 'sensor', 'set', 'acceleration', '0:6.04:7.73')
    adb('install', '-r', '--no-incremental', 'f.apk', t=60); clock('2026-06-17', '10:08:06')
    ok = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if first:
        first = False
        for k in ('SLEEP', 'WAKEUP'): sh(f'input keyevent KEYCODE_{k}'); time.sleep(2)
    time.sleep(6); sh('input keyevent KEYCODE_WAKEUP'); home(); time.sleep(1.5)
    h = Hand(); h.start(); time.sleep(.65)      # .6 = the time it needs to say who it is
    c0, used, th = head(), cpu(), threads(); sh('dumpsys SurfaceFlinger --timestats -clear -enable'); t0 = time.time()
    adb('shell', 'screenrecord', '--time-limit', '11', '--bit-rate', '16000000', '/sdcard/w.mp4', t=30); dt = time.time() - t0
    n = max([int(v) for v in re.findall(r'totalFrames = (\d+)', sh('dumpsys SurfaceFlinger --timestats -dump'))], default=0); c1, now, th1 = head(), cpu(), threads(); h.join()
    work = [b - a for a, b in zip(c0, c1)]; face_ms = {k: (now[k] - used.get(k, 0)) / dt for k in now}
    adb('pull', '/sdcard/w.mp4', f'shots/{face}.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'shots/{face}.mp4', '-vf', 'fps=15,scale=150:150', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 150, 150).astype(np.float32); d = np.abs(f[1:] - f[:-1]).mean((1, 2)) * 15; at, out = 0, []
    for secs, what in PLAN: out.append(f'{what} {d[int((at + .3) * 15):int((at + secs - .1) * 15)].mean():6.1f}'); at += secs
    print(f'TURN {face:14} {"ok" if "result=1" in ok else "NOT SET"} ' + '  '.join(out) + f' | pictures a second {n / dt:4.1f}, processor {100 - 100 * work[3] / sum(work):.0f}% ' + ' '.join(f'{k}={v:.0f}' for k, v in sorted(face_ms.items(), key=lambda q: -q[1]) if v > 5) + ' || ' + ' '.join(f'{k}={v:.0f}' for k, v in sorted(((k, (th1[k] - th.get(k, 0)) / dt) for k in th1), key=lambda q: -q[1])[:6] if v > 5), flush=True)
