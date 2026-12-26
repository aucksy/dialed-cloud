# For the robots: how the cloud computer and the emulator are doing.   . tools/proof/health.sh
# shots/mem.txt gets a line each two seconds. When the emulator goes away, say why.
mkdir -p shots
echo "cores $(nproc)  memory $(free -m | awk '/^Mem/{print $2}') MB" | tee shots/mem.txt
echo "time  free MB  swap used MB  emulator MB  load" >> shots/mem.txt
( while sleep 2; do
    echo "$(date +%T)  $(free -m | awk '/^Mem/{a=$7} /^Swap/{s=$3} END{printf "%6d  %6d", a, s}')  $(ps -eo rss=,args= | awk '/qemu-system/ && !/awk/{s+=$1} END{printf "%6d", s/1024}')  $(cut -d' ' -f1 /proc/loadavg)"
  done >> shots/mem.txt ) & HEALTH=$!
bye() {
  kill $HEALTH 2>/dev/null
  tail -80 emu.log > shots/emu.txt 2>/dev/null
  sudo dmesg | grep -iE 'out of memory|oom|killed process|segfault|traps:|general protection' | tail -8 | tee shots/death.txt
}
trap bye EXIT
alive() {
  [ "$(timeout 20 adb get-state 2>/dev/null)" = device ] && return
  echo "::error::the emulator is gone ($1)"; tail -4 emu.log; tail -12 shots/mem.txt; exit 1
}
