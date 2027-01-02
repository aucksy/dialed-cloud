#!/usr/bin/env bash
# The phone app on a booted phone emulator: a robot opens it, tilts it, swipes, changes a look, moves the sun, and counts how long each picture takes.
#   SHORT=1 phone.sh <phone.apk>    only the ways, without the whole line and without the counting (for the oldest Android)
#   WALK=1 phone.sh <phone.apk>     only a picture of each face, alive, one after the other (to find what an old phone draws wrong)
#   phone.sh <phone.apk>      pictures and logs go to shots/. It fails when the app crashes or when a step does not work.
set -u
. tools/proof/health.sh
. tools/proof/hands.sh
P=com.dialedfaces.app
# A small screen (as wide as a real phone in dp), because the GPU here is only software: fewer dots, more frames.
WIDE=480; HIGH=1068
tilt() { adb emu sensor set acceleration "$1" > /dev/null; }
drag() { adb shell input swipe $(($1 * WIDE / 100)) $(($2 * HIGH / 100)) $(($3 * WIDE / 100)) $(($4 * HIGH / 100)) "$5"; }  # in percent of the screen
fresh() { adb shell dumpsys gfxinfo ${2:-$P} reset > /dev/null; }
smooth() {  # smooth <name> [app]: how long the frames took since the last time. The GPU here is only software, so compare, do not judge.
  [ -n "${SHORT:-}" ] && return
  adb shell dumpsys gfxinfo ${2:-$P} framestats > shots/frames.txt; python3 tools/proof/frames.py "$1" < shots/frames.txt | tee -a shots/numbers.txt; fresh x ${2:-$P}
}
go_to() {  # go_to <n>: swipe on the stage until face n is there
  local k ms
  for ms in 400 800 1200 1800 2500 1200 1800 2500; do
    see 'Face [0-9]+ of [0-9]+, .*' 4 || { echo 'a swipe took us away from the stage'; return 1; }
    k=${W#Face }; k=${k%% of *}
    [ "$k" = "$1" ] && return 0
    if [ "$k" -lt "$1" ]; then drag 83 38 19 38 $ms; else drag 19 38 83 38 $ms; fi
    sleep 1.5
  done
  see "Face $1 of [0-9]+, .*" 3
}

top() {  # the first page, all the way up
  local k
  for k in $(seq 22); do see 'Set up my watch' 1 > /dev/null && return 0; drag 50 34 50 84 400; sleep 0.6; done
  see 'Set up my watch' 2
}
first() {  # the tray of the first group, turned back until its first face stands there: the tray rests on the face they looked at last
  local k
  for k in 1 2 3 4 5 6 7 8; do see 'Soleil, .*' 1 > /dev/null && return 0; drag 25 60 80 60 900; sleep 1.2; done
  see 'Soleil, .*' 2
}

for c in "wm size ${WIDE}x$HIGH" 'wm density 187' 'settings put global heads_up_notifications_enabled 0' \
  'settings put system screen_off_timeout 1800000' 'settings put system accelerometer_rotation 0' \
  'input keyevent KEYCODE_WAKEUP' 'wm dismiss-keyguard'; do adb shell "$c"; done
adb shell cmd statusbar collapse
adb install -r --no-incremental "$1" || exit 1
tilt 0:9.0:3.9; adb logcat -c

adb shell am start -W -n $P/com.dialed.app.MainActivity | grep -E 'Status|TotalTime' | tee -a shots/numbers.txt
must see 'Get started' 20; alive opened; shot p01_welcome; tail -3 shots/mem.txt
for a in 1.2:8.9:3.8 2.5:8.6:3.7 3.8:8.2:3.5 4.6:7.8:3.3; do tilt $a; sleep 0.15; done; sleep 1; shot p02_tilted
for a in 2.5:8.6:3.7 0:9.0:3.9 -2.5:8.6:3.7 0:9.0:3.9; do tilt $a; sleep 0.2; done
must tap 'Get started'  # a new person comes to the setup by themselves. Here is no watch, so it says so
must see 'Step 1 of 4'; must see 'No watch in reach' 20; shot p02_setup
must tap 'Do this later'
must see 'Finish the setup' 20; must see 'All [0-9]+ faces'; sleep 2; shot p03_wall; alive "the wall"; fresh  # the first page is the wall
buzzes() { adb shell dumpsys vibrator_manager 2> /dev/null | grep -c "$P"; }  # how many vibrations of ours the phone remembers
motor() { adb shell cmd vibrator_manager list 2> /dev/null | tr -d '\r' | grep -qE '^[0-9]+$'; }
felt=$(buzzes)
for i in 1 2 3; do drag 70 40 30 30 900; sleep 1; done; smooth 'the wall'; shot p03_wall_pushed
if motor; then  # the wall alone: three pushes must be felt
  now=$(buzzes); echo "vibrations on the wall: $((now - felt)) (from $felt to $now)" | tee -a shots/numbers.txt
  [ "$now" -gt "$felt" ] || { echo '::error::the wall never vibrated'; fail=1; }
fi
must tap 'Surprise me'; sleep 1; shot p03_wall_flies; must see 'Look at .*' 10; sleep 1; shot p03_wall_landed
must tap 'Look at .*'; must see 'Face [0-9]+ of [0-9]+, .*'; must tap 'Back'; must see 'All [0-9]+ faces'
must tap 'Show the collections'; must see 'Connect your watch'; sleep 2; shot p03_home  # the page stands at the group of the face where the wall came to rest
must tap 'All faces at once'; must see 'All [0-9]+ faces'
# Find a face: a colour on the wall, one of its faces on the stage, the same colour in the collections, both filters together, and back to all.
C='Choose a colour.*'; HINT='Push the wall, tap a watch'
must tap "$C"; must see 'Show all [0-9]+ faces'; sleep 1; shot p03_find
must tap 'Blue, .*'; must tap 'Show [0-9]+ blue faces'; must see '[0-9]+ blue faces'; sleep 2; shot p03_find_blue
must tap 'Look at Linen'; must see 'Face 1 of [0-9]+, .*'; sleep 1; shot p03_find_stage; drag 83 38 19 38 800; must see 'Face 2 of [0-9]+, .*'; alive "the blue faces"
must tap 'Back'; must see '[0-9]+ blue faces'; must tap 'Show the collections'; must see '[0-9]+ of [0-9]+ (is|are) blue'; sleep 2; shot p03_find_home
must tap 'Free'; must see '[0-9]+ free blue faces'; sleep 1; shot p03_find_both
must tap 'All [0-9]+ faces'; must tap 'All faces at once'; must see "$HINT"; must see 'All [0-9]+ faces'
# A search with two or three faces makes no wall: the collections show them, and all faces bring the wall back.
must tap "$C"; must tap 'Blue, .*'; must tap 'Show [0-9]+ blue faces'; must tap 'Free'; must see 'All faces at once'; sleep 1; shot p03_find_few
must tap 'All [0-9]+ faces'; must see "$HINT"
must tap 'Free'; must see '[0-9]+ free faces'; sleep 2; shot p03_find_free; must tap 'All'; must see "$HINT"
adb shell am force-stop $P; sleep 1; adb shell am start -W -n $P/com.dialed.app.MainActivity > /dev/null  # the app remembers the wall
must see 'All [0-9]+ faces' 20; sleep 2; shot p03_wall_again; must tap 'Show the collections'; must see 'Connect your watch'
must top; must first
drag 80 60 25 60 500; sleep 1.5; shot p03_turned; drag 20 60 75 60 500; sleep 1.5; must first  # the tray turns, and turns back
must tap 'Soleil, .*'; must see 'Face 1 of [0-9]+, .*'; shot p03_stage
if [ -n "${WALK:-}" ]; then  # each face alone: shots/w_001.png and so on. A look at the words each ten faces, because that is slow
  see 'Face [0-9]+ of [0-9]+, .*' 4; last=${W#*of }; last=${last%%,*}
  for i in $(seq "$last"); do
    [ $((i % 10)) = 1 ] && { must go_to "$i" || break; }
    sleep 1; shot "$(printf 'w_%03d' "$i")"; [ "$i" -lt "$last" ] && { drag 80 38 20 38 400; sleep 1; }
  done
  alive "the walk"; exit $fail
fi
i=0
for n in soleil tourbillon selene abyss summit; do
  i=$((i + 1)); must go_to $i || break
  sleep 1; fresh; sleep 4; smooth "$n at rest"; shot "f_$n"; alive $n
done
# The whole line, so that the memory of all faces is really asked for.
# Two swipes without a look, then one with a look: to look at each face takes this slow machine half an hour.
see 'Face [0-9]+ of [0-9]+, .*' 4; last=${W#*of }; last=${last%%,*}; echo "the line has $last faces" | tee -a shots/numbers.txt
for i in $([ -n "${SHORT:-}" ] || seq 8 3 "$last"); do
  drag 83 38 19 38 400; sleep 1.2; [ $i -gt 8 ] && { drag 83 38 19 38 400; sleep 1.2; }
  must go_to $i || break
  [ $((i % 2)) = 0 ] && { sleep 1; shot "f_$i"; alive "face $i"; tail -1 shots/mem.txt; }
done
[ -n "${SHORT:-}" ] || { must go_to "$last"; sleep 1; shot f_last; alive "the last face"; }
must tap 'Back'; must see 'Connect your watch'; must top; must first
must tap 'Tourbillon, .*'; must see 'Face 2 of [0-9]+, .*'
fresh
for i in 1 2 3 4 5; do drag 19 38 83 38 350; sleep 0.8; done
smooth swipes; shot p04_after5; alive swipes
must go_to 2; sleep 1
drag 83 38 46 38 1500 & hand=$!
sleep 1; shot p05_between; wait $hand

must go_to 1; fresh
must tap 'Soleil, .*'; must see 'Drag the sun to see the day'; shot p10_studio
smooth 'to the studio'
must see 'Time of day'  # the ring: its middle is $X $Y. From half past nine in the morning, over the watch, to the evening
adb shell input swipe $((X - 142)) $((Y - 142)) $((X + 160)) $((Y + 120)) 2500; sleep 1; shot p11_evening
smooth 'the sun'
must tap '.*Back to now'; must see 'Drag the sun to see the day'
must tap 'See the face asleep'; must see 'Wake the face'; sleep 1; shot p12_asleep
must tap 'Wake the face'
must tap '(Colour: )?Havana'; sleep 1.5; shot p13_look
must tap 'Back'; must see 'Face 1 of [0-9]+, .*'; shot p14_stage
must tap 'Back'; must see 'Connect your watch'; sleep 2; shot p15_home; fresh
for i in 1 2 3; do drag 50 80 50 35 700; sleep 1; done; smooth 'the home page'; shot p15_home_low
# What the motor of the phone got from us. A phone without a motor has nothing to say here.
adb shell dumpsys vibrator_manager > shots/vibrations.txt 2>&1
if motor; then
  n=$(grep -c "$P" shots/vibrations.txt); echo "vibrations that the phone remembers from us: $n" | tee -a shots/numbers.txt
  [ "$n" -gt 0 ] || { echo '::error::the phone never vibrated for us'; fail=1; }
else echo 'this phone has no motor' | tee -a shots/numbers.txt; fi
# At a new minute the numbers of Paper fold flat. On Android 8 that once asked for a giant picture, and the app stopped (27 Dec 2026).
if [ -n "${SHORT:-}" ]; then
  for i in $(seq 45); do see 'Poise, .*' 1 > /dev/null && break; drag 50 78 50 32 600; sleep 1; done
  for i in $(seq 8); do see 'Poise, .*' 1 > /dev/null && [ $((Y * 100 / HIGH)) -le 60 ] && break; drag 50 70 50 52 700; sleep 1; done  # away from the edge of the page: under the bar at the bottom a pull does nothing (2 Jan 2027)
  for i in $(seq 14); do  # Paper is the fourth in its tray. A slow, short pull turns the tray by one face; too far means back
    see 'Paper, .*' 1 > /dev/null && break
    if see '(Poise|Bloc|Crane), .*' 1; then y=$((Y * 100 / HIGH)); drag 66 $y 34 $y 1100; sleep 1.5
    elif see '(Words|Tunnel|Rope|Kintsugi|Shutter|Overprint|Iris|Giant), .*' 1; then y=$((Y * 100 / HIGH)); drag 34 $y 66 $y 1100; sleep 1.5; fi
  done
  must tap 'Paper, .*'; must see 'Paper'; must see 'Face [0-9]+ of [0-9]+, .*'; there=$W
  for i in 1 2 3; do s=$(adb shell date +%S | tr -dc 0-9); sleep $((65 - 10#$s)); done
  must see "$there"; shot p16_paper; must tap 'Back'; must see 'Connect your watch'
fi
must top; must first
# A locked face opens the shop. There is no Google Play on this emulator, so the shop must say so, and the way back must work.
must tap 'Tourbillon, .*'; must see 'Face 2 of [0-9]+, .*'; there=$W; shot p16_locked
must tap 'Unlock .*'; must see 'Wear Tourbillon'; must see 'The prices did not come.*' 20; shot p17_shop; alive "the shop"
if grep -q 'HERE = true' app/src/main/java/com/dialed/app/shop/TestMode.kt; then
  # A test version opens all faces for free, also when Google Play says no. (In 1.3.0 the owner stood before "Try again" here.)
  must see 'Unlock all for free'; must tap 'Ask for the price again'; must see 'The prices did not come.*' 25
  must tap 'Unlock all for free'; must see 'Everything is unlocked' 10; shot p17_unlocked
  must tap 'Choose a face'; must see "$there"; must see 'Put it on my watch'; shot p17_open
else must tap 'Close'; must see "$there"; fi
must go_to 1; there=$W
must tap 'Put it on my watch'; sleep 1; shot p17_send; must see 'No watch in reach' 20; shot p18_no_watch; alive "the send page"

adb shell input keyevent BACK; must see "$there"
must tap 'More'; must see 'Letters and licences.*'; shot p20_more
# The way in for Google's testers: everybody sees the line, and a wrong code opens nothing.
must tap 'I have a code.*'; must tap 'Code'; adb shell input text wrong; adb shell input keyevent ENTER; must see 'This is not the code.*' 20; shot p20_code
if adb shell dumpsys input_method | grep -q 'mInputShown=true'; then adb shell input keyevent BACK; sleep 1; fi  # the keyboard goes first
must see 'I have a code.*'; must tap 'I have a code.*'
must tap 'Your privacy.*'; must see 'THE SHORT VERSION'; shot p20_privacy
adb shell input keyevent BACK; must see 'Letters and licences.*'
must tap 'Terms.*'; must see 'THE SHORT VERSION'; shot p20_terms
adb shell input keyevent BACK; must see 'Letters and licences.*'
must tap 'Letters and licences.*'; must see 'Licences'; shot p21_licences
fresh; for i in 1 2 3; do drag 50 80 50 40 700; drag 50 45 50 80 700; done; smooth "(our page of text)"
adb shell input keyevent BACK; must see 'Letters and licences.*'; shot p22_after_back
# The counting is off until somebody says yes. Then the heart below must reach our counter (as practice: this is an emulator).
must see '.*Off\. If you turn it on.*'; must tap 'Count my faces.*'; must see '.*On\. Dialed tells us.*'; shot p22_counts
adb shell input keyevent BACK; must see "$there"
adb shell settings put system user_rotation 1; sleep 4; shot p23_sideways
adb shell settings put system user_rotation 0; sleep 3; must see "$there"; shot p24_upright
# A heart: it stays when the app starts again, and its face then lies in the row of favourites.
must tap 'Heart for Soleil'; sleep 1; shot p24_heart
adb shell dumpsys meminfo $P | grep -E 'TOTAL PSS|Native Heap|Graphics:|Java Heap:' | tr -s ' ' | tee -a shots/numbers.txt
adb shell am force-stop $P; sleep 1
adb shell am start -W -n $P/com.dialed.app.MainActivity | grep -E 'TotalTime' | tee -a shots/numbers.txt; must see 'The Classics'; must see 'Favourites'; must top; sleep 2; shot p25_again  # and it remembers the collections
told=; for i in $(seq 20); do adb logcat -d -s Dialed | grep -E 'shared: .* 1 hearts' && { told=1; break; }; sleep 2; done
if [ -z "$told" ]; then
  adb logcat -d -s Dialed | grep 'shared' | tail -3
  if [ -n "${SHORT:-}" ]; then echo '::warning::the counter did not get the heart'; else echo '::error::the counter did not get the heart'; fail=1; fi
fi
adb logcat -d > shots/phone.log
# Android's own Settings, as a measure: this is how slow a plain list is on this computer.
adb shell am start -W -n com.android.settings/.Settings > /dev/null; sleep 6; fresh x com.android.settings
for i in 1 2 3; do drag 50 80 50 40 700; drag 50 45 50 80 700; done; smooth "(Android Settings)" com.android.settings; shot p30_settings
grep -E ' I Dialed *: ' shots/phone.log | sed 's/.*Dialed *: //' | tee -a shots/numbers.txt
if grep -A25 -E "FATAL EXCEPTION|ANR in com.dialed|>>> $P <<<" shots/phone.log | cut -c1-260 | head -60 | grep .; then echo '::error::the phone app fell over'; fail=1; fi
{ echo '```'; cat shots/numbers.txt; echo '```'; } >> "${GITHUB_STEP_SUMMARY:-/dev/null}"
exit $fail
