#!/usr/bin/env python3
"""What does a face do in the first seconds after the arm goes up? The test watch sleeps with the arm down, the arm goes up in half a second, the watch wakes, and we film it.
  wake.py <shard> <shards> <Face,Face,...>
Prints how much of the dial changes in each quarter of a second after the wake. The goal: one soft move that ends, no jump at the end.
"""
import math, os, random, re, shutil, socket, subprocess, sys, threading, time
src = open('lab/tilt.py', encoding='utf-8').read()
faces = sys.argv[3].split(',')
exec(src.split('\nsetup(); first = True')[0])
shard, shards = int(sys.argv[1]), int(sys.argv[2])


class Lift(threading.Thread):
    """60 readings a second. Arm down for 1.5 seconds (the dial looks to the side), then half a second up to 38 degrees in front of the eyes, then still."""
    def run(self):
        s = socket.create_connection(('127.0.0.1', 5554)); time.sleep(.3); s.recv(9999)
        s.sendall(('auth ' + open(os.path.expanduser('~/.emulator_console_auth_token')).read().strip() + '\n').encode()); time.sleep(.3); s.recv(9999)
        r, n, t0 = random.Random(4), 0, time.time()
        while (t := time.time() - t0) < 7:
            u = min(1, max(0, (t - 1.5) / .5)); u = u * u * (3 - 2 * u)
            b, c = math.radians(-10 + 48 * u), math.radians(-70 * (1 - u))
            x, y, z = 9.81 * math.sin(c), 9.81 * math.sin(b) * math.cos(c), 9.81 * math.cos(b) * math.cos(c)
            s.sendall(f'sensor set acceleration {x + r.gauss(0, .1):.3f}:{y + r.gauss(0, .1):.3f}:{z + r.gauss(0, .1):.3f}\n'.encode()); n += 1
            time.sleep(max(0, t0 + n / 60 - time.time()))
        s.close()


setup(); first = True; make_keeper(); keep(20000)
import numpy as np
for i, face in list(enumerate(faces))[shard::shards]:
    pkg = f'lab.t{i}'
    r = subprocess.run([sys.executable, 'lab/pack.py', f'Lucent-{face}', 'f.apk', pkg], capture_output=True, text=True)
    if r.returncode: print(f'{face}: pack failed {r.stderr[-600:]}'); continue
    adb('install', '-r', '--no-incremental', 'f.apk', t=60); clock('2026-06-17', '10:08:06')
    ok = sh(f'am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId {pkg}')
    if first:
        first = False
        for k in ('SLEEP', 'WAKEUP'): sh(f'input keyevent KEYCODE_{k}'); time.sleep(2)
    time.sleep(6); sh('input keyevent KEYCODE_WAKEUP'); home(); time.sleep(1.5)
    adb('emu', 'sensor', 'set', 'acceleration', '-9.2:-0.6:3.3'); time.sleep(1); sh('input keyevent KEYCODE_SLEEP'); time.sleep(4)
    film = threading.Thread(target=lambda: adb('shell', 'screenrecord', '--time-limit', '7', '--bit-rate', '16000000', '/sdcard/w.mp4', t=30)); film.start(); time.sleep(.5)
    h = Lift(); h.start(); time.sleep(.6 + 1.9); sh('input keyevent KEYCODE_WAKEUP'); film.join(); h.join()
    adb('pull', '/sdcard/w.mp4', f'shots/{face}.mp4')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'shots/{face}.mp4', '-vf', 'fps=20,scale=150:150', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, 150, 150).astype(np.float32); d = np.abs(f[1:] - f[:-1]).mean((1, 2)); k = [d[a:a + 5].max() for a in range(0, len(d) - 4, 5)]
    print(f'WAKE {face:12} {"ok" if "result=1" in ok else "NOT SET"} {len(f)} pictures, biggest change in each quarter second: ' + ' '.join(f'{v:.1f}' for v in k), flush=True)
