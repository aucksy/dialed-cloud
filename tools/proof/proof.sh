#!/usr/bin/env bash
# On the booted emulator: first the wearer's first minute with the real app (open it, one tap, say yes).
# Then WardrobeOnWatchTest, one step at a time, with a picture after each.
#   proof.sh <wear-release.apk> <wear-debug.apk> <wear-test.apk>      pictures and logs go to shots/
set -u
. tools/proof/health.sh
. tools/proof/hands.sh
P=com.dialedfaces.app
T='com.dialed.app.wear.wfp.WardrobeOnWatchTest'
top() { adb shell dumpsys activity activities | grep -m1 topResumedActivity; }
home() {  # leave the first-run and charging screens
  for i in $(seq 1 12); do
    t=$(top); [ -n "$t" ] && ! echo "$t" | grep -qiE 'charging|setup|oobe|hello|welcome|provision|retail' && return
    adb shell input keyevent KEYCODE_HOME; sleep 1.5
  done
}
open_it() { adb shell am start -W -n $P/com.dialed.app.wear.MainActivity | grep -E 'Status|TotalTime'; }
for c in 'settings put global device_provisioned 1' 'settings put secure user_setup_complete 1' \
  'dumpsys battery unplug' 'dumpsys battery set status 3' 'dumpsys battery set level 78' \
  'settings put global auto_time 0' 'cmd alarm set-timezone UTC' 'cmd alarm set-time 1781690916000' \
  'settings put system screen_off_timeout 1800000' 'settings put global heads_up_notifications_enabled 0'; do adb shell "$c"; done
adb install -r --no-incremental "$1" || exit 1
for k in SLEEP WAKEUP; do adb shell input keyevent KEYCODE_$k; sleep 2; done
home; adb exec-out screencap -p > shots/start.png

adb logcat -c
# The watch's own "Hello" may still lie on top. Open the app again until the wearer can see it.
for i in 1 2 3 4 5 6; do open_it; alive "the app opened"; see 'Set up Dialed' 5 && break; home; done
shot j1_open; tail -3 shots/mem.txt
must tap 'Set up Dialed' 3 || exit 1
must see 'Allow|Allow all|Yes' 20; shot j2_question1; must tap 'Allow|Allow all|Yes' 3
for i in 1 2 3 4 5 6 7 8 9; do shot j3_after$i; done
# There may be a second question. Then wait until the app has gone: it closes when the first face is on.
for i in $(seq 1 40); do
  top | grep -qE "$P|permission" || break
  see 'Allow|Allow all|Yes' 1 > /dev/null && { shot j2_question2; adb shell input tap "$X" "$Y"; }
  sleep 1
done
sleep 3; echo "on top after setup: $(top)"; shot j4_watch
# The first face must go on by itself. "One more step" here means: the watch was slow, and the app gave up too early.
gone() { ! top | grep -qE "$P"; }
must gone
alive "setup"
adb logcat -d > shots/journey.log; grep -E 'AndroidRuntime|FATAL|DialedW' shots/journey.log | cut -c1-240 | head -20
adb shell dumpsys package $P | grep 'com.google.wear.permission' | tee shots/permissions.txt

# The test has to look inside, so it uses the debug build. Same key: it goes over the other one and keeps everything.
adb install -r -t --no-incremental "$2" && adb install -r -t --no-incremental "$3" || exit 1
# What the wearer chose in a small field must stay when another colour comes from the phone (the owner's watch, 2 Jan 2027).
# The watch's own editor: hold the dial, press the pencil, swipe to the page with the fields. There each field has the name of what it shows.
fields() {  # fields <name of a field>: opens the editor on the page where this field is
  local mid; mid=$(adb shell wm size | grep -oE '[0-9]+x' | tail -1 | tr -d x); mid=$((mid / 2))
  adb shell input swipe $mid $mid $mid $mid 1800; sleep 3
  tap 'Edit watch face' 8 || return 1
  sleep 4
  for i in 1 2 3 4 5 6 7; do
    see "$1" 1 > /dev/null && return 0
    adb shell input swipe $((mid * 16 / 10)) $mid $((mid * 4 / 10)) $mid 250; sleep 2
  done
  echo "no field: $1"; cat shots/see.txt; return 1
}
done_editing() {  # dark and awake again: the watch keeps the choice and shows the dial
  for k in SLEEP WAKEUP; do adb shell input keyevent KEYCODE_$k; sleep 3; done
  for i in 1 2 3 4; do top | grep -qiE 'edit|picker|chooser|provider|customiz' || break; adb shell input keyevent KEYCODE_BACK; sleep 2; done
  top
}
for s in s0_supported s1_setupPutTheDefaultFaceOn s2_firstLook s3_otherLookOfSameFace s4_sameLookAgain s4_firstLookAgain s4a_newPalace s4b_newPrism s4c_newFluff s5_otherFace s6_uninstallGoesBackToTheDefaultFace s7_remove; do
  alive "before $s"
  adb logcat -c
  timeout 120 adb shell am instrument -w -r -e class "$T#$s" $P.test/androidx.test.runner.AndroidJUnitRunner > shots/$s.txt 2>&1
  adb logcat -d > shots/$s.log
  if grep -q '^OK (1 test)' shots/$s.txt; then echo "ok    $s"; else
    echo "::error::$s failed"; fail=1
    grep -A12 'INSTRUMENTATION_STATUS: stack\|INSTRUMENTATION_FAILED\|shortMsg' shots/$s.txt | head -20
    grep -iE 'DialedWfp|watchfacepush' shots/$s.log | cut -c1-300 | head -30
  fi
  grep -h 'DialedProof' shots/$s.log | sed 's/.*DialedProof/   /'
  sleep 4; adb shell input keyevent KEYCODE_WAKEUP; home; sleep 3
  shot $s
  if [ $s = s6_uninstallGoesBackToTheDefaultFace ]; then
    open_it; must see 'On your wrist.*|Your phone is not near.*'; sleep 1; shot j5_home; home
  fi
  case $s in
    s2_firstLook)  # the wearer puts the battery where the date was
      must fields 'Day and date'; shot k1_fields; must tap 'Day and date' 2; sleep 4
      must tap 'Battery.*' 4; sleep 4; shot k2_battery; done_editing; shot k3_dial ;;
    s3_otherLookOfSameFace|s4_firstLookAgain)  # a new colour came: the battery is still there
      must fields 'Battery'; shot k4_after_$s; see 'Day and date' 1 > /dev/null && { fail=1; echo "::error::the field went back to the date"; }; done_editing ;;
  esac
  [ "$s$fail" = s0_supported1 ] && break
done
exit $fail
