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
adb shell am start -W -a android.settings.APPLICATION_DETAILS_SETTINGS -d package:$P | tail -3; sleep 6; snap 1_settings
adb shell input keyevent KEYCODE_HOME; sleep 4; snap 2_home
if [ "$2" = phone ]; then
  s=$(adb shell wm size | tail -1 | tr -dc '0-9x '); s=${s##* }; w=${s%x*}; h=${s#*x}
  adb shell input swipe $((w / 2)) $((h * 88 / 100)) $((w / 2)) $((h * 20 / 100)) 300; sleep 4; snap 3_apps
else
  adb shell input keyevent KEYCODE_STEM_PRIMARY; sleep 5; snap 3_apps
  for i in 4 5 6; do adb shell input swipe 227 330 227 130 500; sleep 2; snap "${i}_apps"; done
fi
adb shell input keyevent KEYCODE_HOME; sleep 2; adb shell am force-stop $P; sleep 2
A=$(adb shell cmd package resolve-activity --brief $P | tail -1 | tr -d '\r'); echo "start $A"
# the start picture lives for a short time only: take many
adb shell "am start -n $A > /dev/null & i=0; while [ \$i -lt 9 ]; do screencap -p /sdcard/s\$i.png; i=\$((i+1)); done; wait"
for i in 0 1 2 3 4 5 6 7 8; do adb pull -q /sdcard/s$i.png "shots/7_start$i.png" > /dev/null; done
adb shell pidof $P > /dev/null || { echo '::error::the app is not running'; exit 1; }
ls shots
