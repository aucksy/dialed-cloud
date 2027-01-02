# The eyes and hands of the robots.   . tools/proof/hands.sh
# The emulator is slow and never the same twice. So look first, then touch; never touch a place because it is "surely there by now".
fail=0
shot() { adb exec-out screencap -p > "shots/$1.png"; }
# W, X and Y belong to see: a robot that keeps something of its own in them loses it at the next look (2 Jan 2027, both phones red).
if grep -nE '(^|; *)[WXY]=' "$0"; then echo "::error::$0 uses W, X or Y, and see writes to them"; exit 1; fi
see() {  # see <words> [tries]: wait until these words are on the screen. Then $X $Y is where, and $W is what they say
  local n=${2:-10} blind=0
  while [ "$n" -gt 0 ]; do
    adb shell 'rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml > /sdcard/u.txt 2>&1; cat /sdcard/u.xml 2>/dev/null' > shots/u.xml
    if grep -q '<node' shots/u.xml; then
      if read -r X Y W < <(python3 tools/proof/find.py "$1" 2> shots/see.txt) && [ -n "$X" ]; then return 0; fi
      n=$((n - 1))
    else  # the tool that reads the screen gave up. That says nothing about the app: look again
      blind=$((blind + 1)); echo "  blind $blind: $(adb shell cat /sdcard/u.txt | head -c 160)" | tee shots/see.txt
      [ $blind -ge 15 ] && break
    fi
    sleep 1.5
  done
  echo "not there: $1"; cat shots/see.txt; return 1
}
tap() { see "$@" && { echo "tap: $W ($X $Y)"; adb shell input tap "$X" "$Y"; }; }
must() {  # must <anything>: the robot goes on, but the run is red at the end
  "$@" || { fail=1; echo "::error::robot: $* did not work"; shot "wrong_$(echo "$*" | tr -c 'A-Za-z0-9\n' _ | cut -c1-40)"; return 1; }
}
