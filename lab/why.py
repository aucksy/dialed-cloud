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
