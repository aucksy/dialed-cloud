#!/usr/bin/env bash
# The logo on a real screen:  icon.sh <apk> phone|watch   pictures go to shots/: the page of the app in the settings, the list of all apps, and the picture while the app starts.
set -u
. tools/proof/health.sh
. tools/proof/hands.sh
P=com.dialedfaces.app
adb install -r --no-incremental "$1" || exit 1
for c in 'input keyevent KEYCODE_WAKEUP' 'wm dismiss-keyguard' 'settings put system screen_off_timeout 1800000'; do adb shell "$c"; done
snap() { adb exec-out screencap -p > "shots/$1.png"; ls -la "shots/$1.png"; }
mkdir -p shots
if [ "$2" = watch ]; then  # a new watch says Hello first: wait until its face is there
  for i in $(seq 12); do adb shell input keyevent KEYCODE_HOME; sleep 5; adb shell dumpsys window | grep -qiE 'mCurrentFocus.*(sysui|launcher|watchface|home)' && [ "$i" -gt 5 ] && break; done
  adb shell dumpsys window | grep mCurrentFocus
fi
adb shell am start -W -a android.settings.APPLICATION_DETAILS_SETTINGS -d package:$P | tail -3; sleep 8; snap 1_settings
adb shell input keyevent KEYCODE_HOME; sleep 4; snap 2_home
s=$(adb shell wm size | tail -1 | tr -dc '0-9x '); s=${s##* }; w=${s%x*}; h=${s#*x}
if [ "$2" = phone ]; then  # a phone that just started can miss the first swipe: swipe again until the list is open
  for i in 1 2 3 4 5; do adb shell input swipe $((w / 2)) $((h * 88 / 100)) $((w / 2)) $((h * 20 / 100)) 300; sleep 4; see 'Dialed' 1 && break; done; snap 3_apps
else
  for i in 1 2 3; do adb shell input keyevent KEYCODE_STEM_PRIMARY; sleep 5; snap "3_press$i"; see 'Dialed' 1 && break; see '(Settings|Alarm|Play Store|Timer)' 1 && break; done
  for i in 1 2 3; do adb shell input swipe $((w / 2)) $((h * 70 / 100)) $((w / 2)) $((h * 30 / 100)) 600; sleep 2; tap 'All apps' 1 && break; done; sleep 4; snap 3_all
  for i in $(seq 12); do see 'Dialed' 1 && break; adb shell input swipe $((w / 2)) $((h * 70 / 100)) $((w / 2)) $((h * 35 / 100)) 600; sleep 2; done
  snap 4_apps
fi
# The start picture with the logo comes only after a tap on the icon (not after a command), and it lives for a short time: make a film.
must see 'Dialed' 4
adb shell am force-stop $P; sleep 1
adb shell 'screenrecord --time-limit 9 --bit-rate 8000000 /sdcard/start.mp4' & film=$!
sleep 2; adb shell input tap "$X" "$Y"; wait $film; sleep 1; adb pull -q /sdcard/start.mp4 shots/start.mp4 > /dev/null; snap 7_open
adb shell pidof $P > /dev/null || { echo '::error::the app is not running'; exit 1; }
ls shots
exit ${fail:-0}
